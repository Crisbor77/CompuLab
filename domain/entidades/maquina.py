"""Máquina de un laboratorio y su estado de servicio."""

from __future__ import annotations

from enum import Enum

from domain.entidades._validacion import exigir_identificador
from domain.excepciones import MaquinaFueraDeServicio


class EstadoMaquina(Enum):
    EN_SERVICIO = "en_servicio"
    FUERA_DE_SERVICIO = "fuera_de_servicio"


class Maquina:
    """Máquina identificable dentro de un laboratorio.

    Solo modela el estado necesario para reservar. Cancelar las reservas
    afectadas y avisar a los estudiantes (flujo de mantenimiento) se diseña,
    pero no se programa.
    """

    __slots__ = ("_id", "_laboratorio_id", "_estado")

    def __init__(
        self,
        id: str,
        laboratorio_id: str,
        estado: EstadoMaquina = EstadoMaquina.EN_SERVICIO,
    ) -> None:
        self._id = exigir_identificador(id, "El identificador de la máquina")
        self._laboratorio_id = exigir_identificador(
            laboratorio_id, "El laboratorio de la máquina"
        )
        if not isinstance(estado, EstadoMaquina):
            raise ValueError("El estado de la máquina debe ser un EstadoMaquina.")
        self._estado = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def estado(self) -> EstadoMaquina:
        return self._estado

    def esta_en_servicio(self) -> bool:
        return self._estado is EstadoMaquina.EN_SERVICIO

    def pertenece_a(self, laboratorio_id: str) -> bool:
        return self._laboratorio_id == laboratorio_id

    def verificar_reservable(self) -> None:
        """Lanza ``MaquinaFueraDeServicio`` si la máquina no se puede reservar."""
        if not self.esta_en_servicio():
            raise MaquinaFueraDeServicio(self._id)

    def marcar_fuera_de_servicio(self) -> None:
        self._estado = EstadoMaquina.FUERA_DE_SERVICIO

    def marcar_reparada(self) -> None:
        self._estado = EstadoMaquina.EN_SERVICIO

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Maquina) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Maquina, self._id))

    def __repr__(self) -> str:
        return f"Maquina(id={self._id!r}, estado={self._estado.value!r})"
