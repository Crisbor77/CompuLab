"""Reserva de una máquina por un estudiante (contrato 2 de ``docs/contratos.md``)."""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum

from domain.entidades._validacion import exigir_identificador
from domain.excepciones import (
    DuracionMaximaExcedida,
    FranjaEnElPasado,
    PresentacionFueraDeTiempo,
)
from domain.objetos_de_valor import FranjaHoraria, Semana
from domain.zona_horaria import exigir_zona_del_sistema


class EstadoReserva(Enum):
    ACTIVA = "activa"
    VENCIDA = "vencida"  # No se presentó dentro de la tolerancia.
    CANCELADA = "cancelada"  # Máquina fuera de servicio o turno caído (flujo solo diseñado).


class Reserva:
    """Reserva de una máquina en una franja.

    Vigencia en el instante ``t``: está ``ACTIVA``, ``t < fin`` y no venció por
    inasistencia. El estudiante puede presentarse mientras ``t < inicio + 15 min``;
    al cumplirse exactamente los 15 minutos sin presentarse, la reserva vence y la
    máquina vuelve a estar disponible. Todo instante llega como parámetro (reloj
    inyectado en el caso de uso); la entidad nunca consulta el reloj real.
    """

    DURACION_MAXIMA = timedelta(hours=2)
    TOLERANCIA_PRESENTACION = timedelta(minutes=15)

    __slots__ = (
        "_id",
        "_estudiante_id",
        "_maquina_id",
        "_laboratorio_id",
        "_franja",
        "_estado",
        "_presentada_en",
    )

    def __init__(
        self,
        id: str,
        estudiante_id: str,
        maquina_id: str,
        laboratorio_id: str,
        franja: FranjaHoraria,
        estado: EstadoReserva = EstadoReserva.ACTIVA,
        presentada_en: datetime | None = None,
    ) -> None:
        self._id = exigir_identificador(id, "El identificador de la reserva")
        self._estudiante_id = exigir_identificador(estudiante_id, "El estudiante de la reserva")
        self._maquina_id = exigir_identificador(maquina_id, "La máquina de la reserva")
        self._laboratorio_id = exigir_identificador(
            laboratorio_id, "El laboratorio de la reserva"
        )
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("La reserva requiere una FranjaHoraria.")
        exigir_zona_del_sistema(franja.inicio, "El inicio de la reserva")
        exigir_zona_del_sistema(franja.fin, "El fin de la reserva")
        Reserva.verificar_duracion(franja)
        if not isinstance(estado, EstadoReserva):
            raise ValueError("El estado de la reserva debe ser un EstadoReserva.")
        self._franja = franja
        self._estado = estado
        self._presentada_en: datetime | None = None
        if presentada_en is not None:
            if estado is EstadoReserva.VENCIDA:
                raise ValueError("Una reserva vencida no puede tener presentación registrada.")
            self._validar_instante_de_presentacion(presentada_en)
            self._presentada_en = presentada_en

    # -- Reglas sin instancia --------------------------------------------------

    @staticmethod
    def verificar_que_no_empezo(franja: FranjaHoraria, ahora: datetime) -> None:
        """Solo se reserva una franja que todavía no empezó (E2)."""
        _exigir_instante(ahora)
        if franja.inicio <= ahora:
            raise FranjaEnElPasado(franja.inicio, ahora)

    @classmethod
    def verificar_duracion(cls, franja: FranjaHoraria) -> None:
        """Una reserva no puede pasar de dos horas (E3)."""
        maximo = int(cls.DURACION_MAXIMA.total_seconds() // 60)
        if franja.duracion_minutos > maximo:
            raise DuracionMaximaExcedida(franja.duracion_minutos, maximo)

    # -- Lectura ---------------------------------------------------------------

    @property
    def id(self) -> str:
        return self._id

    @property
    def estudiante_id(self) -> str:
        return self._estudiante_id

    @property
    def maquina_id(self) -> str:
        return self._maquina_id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def franja(self) -> FranjaHoraria:
        return self._franja

    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    @property
    def presentada_en(self) -> datetime | None:
        return self._presentada_en

    @property
    def limite_presentacion(self) -> datetime:
        """Primer instante en que, sin presentarse, la reserva ya está vencida."""
        return self._franja.inicio + self.TOLERANCIA_PRESENTACION

    # -- Reglas temporales -----------------------------------------------------

    def vencio_por_inasistencia_en(self, instante: datetime) -> bool:
        _exigir_instante(instante)
        if self._estado is EstadoReserva.VENCIDA:
            return True
        return (
            self._estado is EstadoReserva.ACTIVA
            and self._presentada_en is None
            and instante >= self.limite_presentacion
        )

    def esta_vigente_en(self, instante: datetime) -> bool:
        """Activa, sin terminar y sin vencer: cuenta como «reserva activa» y ocupa la máquina."""
        _exigir_instante(instante)
        return (
            self._estado is EstadoReserva.ACTIVA
            and instante < self._franja.fin
            and not self.vencio_por_inasistencia_en(instante)
        )

    def cuenta_para_horas_semanales_en(self, instante: datetime) -> bool:
        """Las reservas vencidas o canceladas no suman horas reservadas."""
        _exigir_instante(instante)
        return self._estado is EstadoReserva.ACTIVA and not self.vencio_por_inasistencia_en(
            instante
        )

    def traslapa_con(self, franja: FranjaHoraria) -> bool:
        return self._franja.traslapa_con(franja)

    def minutos_por_semana(self) -> dict[Semana, int]:
        return {
            semana: fragmento.duracion_minutos
            for semana, fragmento in self._franja.dividir_por_semana()
        }

    # -- Transiciones ----------------------------------------------------------

    def registrar_presentacion(self, instante: datetime) -> None:
        """El estudiante llegó: válido si está activa y ``inicio <= instante < inicio + 15 min``."""
        if self._estado is not EstadoReserva.ACTIVA or self._presentada_en is not None:
            raise PresentacionFueraDeTiempo(self._id)
        self._validar_instante_de_presentacion(instante)
        self._presentada_en = instante

    def vencer_si_corresponde(self, instante: datetime) -> bool:
        """Pasa a ``VENCIDA`` si no se presentó a tiempo. Devuelve si cambió de estado."""
        if self._estado is EstadoReserva.ACTIVA and self.vencio_por_inasistencia_en(instante):
            self._estado = EstadoReserva.VENCIDA
            return True
        return False

    def cancelar(self) -> None:
        """Cancelación por máquina fuera de servicio o turno caído (flujo solo diseñado)."""
        if self._estado is not EstadoReserva.ACTIVA:
            raise ValueError("Solo se puede cancelar una reserva activa.")
        self._estado = EstadoReserva.CANCELADA

    def _validar_instante_de_presentacion(self, instante: datetime) -> None:
        _exigir_instante(instante)
        if not self._franja.inicio <= instante < self.limite_presentacion:
            raise PresentacionFueraDeTiempo(self._id)

    # -- Identidad -------------------------------------------------------------

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Reserva) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Reserva, self._id))

    def __repr__(self) -> str:
        return (
            f"Reserva(id={self._id!r}, maquina={self._maquina_id!r}, "
            f"estado={self._estado.value!r}, inicio={self._franja.inicio.isoformat()})"
        )


def _exigir_instante(instante: object) -> None:
    if not isinstance(instante, datetime) or instante.utcoffset() is None:
        raise ValueError("El instante debe ser una fecha y hora con zona horaria.")
