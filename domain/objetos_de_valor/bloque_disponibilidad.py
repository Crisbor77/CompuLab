"""Bloque semanal de disponibilidad declarada por un asistente."""

from dataclasses import dataclass
from datetime import time

from .franja_horaria import FranjaHoraria


@dataclass(frozen=True, slots=True)
class BloqueDisponibilidad:
    """Bloque recurrente; los días usan la convención 0=lunes, 6=domingo."""

    dia_semana: int
    hora_inicio: time
    hora_fin: time

    def __post_init__(self) -> None:
        if type(self.dia_semana) is not int or not 0 <= self.dia_semana <= 6:
            raise ValueError("El día de semana debe ser un entero entre 0 y 6.")
        if not isinstance(self.hora_inicio, time) or not isinstance(self.hora_fin, time):
            raise ValueError("El bloque requiere horas de inicio y fin.")
        if self.hora_inicio.utcoffset() is not None or self.hora_fin.utcoffset() is not None:
            raise ValueError("Las horas del bloque son locales y no llevan zona horaria.")
        if any(
            hora.second != 0 or hora.microsecond != 0
            for hora in (self.hora_inicio, self.hora_fin)
        ):
            raise ValueError("El bloque utiliza precisión de minutos.")
        if self.hora_fin <= self.hora_inicio:
            raise ValueError("El fin del bloque debe ser posterior al inicio.")

    @property
    def duracion_minutos(self) -> int:
        """Duración entera del bloque en minutos."""
        inicio = self.hora_inicio.hour * 60 + self.hora_inicio.minute
        fin = self.hora_fin.hour * 60 + self.hora_fin.minute
        return fin - inicio

    def contiene(self, franja: FranjaHoraria) -> bool:
        """Indica si la franja cabe completa en este bloque y día de semana."""
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("La disponibilidad solamente puede contener una franja.")
        if franja.inicio.date() != franja.fin.date():
            return False
        if franja.inicio.weekday() != self.dia_semana:
            return False
        return (
            self.hora_inicio <= franja.inicio.time()
            and self.hora_fin >= franja.fin.time()
        )
