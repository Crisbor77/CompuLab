"""Constructores de datos de prueba para las entidades del dominio."""

from __future__ import annotations

from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from domain.entidades.asistente import Asistente, Categoria, EstadoAsistente
from domain.entidades.turno import Turno
from domain.objetos_de_valor import (
    BloqueDisponibilidad,
    FranjaHoraria,
    Semana,
    Semestre,
    TopeSemanalVigente,
)
from domain.zona_horaria import NOMBRE_ZONA_HORARIA

CR = ZoneInfo(NOMBRE_ZONA_HORARIA)
SEMESTRE = Semestre("2026-2", date(2026, 7, 1), date(2026, 11, 30))
# Semana de referencia: lunes 16 a domingo 22 de noviembre de 2026.
LUNES = date(2026, 11, 16)


def cr(anio: int, mes: int, dia: int, hora: int = 0, minuto: int = 0) -> datetime:
    return datetime(anio, mes, dia, hora, minuto, tzinfo=CR)


def franja(dia: int, hora_inicio: int, hora_fin: int, mes: int = 11) -> FranjaHoraria:
    """Franja dentro de un mismo día de noviembre de 2026 (salvo ``mes``)."""
    return FranjaHoraria(cr(2026, mes, dia, hora_inicio), cr(2026, mes, dia, hora_fin))


def tope(minutos: int, desde: date = date(2026, 7, 6), registrado: datetime | None = None):
    return TopeSemanalVigente(
        minutos, Semana(desde), registrado or cr(2026, 7, 1, 9, 0)
    )


def disponibilidad_completa() -> tuple[BloqueDisponibilidad, ...]:
    """Disponible todos los días de 00:00 a fin del día (23:59)."""
    return tuple(BloqueDisponibilidad(dia, time(0, 0), time(23, 59)) for dia in range(7))


def asistente(
    id: str = "A-1",
    disponibilidad: tuple[BloqueDisponibilidad, ...] | None = None,
    topes: tuple[TopeSemanalVigente, ...] | None = None,
    estado: EstadoAsistente = EstadoAsistente.ACTIVO,
) -> Asistente:
    return Asistente(
        id=id,
        nombre="Ana Rodríguez",
        categoria=Categoria.A,
        semestre=SEMESTRE,
        disponibilidad=disponibilidad_completa() if disponibilidad is None else disponibilidad,
        topes=topes or (tope(20 * 60),),
        estado=estado,
    )


def turno(
    id: str,
    franja_turno: FranjaHoraria,
    asistente_id: str = "A-1",
    laboratorio_id: str = "LAB-1",
) -> Turno:
    return Turno(id, laboratorio_id, asistente_id, franja_turno)
