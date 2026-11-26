"""Reglas de asignación que exigen comparar varios turnos (acuerdos v1.2, 4.2).

El servicio recibe los turnos ya cargados por el caso de uso; no consulta
repositorios. Las reglas propias del asistente (activo, disponibilidad) y del
turno (invariantes) viven en sus entidades.
"""

from __future__ import annotations

from typing import Iterable

from domain.entidades.asistente import Asistente
from domain.entidades.turno import Turno
from domain.excepciones import TopeSemanalExcedido, TraslapeDeTurnos


class ServicioAsignacionTurnos:
    """Valida traslapes globales y el tope semanal de cada semana afectada."""

    def validar(
        self, asistente: Asistente, turno_nuevo: Turno, turnos_existentes: Iterable[Turno]
    ) -> None:
        """Lanza la primera regla incumplida: primero traslape, luego tope."""
        propios = self._turnos_del_asistente(asistente, turno_nuevo, turnos_existentes)
        self.verificar_sin_traslapes(asistente, turno_nuevo, propios)
        self.verificar_tope_semanal(asistente, turno_nuevo, propios)

    def verificar_sin_traslapes(
        self, asistente: Asistente, turno_nuevo: Turno, turnos_existentes: Iterable[Turno]
    ) -> None:
        """Ningún turno del asistente puede traslaparse, sin importar laboratorio o campus."""
        propios = self._turnos_del_asistente(asistente, turno_nuevo, turnos_existentes)
        conflictos = tuple(turno.id for turno in propios if turno.traslapa_con(turno_nuevo))
        if conflictos:
            raise TraslapeDeTurnos(asistente.id, conflictos)

    def verificar_tope_semanal(
        self, asistente: Asistente, turno_nuevo: Turno, turnos_existentes: Iterable[Turno]
    ) -> None:
        """En cada semana que toca el turno nuevo, el total no puede superar el tope."""
        propios = self._turnos_del_asistente(asistente, turno_nuevo, turnos_existentes)
        for semana, minutos_nuevos in sorted(turno_nuevo.minutos_por_semana().items()):
            minutos_previos = sum(turno.minutos_por_semana().get(semana, 0) for turno in propios)
            total = minutos_previos + minutos_nuevos
            tope = asistente.tope_para(semana).minutos
            if total > tope:
                raise TopeSemanalExcedido(asistente.id, semana, total, tope)

    @staticmethod
    def _turnos_del_asistente(
        asistente: Asistente, turno_nuevo: Turno, turnos: Iterable[Turno]
    ) -> tuple[Turno, ...]:
        if not isinstance(asistente, Asistente):
            raise ValueError("La validación requiere un Asistente.")
        if not isinstance(turno_nuevo, Turno):
            raise ValueError("La validación requiere el Turno nuevo.")
        if not turno_nuevo.es_responsable(asistente.id):
            raise ValueError("El turno nuevo no pertenece al asistente indicado.")
        lista = tuple(turnos)
        if not all(isinstance(turno, Turno) for turno in lista):
            raise ValueError("Los turnos existentes deben ser Turno.")
        # Solo cuentan los turnos del mismo asistente; un turno con el mismo id es
        # el propio turno nuevo (por ejemplo al revalidarlo) y no se cuenta dos veces.
        return tuple(
            turno
            for turno in lista
            if turno.es_responsable(asistente.id) and turno.id != turno_nuevo.id
        )
