"""Puertos del caso de uso «asignar turno».

También usa ``RepositorioAsistentes`` y ``RepositorioLaboratorios`` de ``comunes``.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria


@runtime_checkable
class RepositorioTurnos(Protocol):
    def siguiente_identificador(self) -> str:
        """Identificador libre para un turno nuevo."""
        ...

    def turnos_de_asistente_en(
        self, asistente_id: str, franja: FranjaHoraria
    ) -> tuple[Turno, ...]:
        """Turnos del asistente, de cualquier laboratorio o campus, que se traslapan
        con la franja; ordenados por inicio."""
        ...

    def guardar(self, turno: Turno) -> None:
        """Agrega el turno o reemplaza el que tenga el mismo identificador."""
        ...
