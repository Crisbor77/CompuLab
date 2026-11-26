"""Puertos del caso de uso «reservar máquina».

También usa ``Reloj`` de ``comunes``.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from domain.entidades.maquina import Maquina
from domain.entidades.reserva import Reserva
from domain.objetos_de_valor import FranjaHoraria


@runtime_checkable
class RepositorioReservas(Protocol):
    def siguiente_identificador(self) -> str:
        """Identificador libre para una reserva nueva."""
        ...

    def reservas_activas_de_estudiante(self, estudiante_id: str) -> tuple[Reserva, ...]:
        """Reservas del estudiante en estado ``ACTIVA``, de cualquier fecha."""
        ...

    def reservas_de_estudiante_en(
        self, estudiante_id: str, franja: FranjaHoraria
    ) -> tuple[Reserva, ...]:
        """Reservas del estudiante, en cualquier estado, que se traslapan con la franja."""
        ...

    def reservas_de_maquina_en(
        self, maquina_id: str, franja: FranjaHoraria
    ) -> tuple[Reserva, ...]:
        """Reservas de la máquina, en cualquier estado, que se traslapan con la franja."""
        ...

    def guardar(self, reserva: Reserva) -> None:
        """Agrega la reserva o reemplaza la que tenga el mismo identificador."""
        ...


@runtime_checkable
class RepositorioMaquinas(Protocol):
    def obtener(self, maquina_id: str) -> Maquina | None:
        """Devuelve la máquina o ``None`` si no existe."""
        ...


@runtime_checkable
class ConsultaAperturaLaboratorio(Protocol):
    """Consulta compartida de apertura (acuerdos v1.2, 4.3)."""

    def laboratorio_abierto_en(self, laboratorio_id: str, franja: FranjaHoraria) -> bool:
        """``True`` si los turnos del laboratorio cubren toda la franja sin huecos;
        ``False`` si no la cubren o si el laboratorio no existe."""
        ...
