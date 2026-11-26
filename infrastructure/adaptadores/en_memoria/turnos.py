"""Repositorio de turnos en memoria (caso de uso «asignar turno» y consultas)."""

from __future__ import annotations

from typing import Callable, Iterable

from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioTurnosEnMemoria:
    """Implementa ``RepositorioTurnos`` y ``ConsultaTurnos``."""

    def __init__(self, turnos: Iterable[Turno] = ()) -> None:
        self._almacen: AlmacenPorId[Turno] = AlmacenPorId(turnos)
        self._consecutivo = 0

    def siguiente_identificador(self) -> str:
        while True:
            self._consecutivo += 1
            candidato = f"T-{self._consecutivo:04d}"
            if self._almacen.obtener(candidato) is None:
                return candidato

    def obtener(self, turno_id: str) -> Turno | None:
        return self._almacen.obtener(turno_id)

    def guardar(self, turno: Turno) -> None:
        self._almacen.guardar(turno)

    def turnos_de_asistente_en(
        self, asistente_id: str, franja: FranjaHoraria
    ) -> tuple[Turno, ...]:
        return self._filtrar(lambda turno: turno.es_responsable(asistente_id), franja)

    def turnos_de_laboratorio_en(
        self, laboratorio_id: str, franja: FranjaHoraria
    ) -> tuple[Turno, ...]:
        """Usado por la consulta de apertura en memoria."""
        return self._filtrar(lambda turno: turno.es_del_laboratorio(laboratorio_id), franja)

    def _filtrar(
        self, criterio: Callable[[Turno], bool], franja: FranjaHoraria
    ) -> tuple[Turno, ...]:
        seleccion = [
            turno
            for turno in self._almacen.todos()
            if criterio(turno) and turno.franja.traslapa_con(franja)
        ]
        return tuple(sorted(seleccion, key=lambda turno: (turno.franja.inicio, turno.id)))
