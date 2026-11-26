"""Caso de uso «cerrar mes» (contrato 3 de ``docs/contratos.md``)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from application.errores import DatosInconsistentes, FalloGeneracionArchivo
from domain.entidades.asistente import Asistente
from domain.entidades.cierre_mensual import CierreMensual
from domain.entidades.turno import Turno
from domain.excepciones import MarcajesIncompletos, SinTarifaVigente, SinTopeVigente
from domain.objetos_de_valor import PeriodoMensual
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.puertos.cierre_mensual import (
    ArchivoBecas,
    ConfiguracionTarifas,
    ConsultaTurnos,
    GeneradorArchivoBecas,
    RepositorioCierres,
    RepositorioMarcajes,
)
from domain.puertos.comunes import Notificador, Reloj, RepositorioAsistentes
from domain.servicios.cierre_mensual import (
    CalculadoraCierreMensual,
    fechas_con_minutos_en_el_periodo,
    ventana_de_calculo,
)


@dataclass(frozen=True, slots=True)
class ResultadoCierre:
    cierre: CierreMensual
    archivo: ArchivoBecas
    recuperado: bool  # True si el mes ya estaba cerrado y no se recalculó (E2).


class CerrarMes:
    """Coordina el cierre; el cálculo vive en ``CalculadoraCierreMensual``."""

    def __init__(
        self,
        marcajes: RepositorioMarcajes,
        asistentes: RepositorioAsistentes,
        turnos: ConsultaTurnos,
        tarifas: ConfiguracionTarifas,
        cierres: RepositorioCierres,
        generador: GeneradorArchivoBecas,
        notificador: Notificador,
        reloj: Reloj,
        coordinador_soporte_id: str,
        calculadora: CalculadoraCierreMensual | None = None,
    ) -> None:
        if not isinstance(coordinador_soporte_id, str) or not coordinador_soporte_id.strip():
            raise ValueError("Se requiere el identificador del coordinador de soporte.")
        self._marcajes = marcajes
        self._asistentes = asistentes
        self._turnos = turnos
        self._tarifas = tarifas
        self._cierres = cierres
        self._generador = generador
        self._notificador = notificador
        self._reloj = reloj
        self._coordinador_soporte_id = coordinador_soporte_id
        self._calculadora = calculadora or CalculadoraCierreMensual()

    def ejecutar(self, periodo: PeriodoMensual) -> ResultadoCierre:
        if not isinstance(periodo, PeriodoMensual):
            raise ValueError("El cierre se solicita para un PeriodoMensual.")
        ahora = self._reloj.ahora()

        # Paso 2: el mes debe haber terminado (E1).
        CierreMensual.verificar_periodo_terminado(periodo, ahora)

        # Paso 3: un mes cerrado no se recalcula; se regenera el archivo (E2).
        existente = self._cierres.obtener(periodo)
        if existente is not None:
            return ResultadoCierre(existente, self._generar_archivo(existente), recuperado=True)

        # Paso 4: marcajes de la ventana de cálculo.
        marcajes = self._marcajes.marcajes_en(ventana_de_calculo(periodo))

        # Paso 5: ninguna entrada sin salida (E3).
        incompletos = [m for m in marcajes if not m.esta_completo()]
        if incompletos:
            raise MarcajesIncompletos(
                tuple(sorted({m.asistente_id for m in incompletos})),
                tuple(m.id for m in incompletos),
            )

        # Paso 6: datos de cálculo (E4, E5) y cálculo.
        asistentes, turnos = self._cargar_asistentes_y_turnos(marcajes)
        tarifas = self._cargar_tarifas(fechas_con_minutos_en_el_periodo(periodo, marcajes))
        try:
            calculado = self._calculadora.calcular(
                periodo, marcajes, asistentes, turnos, tarifas, ahora
            )
        except SinTopeVigente as error:
            raise DatosInconsistentes(str(error)) from error

        # Pasos 7-8: guardar antes de generar el archivo (PC5).
        self._cierres.guardar(calculado)
        guardado = self._cierres.obtener(periodo)
        if guardado is None:
            raise DatosInconsistentes("El cierre no quedó guardado.")

        # Paso 9: avisar al coordinador de soporte de las horas no pagables (PC7).
        for linea in guardado.lineas_con_minutos_no_pagables():
            self._notificador.notificar(
                self._coordinador_soporte_id,
                f"Cierre {periodo.anio}-{periodo.mes:02d}: el asistente {linea.asistente_id} "
                f"trabajó {linea.minutos_no_pagables} minutos por encima de su tope semanal; "
                "quedan registrados y no se pagan.",
            )

        # Paso 10: archivo desde el cierre guardado (PC6, E6).
        return ResultadoCierre(guardado, self._generar_archivo(guardado), recuperado=False)

    def _cargar_asistentes_y_turnos(
        self, marcajes
    ) -> tuple[dict[str, Asistente], dict[str, Turno]]:
        asistentes: dict[str, Asistente] = {}
        turnos: dict[str, Turno] = {}
        for marcaje in marcajes:
            if marcaje.asistente_id not in asistentes:
                asistente = self._asistentes.obtener(marcaje.asistente_id)
                if asistente is None:
                    raise DatosInconsistentes(
                        f"El marcaje {marcaje.id} referencia al asistente inexistente "
                        f"{marcaje.asistente_id}."
                    )
                asistentes[asistente.id] = asistente
            if marcaje.turno_id not in turnos:
                turno = self._turnos.obtener(marcaje.turno_id)
                if turno is None:
                    raise DatosInconsistentes(
                        f"El marcaje {marcaje.id} referencia al turno inexistente "
                        f"{marcaje.turno_id}."
                    )
                turnos[turno.id] = turno
        return asistentes, turnos

    def _cargar_tarifas(self, fechas: tuple[date, ...]) -> dict[date, TarifasVigentes]:
        tarifas: dict[date, TarifasVigentes] = {}
        for fecha in fechas:
            vigentes = self._tarifas.vigentes_en(fecha)
            if vigentes is None:
                raise SinTarifaVigente(fecha)
            tarifas[fecha] = vigentes
        return tarifas

    def _generar_archivo(self, cierre: CierreMensual) -> ArchivoBecas:
        try:
            return self._generador.generar(cierre)
        except Exception as error:  # El adaptador puede fallar por cualquier causa externa.
            raise FalloGeneracionArchivo(
                f"{cierre.periodo.anio}-{cierre.periodo.mes:02d}", error
            ) from error
