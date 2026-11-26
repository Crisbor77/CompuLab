"""Repositorio de asistentes en memoria."""

from __future__ import annotations

from typing import Iterable

from domain.entidades.asistente import Asistente
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioAsistentesEnMemoria:
    """Implementa ``RepositorioAsistentes``. ``guardar`` sirve para preparar datos."""

    def __init__(self, asistentes: Iterable[Asistente] = ()) -> None:
        self._almacen: AlmacenPorId[Asistente] = AlmacenPorId(asistentes)

    def obtener(self, asistente_id: str) -> Asistente | None:
        return self._almacen.obtener(asistente_id)

    def guardar(self, asistente: Asistente) -> None:
        self._almacen.guardar(asistente)
