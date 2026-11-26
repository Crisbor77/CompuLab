"""Zona horaria única del sistema: America/Costa_Rica (UTC-6, sin horario de verano).

El dominio no carga la base de zonas horarias (eso es acceso a archivos): solo
comprueba el desfase. Los adaptadores (por ejemplo el ``Reloj``) y las pruebas
construyen las fechas con ``zoneinfo.ZoneInfo(NOMBRE_ZONA_HORARIA)``.
"""

from datetime import datetime, timedelta, timezone

NOMBRE_ZONA_HORARIA = "America/Costa_Rica"
DESFASE_ZONA_HORARIA = timedelta(hours=-6)
# Zona de desfase fijo equivalente (Costa Rica no tiene horario de verano). La usa el
# dominio cuando debe construir límites de calendario sin cargar la base de zonas.
ZONA_FIJA_DEL_SISTEMA = timezone(DESFASE_ZONA_HORARIA, NOMBRE_ZONA_HORARIA)


def esta_en_zona_del_sistema(valor: datetime) -> bool:
    """Indica si la fecha y hora está expresada en la zona del sistema."""
    return isinstance(valor, datetime) and valor.utcoffset() == DESFASE_ZONA_HORARIA


def exigir_zona_del_sistema(valor: datetime, descripcion: str) -> None:
    """Lanza ``ValueError`` si la fecha y hora no está en la zona del sistema."""
    if not esta_en_zona_del_sistema(valor):
        raise ValueError(
            f"{descripcion} debe estar en la zona horaria {NOMBRE_ZONA_HORARIA} (UTC-6)."
        )
