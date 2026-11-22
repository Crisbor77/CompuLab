"""Tope de minutos semanales con vigencia expresada en semanas."""

from dataclasses import dataclass
from datetime import datetime

from .semana import Semana


@dataclass(frozen=True, slots=True)
class TopeSemanalVigente:
    """Versión de un tope; las correcciones no alteran registros anteriores."""

    minutos: int
    aplica_desde_semana: Semana
    registrado_en: datetime

    def __post_init__(self) -> None:
        if type(self.minutos) is not int or self.minutos <= 0:
            raise ValueError("El tope semanal debe ser un número entero de minutos positivo.")
        if not isinstance(self.aplica_desde_semana, Semana):
            raise ValueError("El tope debe indicar la semana desde la que aplica.")
        if not isinstance(self.registrado_en, datetime) or self.registrado_en.utcoffset() is None:
            raise ValueError("La fecha de registro debe incluir zona horaria.")

    def aplica_a(self, semana: Semana) -> bool:
        """Indica si este registro puede aplicar a la semana consultada."""
        if not isinstance(semana, Semana):
            raise ValueError("La vigencia solamente puede comprobarse contra una semana.")
        return self.aplica_desde_semana <= semana
