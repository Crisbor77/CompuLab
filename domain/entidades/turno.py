"""Turno: un laboratorio, una franja y exactamente un asistente responsable."""

from __future__ import annotations

from datetime import date

from domain.entidades._validacion import exigir_identificador
from domain.objetos_de_valor import FranjaHoraria, Semana
from domain.objetos_de_valor.division_por_dia import dividir_por_dia
from domain.zona_horaria import exigir_zona_del_sistema


class Turno:
    """Turno de un laboratorio. Puede cruzar la medianoche (acuerdos v1.2, 4.5).

    «Exactamente una persona responsable» se garantiza porque el turno guarda un
    único identificador de asistente obligatorio: no existen turnos sin
    asistente ni turnos compartidos. «Inicio anterior al fin» lo garantiza la
    ``FranjaHoraria``, que además debe estar en la zona horaria del sistema.
    """

    __slots__ = (
        "_id",
        "_laboratorio_id",
        "_asistente_id",
        "_franja",
        "_aceptado_fuera_de_disponibilidad",
    )

    def __init__(
        self,
        id: str,
        laboratorio_id: str,
        asistente_id: str,
        franja: FranjaHoraria,
        aceptado_fuera_de_disponibilidad: bool = False,
    ) -> None:
        self._id = exigir_identificador(id, "El identificador del turno")
        self._laboratorio_id = exigir_identificador(laboratorio_id, "El laboratorio del turno")
        self._asistente_id = exigir_identificador(
            asistente_id, "El asistente responsable del turno"
        )
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("El turno requiere una FranjaHoraria.")
        exigir_zona_del_sistema(franja.inicio, "El inicio del turno")
        exigir_zona_del_sistema(franja.fin, "El fin del turno")
        if not isinstance(aceptado_fuera_de_disponibilidad, bool):
            raise ValueError("La aceptación fuera de disponibilidad debe ser booleana.")
        self._franja = franja
        self._aceptado_fuera_de_disponibilidad = aceptado_fuera_de_disponibilidad

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def franja(self) -> FranjaHoraria:
        return self._franja

    @property
    def aceptado_fuera_de_disponibilidad(self) -> bool:
        """El asistente aceptó expresamente un bloque que no había declarado."""
        return self._aceptado_fuera_de_disponibilidad

    @property
    def duracion_minutos(self) -> int:
        return self._franja.duracion_minutos

    def es_responsable(self, asistente_id: str) -> bool:
        return self._asistente_id == asistente_id

    def es_del_laboratorio(self, laboratorio_id: str) -> bool:
        return self._laboratorio_id == laboratorio_id

    def traslapa_con(self, otro: Turno) -> bool:
        """Traslape de franjas, sin importar laboratorio ni campus; tocarse no es traslape."""
        if not isinstance(otro, Turno):
            raise ValueError("Solo se puede comprobar el traslape con otro turno.")
        return self._franja.traslapa_con(otro._franja)

    def tramos_por_dia(self) -> tuple[tuple[date, FranjaHoraria], ...]:
        """Tramos diarios del turno; un turno nocturno produce dos o más tramos."""
        return dividir_por_dia(self._franja)

    def minutos_por_semana(self) -> dict[Semana, int]:
        """Minutos del turno atribuidos a cada semana que toca."""
        return {
            semana: fragmento.duracion_minutos
            for semana, fragmento in self._franja.dividir_por_semana()
        }

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Turno) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Turno, self._id))

    def __repr__(self) -> str:
        return (
            f"Turno(id={self._id!r}, laboratorio={self._laboratorio_id!r}, "
            f"asistente={self._asistente_id!r}, inicio={self._franja.inicio.isoformat()}, "
            f"fin={self._franja.fin.isoformat()})"
        )
