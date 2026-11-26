"""Reglas de reserva que exigen comparar varias reservas (contrato 2, pasos 7 a 9).

Recibe las reservas ya cargadas por el caso de uso y el instante actual del
``Reloj``; no consulta repositorios ni el reloj real.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable

from domain.entidades.reserva import Reserva
from domain.excepciones import HorasSemanalesExcedidas, MaquinaOcupada, ReservaActivaExistente


class ServicioReservas:
    """Una reserva vigente por estudiante, seis horas por semana y máquina sin choques."""

    MAXIMO_SEMANAL = timedelta(hours=6)

    def verificar_sin_otra_vigente(
        self, nueva: Reserva, reservas_del_estudiante: Iterable[Reserva], ahora: datetime
    ) -> None:
        """E7: el estudiante no puede tener otra reserva vigente, en ninguna franja."""
        for reserva in self._otras(nueva, reservas_del_estudiante):
            if reserva.estudiante_id == nueva.estudiante_id and reserva.esta_vigente_en(ahora):
                raise ReservaActivaExistente(nueva.estudiante_id, reserva.id)

    def verificar_horas_semanales(
        self, nueva: Reserva, reservas_del_estudiante: Iterable[Reserva], ahora: datetime
    ) -> None:
        """E8: en cada semana que toca la nueva, el total no puede pasar de seis horas."""
        maximo = int(self.MAXIMO_SEMANAL.total_seconds() // 60)
        contables = [
            reserva
            for reserva in self._otras(nueva, reservas_del_estudiante)
            if reserva.estudiante_id == nueva.estudiante_id
            and reserva.cuenta_para_horas_semanales_en(ahora)
        ]
        for semana, minutos_nuevos in sorted(nueva.minutos_por_semana().items()):
            previos = sum(reserva.minutos_por_semana().get(semana, 0) for reserva in contables)
            total = previos + minutos_nuevos
            if total > maximo:
                raise HorasSemanalesExcedidas(nueva.estudiante_id, semana, total, maximo)

    def verificar_maquina_libre(
        self, nueva: Reserva, reservas_de_la_maquina: Iterable[Reserva], ahora: datetime
    ) -> None:
        """E9: ninguna reserva vigente de la misma máquina puede traslaparse."""
        conflictos = tuple(
            reserva.id
            for reserva in self._otras(nueva, reservas_de_la_maquina)
            if reserva.maquina_id == nueva.maquina_id
            and reserva.esta_vigente_en(ahora)
            and reserva.traslapa_con(nueva.franja)
        )
        if conflictos:
            raise MaquinaOcupada(nueva.maquina_id, conflictos)

    @staticmethod
    def _otras(nueva: Reserva, reservas: Iterable[Reserva]) -> tuple[Reserva, ...]:
        if not isinstance(nueva, Reserva):
            raise ValueError("La validación requiere la Reserva nueva.")
        lista = tuple(reservas)
        if not all(isinstance(reserva, Reserva) for reserva in lista):
            raise ValueError("Las reservas existentes deben ser Reserva.")
        return tuple(reserva for reserva in lista if reserva.id != nueva.id)
