"""Laboratorio: está abierto mientras haya un turno de asistente en curso."""

from __future__ import annotations

from typing import Iterable

from domain.entidades._validacion import exigir_identificador, exigir_texto
from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria


class Laboratorio:
    """Laboratorio de un campus. Sus máquinas lo referencian por identificador."""

    __slots__ = ("_id", "_nombre", "_campus")

    def __init__(self, id: str, nombre: str, campus: str) -> None:
        self._id = exigir_identificador(id, "El identificador del laboratorio")
        self._nombre = exigir_texto(nombre, "El nombre del laboratorio")
        self._campus = exigir_texto(campus, "El campus del laboratorio")

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def campus(self) -> str:
        return self._campus

    def esta_abierto_en(self, franja: FranjaHoraria, turnos: Iterable[Turno]) -> bool:
        """Abierto durante toda la franja si los turnos de este laboratorio la cubren sin huecos.

        Varios turnos contiguos (por ejemplo 08:00-10:00 y 10:00-12:00) mantienen
        el laboratorio abierto de forma continua. Los turnos de otros
        laboratorios se ignoran. Recibe los turnos ya cargados; no consulta
        repositorios.
        """
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("La apertura se consulta para una franja.")
        propios = sorted(
            (turno.franja for turno in turnos if self._es_turno_propio(turno)),
            key=lambda franja_turno: franja_turno.inicio,
        )
        cubierto_hasta = franja.inicio
        for franja_turno in propios:
            if franja_turno.inicio > cubierto_hasta:
                break  # Hay un hueco antes de este turno.
            if franja_turno.fin > cubierto_hasta:
                cubierto_hasta = franja_turno.fin
            if cubierto_hasta >= franja.fin:
                return True
        return cubierto_hasta >= franja.fin

    def _es_turno_propio(self, turno: Turno) -> bool:
        if not isinstance(turno, Turno):
            raise ValueError("La apertura solo se calcula con turnos.")
        return turno.es_del_laboratorio(self._id)

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Laboratorio) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Laboratorio, self._id))

    def __repr__(self) -> str:
        return f"Laboratorio(id={self._id!r}, campus={self._campus!r})"
