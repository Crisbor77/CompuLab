"""Intervalo de tiempo con precisión de minutos."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta

from .semana import Semana


@dataclass(frozen=True, slots=True)
class FranjaHoraria:
    """Franja consciente de zona horaria, interpretada como [inicio, fin)."""

    inicio: datetime
    fin: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.inicio, datetime) or not isinstance(self.fin, datetime):
            raise ValueError("La franja requiere fechas y horas de inicio y fin.")
        if self.inicio.utcoffset() is None or self.fin.utcoffset() is None:
            raise ValueError("La franja debe incluir zona horaria en inicio y fin.")
        if any(
            valor.second != 0 or valor.microsecond != 0
            for valor in (self.inicio, self.fin)
        ):
            raise ValueError("La franja utiliza precisión de minutos.")
        if self.fin <= self.inicio:
            raise ValueError("El fin de la franja debe ser posterior al inicio.")

    @property
    def duracion_minutos(self) -> int:
        """Duración entera de la franja en minutos."""
        return int((self.fin - self.inicio).total_seconds() // 60)

    def traslapa_con(self, otra: "FranjaHoraria") -> bool:
        """Comprueba traslape; las franjas que solo se tocan no se traslapan."""
        if not isinstance(otra, FranjaHoraria):
            raise ValueError("Solo se puede comprobar el traslape con otra franja.")
        return self.inicio < otra.fin and self.fin > otra.inicio

    def contiene(self, otra: "FranjaHoraria") -> bool:
        """Indica si contiene completamente otra franja, incluidos sus límites."""
        if not isinstance(otra, FranjaHoraria):
            raise ValueError("Solo se puede comprobar la contención de otra franja.")
        return self.inicio <= otra.inicio and self.fin >= otra.fin

    def dividir_por_semana(self) -> tuple[tuple[Semana, "FranjaHoraria"], ...]:
        """Divide la franja en segmentos sin solaparse, ordenados por semana."""
        zona = self.inicio.tzinfo
        if zona is None:  # Protegido por el constructor; refuerza el tipo para lectores.
            raise ValueError("La franja debe tener zona horaria.")

        fin_en_zona = self.fin.astimezone(zona)
        inicio_actual = self.inicio
        fragmentos: list[tuple[Semana, FranjaHoraria]] = []

        while inicio_actual < fin_en_zona:
            semana = Semana.desde_fecha(inicio_actual.date())
            inicio_siguiente_semana = datetime.combine(
                semana.fecha_inicio + timedelta(days=7),
                time.min,
                tzinfo=zona,
            )
            fin_fragmento = min(fin_en_zona, inicio_siguiente_semana)
            fragmentos.append(
                (semana, FranjaHoraria(inicio_actual, fin_fragmento))
            )
            inicio_actual = fin_fragmento

        return tuple(fragmentos)
