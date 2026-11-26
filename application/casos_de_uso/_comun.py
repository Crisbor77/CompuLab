"""Utilidades compartidas por los casos de uso (sin reglas de negocio)."""

from __future__ import annotations

from datetime import datetime, time, timedelta

from application.errores import FranjaInvalida
from domain.objetos_de_valor import FranjaHoraria
from domain.zona_horaria import NOMBRE_ZONA_HORARIA, esta_en_zona_del_sistema


def construir_franja(inicio: datetime, fin: datetime) -> FranjaHoraria:
    """Franja ``[inicio, fin)`` en la zona del sistema; si no es válida, ``FranjaInvalida`` (E1)."""
    try:
        franja = FranjaHoraria(inicio, fin)
    except ValueError as error:
        raise FranjaInvalida(str(error)) from error
    if not (esta_en_zona_del_sistema(franja.inicio) and esta_en_zona_del_sistema(franja.fin)):
        raise FranjaInvalida(f"La franja debe estar en la zona horaria {NOMBRE_ZONA_HORARIA}.")
    return franja


def semanas_completas(franja: FranjaHoraria) -> FranjaHoraria:
    """Desde el lunes 00:00 de la primera semana hasta el lunes 00:00 posterior a la última."""
    semanas = [semana for semana, _ in franja.dividir_por_semana()]
    zona = franja.inicio.tzinfo
    return FranjaHoraria(
        datetime.combine(semanas[0].fecha_inicio, time.min, tzinfo=zona),
        datetime.combine(semanas[-1].fecha_inicio + timedelta(days=7), time.min, tzinfo=zona),
    )
