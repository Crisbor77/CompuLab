"""Repositorio de laboratorios en memoria."""

from __future__ import annotations

from typing import Iterable

from domain.entidades.laboratorio import Laboratorio
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioLaboratoriosEnMemoria:
    """Implementa ``RepositorioLaboratorios``."""

    def __init__(self, laboratorios: Iterable[Laboratorio] = ()) -> None:
        self._almacen: AlmacenPorId[Laboratorio] = AlmacenPorId(laboratorios)

    def obtener(self, laboratorio_id: str) -> Laboratorio | None:
        return self._almacen.obtener(laboratorio_id)

    def guardar(self, laboratorio: Laboratorio) -> None:
        self._almacen.guardar(laboratorio)
