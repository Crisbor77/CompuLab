"""Marcaje: entrada y salida reales de un asistente en un turno."""

from __future__ import annotations

from datetime import datetime

from domain.entidades._validacion import exigir_identificador
from domain.excepciones import MarcajeIncompleto
from domain.objetos_de_valor import FranjaHoraria
from domain.zona_horaria import exigir_zona_del_sistema


class Marcaje:
    """Par entrada/salida de un asistente para un turno.

    Las marcas se registran con precisión de minutos en la zona del sistema,
    igual que ``FranjaHoraria``; quien captura la marca (adaptador) descarta los
    segundos. Una entrada sin salida es un marcaje incompleto: bloquea el
    cierre del mes (acuerdos v1.2, 4.9). Las horas que se pagan salen de aquí,
    no del horario planificado.
    """

    __slots__ = ("_id", "_asistente_id", "_turno_id", "_entrada", "_salida")

    def __init__(
        self,
        id: str,
        asistente_id: str,
        turno_id: str,
        entrada: datetime,
        salida: datetime | None = None,
    ) -> None:
        self._id = exigir_identificador(id, "El identificador del marcaje")
        self._asistente_id = exigir_identificador(asistente_id, "El asistente del marcaje")
        self._turno_id = exigir_identificador(turno_id, "El turno del marcaje")
        _validar_marca(entrada, "La entrada")
        self._entrada = entrada
        self._salida: datetime | None = None
        if salida is not None:
            self._fijar_salida(salida)

    @property
    def id(self) -> str:
        return self._id

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def turno_id(self) -> str:
        return self._turno_id

    @property
    def entrada(self) -> datetime:
        return self._entrada

    @property
    def salida(self) -> datetime | None:
        return self._salida

    def esta_completo(self) -> bool:
        return self._salida is not None

    def registrar_salida(self, salida: datetime) -> None:
        """Completa una entrada sin salida; no se puede registrar dos veces."""
        if self._salida is not None:
            raise ValueError("El marcaje ya tiene salida registrada.")
        self._fijar_salida(salida)

    def franja_trabajada(self) -> FranjaHoraria:
        """Intervalo realmente trabajado; exige que el marcaje esté completo."""
        if self._salida is None:
            raise MarcajeIncompleto(self._id)
        return FranjaHoraria(self._entrada, self._salida)

    def minutos_trabajados(self) -> int:
        return self.franja_trabajada().duracion_minutos

    def _fijar_salida(self, salida: datetime) -> None:
        _validar_marca(salida, "La salida")
        if salida <= self._entrada:
            raise ValueError("La salida debe ser posterior a la entrada.")
        self._salida = salida

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Marcaje) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Marcaje, self._id))

    def __repr__(self) -> str:
        salida = self._salida.isoformat() if self._salida else None
        return f"Marcaje(id={self._id!r}, entrada={self._entrada.isoformat()}, salida={salida})"


def _validar_marca(valor: object, descripcion: str) -> None:
    if not isinstance(valor, datetime):
        raise ValueError(f"{descripcion} debe ser una fecha y hora.")
    exigir_zona_del_sistema(valor, descripcion)
    if valor.second != 0 or valor.microsecond != 0:
        raise ValueError(f"{descripcion} utiliza precisión de minutos.")
