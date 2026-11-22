"""Semana calendario de lunes a domingo."""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True, slots=True, order=True)
class Semana:
    """Semana identificada por su lunes de inicio."""

    fecha_inicio: date

    def __post_init__(self) -> None:
        if type(self.fecha_inicio) is not date:
            raise ValueError("La fecha de inicio de la semana debe ser una fecha.")
        if self.fecha_inicio.weekday() != 0:
            raise ValueError("La semana debe comenzar un lunes.")

    @classmethod
    def desde_fecha(cls, fecha: date) -> "Semana":
        """Devuelve la semana que contiene la fecha indicada."""
        if type(fecha) is not date:
            raise ValueError("La fecha indicada debe ser una fecha sin hora.")
        inicio = fecha - timedelta(days=fecha.weekday())
        return cls(inicio)

    @property
    def fecha_fin(self) -> date:
        """Domingo incluido en la semana."""
        return self.fecha_inicio + timedelta(days=6)

    def siguiente(self) -> "Semana":
        """Devuelve la semana calendario siguiente."""
        return Semana(self.fecha_inicio + timedelta(days=7))

    def contiene_fecha(self, fecha: date) -> bool:
        """Indica si la fecha pertenece a la semana."""
        if type(fecha) is not date:
            raise ValueError("La fecha indicada debe ser una fecha sin hora.")
        return self.fecha_inicio <= fecha <= self.fecha_fin
