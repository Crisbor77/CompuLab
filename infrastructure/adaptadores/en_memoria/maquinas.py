"""Repositorio de máquinas en memoria."""

from __future__ import annotations

from typing import Iterable

from domain.entidades.maquina import Maquina
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioMaquinasEnMemoria:
    """Implementa ``RepositorioMaquinas``."""

    def __init__(self, maquinas: Iterable[Maquina] = ()) -> None:
        self._almacen: AlmacenPorId[Maquina] = AlmacenPorId(maquinas)

    def obtener(self, maquina_id: str) -> Maquina | None:
        return self._almacen.obtener(maquina_id)

    def guardar(self, maquina: Maquina) -> None:
        self._almacen.guardar(maquina)

    def de_laboratorio(self, laboratorio_id: str) -> tuple[Maquina, ...]:
        """Ayuda para preparar datos y demos; no forma parte del puerto."""
        return tuple(m for m in self._almacen.todos() if m.pertenece_a(laboratorio_id))
