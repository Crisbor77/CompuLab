"""Almacén por identificador reutilizado por los repositorios en memoria."""

from __future__ import annotations

from typing import Generic, Iterable, Protocol, TypeVar


class _ConIdentificador(Protocol):
    @property
    def id(self) -> str: ...


E = TypeVar("E", bound=_ConIdentificador)


class AlmacenPorId(Generic[E]):
    """Diccionario determinista; ``guardar`` agrega o reemplaza por identificador."""

    def __init__(self, iniciales: Iterable[E] = ()) -> None:
        self._elementos: dict[str, E] = {}
        for elemento in iniciales:
            self.guardar(elemento)

    def obtener(self, identificador: str) -> E | None:
        return self._elementos.get(identificador)

    def guardar(self, elemento: E) -> None:
        self._elementos[elemento.id] = elemento

    def todos(self) -> tuple[E, ...]:
        return tuple(self._elementos[clave] for clave in sorted(self._elementos))
