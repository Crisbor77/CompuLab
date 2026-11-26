"""Repositorio de reservas en memoria (caso de uso «reservar máquina»)."""

from __future__ import annotations

from typing import Callable, Iterable

from domain.entidades.reserva import EstadoReserva, Reserva
from domain.objetos_de_valor import FranjaHoraria
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioReservasEnMemoria:
    """Implementa ``RepositorioReservas``."""

    def __init__(self, reservas: Iterable[Reserva] = ()) -> None:
        self._almacen: AlmacenPorId[Reserva] = AlmacenPorId(reservas)
        self._consecutivo = 0

    def siguiente_identificador(self) -> str:
        while True:
            self._consecutivo += 1
            candidato = f"R-{self._consecutivo:04d}"
            if self._almacen.obtener(candidato) is None:
                return candidato

    def obtener(self, reserva_id: str) -> Reserva | None:
        return self._almacen.obtener(reserva_id)

    def guardar(self, reserva: Reserva) -> None:
        self._almacen.guardar(reserva)

    def reservas_activas_de_estudiante(self, estudiante_id: str) -> tuple[Reserva, ...]:
        return self._ordenar(
            r
            for r in self._almacen.todos()
            if r.estudiante_id == estudiante_id and r.estado is EstadoReserva.ACTIVA
        )

    def reservas_de_estudiante_en(
        self, estudiante_id: str, franja: FranjaHoraria
    ) -> tuple[Reserva, ...]:
        return self._filtrar(lambda r: r.estudiante_id == estudiante_id, franja)

    def reservas_de_maquina_en(
        self, maquina_id: str, franja: FranjaHoraria
    ) -> tuple[Reserva, ...]:
        return self._filtrar(lambda r: r.maquina_id == maquina_id, franja)

    def _filtrar(
        self, criterio: Callable[[Reserva], bool], franja: FranjaHoraria
    ) -> tuple[Reserva, ...]:
        return self._ordenar(
            r for r in self._almacen.todos() if criterio(r) and r.traslapa_con(franja)
        )

    @staticmethod
    def _ordenar(reservas: Iterable[Reserva]) -> tuple[Reserva, ...]:
        return tuple(sorted(reservas, key=lambda r: (r.franja.inicio, r.id)))
