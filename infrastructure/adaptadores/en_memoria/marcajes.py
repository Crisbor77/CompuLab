"""Repositorio de marcajes en memoria."""

from __future__ import annotations

from typing import Iterable

from domain.entidades.marcaje import Marcaje
from domain.objetos_de_valor import FranjaHoraria
from infrastructure.adaptadores.en_memoria._base import AlmacenPorId


class RepositorioMarcajesEnMemoria:
    """Implementa ``RepositorioMarcajes``."""

    def __init__(self, marcajes: Iterable[Marcaje] = ()) -> None:
        self._almacen: AlmacenPorId[Marcaje] = AlmacenPorId(marcajes)

    def guardar(self, marcaje: Marcaje) -> None:
        self._almacen.guardar(marcaje)

    def marcajes_en(self, franja: FranjaHoraria) -> tuple[Marcaje, ...]:
        seleccion = [marcaje for marcaje in self._almacen.todos() if _toca(marcaje, franja)]
        return tuple(sorted(seleccion, key=lambda marcaje: (marcaje.entrada, marcaje.id)))


def _toca(marcaje: Marcaje, franja: FranjaHoraria) -> bool:
    if marcaje.salida is None:
        return marcaje.entrada < franja.fin
    return marcaje.entrada < franja.fin and marcaje.salida > franja.inicio
