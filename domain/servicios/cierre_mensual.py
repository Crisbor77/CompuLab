"""Cálculo del cierre mensual (contrato 3, «Reglas de cálculo»).

Recibe los datos ya cargados por el caso de uso; no consulta repositorios ni el
reloj. Reglas que el enunciado no define, aprobadas por el equipo y fijadas en
``docs/contratos.md``:

- Un marcaje que cruza el fin de mes se divide por calendario.
- Tope semanal: los minutos de cada semana se ordenan cronológicamente; se pagan
  los primeros hasta el tope y el resto queda registrado como no pagable.
- Recargo único (sin acumular) por minuto si el turno empezó a las 18:00 o
  después, o si el minuto cae en sábado o domingo.
- Monto con ``Decimal`` sin redondeos intermedios; se redondea solo el total de
  cada asistente a céntimos con ``ROUND_HALF_UP``.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import ROUND_HALF_UP, Decimal
from typing import Iterable, Mapping

from domain.entidades.asistente import Asistente
from domain.entidades.cierre_mensual import (
    CENTIMOS,
    CierreMensual,
    LineaCierre,
    TarifaAplicada,
    TopeAplicado,
)
from domain.entidades.marcaje import Marcaje
from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria, PeriodoMensual, Semana
from domain.objetos_de_valor.division_por_dia import dividir_por_dia
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.zona_horaria import ZONA_FIJA_DEL_SISTEMA

HORA_INICIO_RECARGO_NOCTURNO = time(18, 0)
MINUTOS_POR_HORA = Decimal(60)


def redondear_monto(valor: Decimal) -> Decimal:
    """Regla única de redondeo monetario: céntimos, ``ROUND_HALF_UP``."""
    return valor.quantize(CENTIMOS, rounding=ROUND_HALF_UP)


def ventana_de_calculo(periodo: PeriodoMensual) -> FranjaHoraria:
    """Desde el lunes de la semana que contiene el día 1 hasta el inicio del mes siguiente.

    Incluye los días del mes anterior que comparten semana con el día 1, porque
    consumen el tope de esa semana. No incluye el mes siguiente: con el orden
    cronológico, los minutos posteriores nunca cambian lo pagable de este mes.
    """
    lunes = Semana.desde_fecha(periodo.fecha_inicio).fecha_inicio
    return FranjaHoraria(
        datetime.combine(lunes, time.min, tzinfo=ZONA_FIJA_DEL_SISTEMA),
        CierreMensual.inicio_del_mes_siguiente(periodo),
    )


def fechas_con_minutos_en_el_periodo(
    periodo: PeriodoMensual, marcajes: Iterable[Marcaje]
) -> tuple[date, ...]:
    """Fechas del mes con minutos trabajados; el caso de uso carga sus tarifas."""
    ventana = ventana_de_calculo(periodo)
    fechas = {
        dia
        for marcaje in marcajes
        if (franja := _recortar(marcaje.franja_trabajada(), ventana)) is not None
        for dia, _ in dividir_por_dia(franja)
        if periodo.contiene_fecha(dia)
    }
    return tuple(sorted(fechas))


@dataclass(frozen=True, slots=True)
class _Tramo:
    dia: date
    franja: FranjaHoraria
    turno_nocturno: bool

    @property
    def lleva_recargo(self) -> bool:
        return self.turno_nocturno or self.dia.weekday() >= 5  # 5 = sábado, 6 = domingo.


class CalculadoraCierreMensual:
    """Consolida marcajes reales y calcula el pago de cada asistente."""

    def calcular(
        self,
        periodo: PeriodoMensual,
        marcajes: Iterable[Marcaje],
        asistentes: Mapping[str, Asistente],
        turnos: Mapping[str, Turno],
        tarifas_por_fecha: Mapping[date, TarifasVigentes],
        cerrado_en: datetime,
    ) -> CierreMensual:
        ventana = ventana_de_calculo(periodo)
        tramos: dict[str, list[_Tramo]] = defaultdict(list)
        for marcaje in marcajes:
            if not marcaje.esta_completo():
                raise ValueError("El cálculo requiere marcajes completos.")
            franja = _recortar(marcaje.franja_trabajada(), ventana)
            if franja is None:
                continue
            turno = turnos[marcaje.turno_id]
            nocturno = turno.franja.inicio.time() >= HORA_INICIO_RECARGO_NOCTURNO
            for dia, tramo in dividir_por_dia(franja):
                tramos[marcaje.asistente_id].append(_Tramo(dia, tramo, nocturno))

        lineas: list[LineaCierre] = []
        tarifas_usadas: set[TarifasVigentes] = set()
        topes_usados: set[TopeAplicado] = set()
        for asistente_id in sorted(tramos):
            linea = self._linea(
                periodo, asistentes[asistente_id], tramos[asistente_id],
                tarifas_por_fecha, tarifas_usadas, topes_usados,
            )
            if linea is not None:
                lineas.append(linea)

        return CierreMensual(periodo, cerrado_en, lineas, tarifas_usadas, topes_usados)

    @staticmethod
    def _linea(
        periodo: PeriodoMensual,
        asistente: Asistente,
        tramos: list[_Tramo],
        tarifas_por_fecha: Mapping[date, TarifasVigentes],
        tarifas_usadas: set[TarifasVigentes],
        topes_usados: set[TopeAplicado],
    ) -> LineaCierre | None:
        consumido_por_semana: dict[Semana, int] = defaultdict(int)
        trabajados = pagables_total = con_recargo = 0
        numerador = Decimal(0)  # Σ minutos × tarifa × factor; se divide entre 60 al final.
        aplicadas: set[TarifaAplicada] = set()

        for tramo in sorted(tramos, key=lambda t: t.franja.inicio):
            semana = Semana.desde_fecha(tramo.dia)
            tope = asistente.tope_para(semana)
            topes_usados.add(TopeAplicado(asistente.id, semana, tope.minutos))
            minutos = tramo.franja.duracion_minutos
            pagables = min(minutos, max(tope.minutos - consumido_por_semana[semana], 0))
            consumido_por_semana[semana] += minutos
            if not periodo.contiene_fecha(tramo.dia):
                continue  # Mes anterior: solo consume el tope de la semana.

            tarifas = tarifas_por_fecha[tramo.dia]
            tarifa = tarifas.tarifa_para(asistente.categoria)
            factor = Decimal(1) + tarifas.porcentaje_recargo if tramo.lleva_recargo else Decimal(1)
            numerador += pagables * tarifa * factor
            trabajados += minutos
            pagables_total += pagables
            if tramo.lleva_recargo:
                con_recargo += pagables
            tarifas_usadas.add(tarifas)
            aplicadas.add(TarifaAplicada(tarifas.vigente_desde, tarifa, tarifas.porcentaje_recargo))

        if trabajados == 0:
            return None
        return LineaCierre(
            asistente_id=asistente.id,
            categoria=asistente.categoria,
            minutos_trabajados=trabajados,
            minutos_pagables=pagables_total,
            minutos_no_pagables=trabajados - pagables_total,
            minutos_con_recargo=con_recargo,
            monto=redondear_monto(numerador / MINUTOS_POR_HORA),
            tarifas_aplicadas=aplicadas,
        )


def _recortar(franja: FranjaHoraria, ventana: FranjaHoraria) -> FranjaHoraria | None:
    inicio = max(franja.inicio, ventana.inicio)
    fin = min(franja.fin, ventana.fin)
    if fin <= inicio:
        return None
    # Conserva la zona del marcaje para que los días se calculen igual en ambos extremos.
    zona = franja.inicio.tzinfo
    return FranjaHoraria(inicio.astimezone(zona), fin.astimezone(zona))
