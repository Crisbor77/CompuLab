"""Reloj real del sistema, en la zona horaria de Costa Rica."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from domain.zona_horaria import NOMBRE_ZONA_HORARIA


class RelojSistema:
    """Implementa ``Reloj`` consultando el reloj del sistema operativo."""

    def __init__(self) -> None:
        self._zona = ZoneInfo(NOMBRE_ZONA_HORARIA)

    def ahora(self) -> datetime:
        return datetime.now(self._zona)
