"""Reloj falso para pruebas y demostraciones reproducibles."""

from __future__ import annotations

from datetime import datetime, timedelta

from domain.zona_horaria import exigir_zona_del_sistema


class RelojFalso:
    """Implementa ``Reloj`` con una hora fija que solo cambia cuando se pide."""

    def __init__(self, ahora: datetime) -> None:
        self.fijar(ahora)

    def ahora(self) -> datetime:
        return self._ahora

    def fijar(self, ahora: datetime) -> None:
        exigir_zona_del_sistema(ahora, "La hora del reloj falso")
        self._ahora = ahora

    def avanzar(self, intervalo: timedelta) -> None:
        if not isinstance(intervalo, timedelta) or intervalo < timedelta(0):
            raise ValueError("El reloj solo avanza un intervalo no negativo.")
        self._ahora = self._ahora + intervalo
