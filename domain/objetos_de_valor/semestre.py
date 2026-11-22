"""Vigencia de un semestre académico."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class Semestre:
    """Semestre con fechas de inicio y fin inclusivas."""

    identificador: str
    fecha_inicio: date
    fecha_fin: date

    def __post_init__(self) -> None:
        if not isinstance(self.identificador, str) or not self.identificador.strip():
            raise ValueError("El semestre requiere un identificador no vacío.")
        if type(self.fecha_inicio) is not date or type(self.fecha_fin) is not date:
            raise ValueError("Las fechas del semestre deben ser fechas sin hora.")
        if self.fecha_fin < self.fecha_inicio:
            raise ValueError("El fin del semestre no puede ser anterior al inicio.")

    def contiene_fecha(self, fecha: date) -> bool:
        """Indica si la fecha está dentro de la vigencia del semestre."""
        if type(fecha) is not date:
            raise ValueError("La fecha indicada debe ser una fecha sin hora.")
        return self.fecha_inicio <= fecha <= self.fecha_fin
