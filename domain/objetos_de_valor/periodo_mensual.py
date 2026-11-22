"""Período calendario de un mes completo."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True, order=True)
class PeriodoMensual:
    """Mes identificado por año y número de mes."""

    anio: int
    mes: int

    def __post_init__(self) -> None:
        if type(self.anio) is not int or not 1 <= self.anio <= 9999:
            raise ValueError("El año debe ser un entero entre 1 y 9999.")
        if type(self.mes) is not int or not 1 <= self.mes <= 12:
            raise ValueError("El mes debe ser un entero entre 1 y 12.")

    @classmethod
    def desde_fecha(cls, fecha: date) -> "PeriodoMensual":
        """Devuelve el período que contiene la fecha indicada."""
        if type(fecha) is not date:
            raise ValueError("La fecha indicada debe ser una fecha sin hora.")
        return cls(fecha.year, fecha.month)

    @property
    def fecha_inicio(self) -> date:
        return date(self.anio, self.mes, 1)

    @property
    def fecha_fin(self) -> date:
        """Último día calendario incluido en el período."""
        return date(self.anio, self.mes, monthrange(self.anio, self.mes)[1])

    def anterior(self) -> "PeriodoMensual":
        """Devuelve el mes calendario anterior, incluso al cruzar de año."""
        if self.anio == 1 and self.mes == 1:
            raise ValueError("No existe un período anterior representable.")
        if self.mes == 1:
            return PeriodoMensual(self.anio - 1, 12)
        return PeriodoMensual(self.anio, self.mes - 1)

    def siguiente(self) -> "PeriodoMensual":
        """Devuelve el mes calendario siguiente, incluso al cruzar de año."""
        if self.anio == 9999 and self.mes == 12:
            raise ValueError("No existe un período siguiente representable.")
        if self.mes == 12:
            return PeriodoMensual(self.anio + 1, 1)
        return PeriodoMensual(self.anio, self.mes + 1)

    def contiene_fecha(self, fecha: date) -> bool:
        """Indica si la fecha pertenece al período."""
        if type(fecha) is not date:
            raise ValueError("La fecha indicada debe ser una fecha sin hora.")
        return self.fecha_inicio <= fecha <= self.fecha_fin
