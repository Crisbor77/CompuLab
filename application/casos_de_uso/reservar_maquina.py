"""Caso de uso «reservar máquina» (contrato 2 de ``docs/contratos.md``)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from application.casos_de_uso._comun import construir_franja, semanas_completas
from application.errores import MaquinaNoEncontrada
from domain.entidades.reserva import Reserva
from domain.excepciones import LaboratorioCerrado
from domain.puertos.comunes import Reloj
from domain.puertos.reservas_maquinas import (
    ConsultaAperturaLaboratorio,
    RepositorioMaquinas,
    RepositorioReservas,
)
from domain.servicios.reservas_maquinas import ServicioReservas


@dataclass(frozen=True, slots=True)
class SolicitudReservarMaquina:
    estudiante_id: str
    maquina_id: str
    inicio: datetime
    fin: datetime


@dataclass(frozen=True, slots=True)
class ReservaRegistrada:
    reserva_id: str
    estudiante_id: str
    maquina_id: str
    laboratorio_id: str
    inicio: datetime
    fin: datetime
    presentarse_antes_de: datetime


class ReservarMaquina:
    """Coordina la reserva; las reglas viven en ``Reserva``, ``Maquina``,
    ``Laboratorio`` (vía la consulta de apertura) y ``ServicioReservas``."""

    def __init__(
        self,
        maquinas: RepositorioMaquinas,
        reservas: RepositorioReservas,
        apertura: ConsultaAperturaLaboratorio,
        reloj: Reloj,
        servicio: ServicioReservas | None = None,
    ) -> None:
        self._maquinas = maquinas
        self._reservas = reservas
        self._apertura = apertura
        self._reloj = reloj
        self._servicio = servicio or ServicioReservas()

    def ejecutar(self, solicitud: SolicitudReservarMaquina) -> ReservaRegistrada:
        ahora = self._reloj.ahora()

        # Paso 2: franja válida (E1).
        franja = construir_franja(solicitud.inicio, solicitud.fin)
        # Paso 3: no puede haber empezado (E2).
        Reserva.verificar_que_no_empezo(franja, ahora)
        # Paso 4: máximo dos horas (E3).
        Reserva.verificar_duracion(franja)

        # Paso 5: máquina existente y en servicio (E4, E5).
        maquina = self._maquinas.obtener(solicitud.maquina_id)
        if maquina is None:
            raise MaquinaNoEncontrada(solicitud.maquina_id)
        maquina.verificar_reservable()

        # Paso 6: laboratorio abierto durante toda la franja (E6).
        if not self._apertura.laboratorio_abierto_en(maquina.laboratorio_id, franja):
            raise LaboratorioCerrado(maquina.laboratorio_id)

        reserva = Reserva(
            self._reservas.siguiente_identificador(),
            solicitud.estudiante_id,
            maquina.id,
            maquina.laboratorio_id,
            franja,
        )

        # Paso 7: una sola reserva vigente por estudiante (E7).
        activas = self._reservas.reservas_activas_de_estudiante(solicitud.estudiante_id)
        self._servicio.verificar_sin_otra_vigente(reserva, activas, ahora)

        # Paso 8: seis horas por semana (E8).
        de_las_semanas = self._reservas.reservas_de_estudiante_en(
            solicitud.estudiante_id, semanas_completas(franja)
        )
        self._servicio.verificar_horas_semanales(reserva, de_las_semanas, ahora)

        # Paso 9: la máquina no tiene otra reserva vigente traslapada (E9).
        de_la_maquina = self._reservas.reservas_de_maquina_en(maquina.id, franja)
        self._servicio.verificar_maquina_libre(reserva, de_la_maquina, ahora)

        # Paso 10: persistir solo después de todas las validaciones.
        self._reservas.guardar(reserva)
        return ReservaRegistrada(
            reserva_id=reserva.id,
            estudiante_id=reserva.estudiante_id,
            maquina_id=reserva.maquina_id,
            laboratorio_id=reserva.laboratorio_id,
            inicio=franja.inicio,
            fin=franja.fin,
            presentarse_antes_de=reserva.limite_presentacion,
        )
