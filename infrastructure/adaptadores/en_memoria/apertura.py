"""Consulta de apertura de laboratorios en memoria (acuerdos v1.2, 4.3)."""

from __future__ import annotations

from domain.objetos_de_valor import FranjaHoraria
from infrastructure.adaptadores.en_memoria.laboratorios import RepositorioLaboratoriosEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria


class ConsultaAperturaEnMemoria:
    """Implementa ``ConsultaAperturaLaboratorio``.

    Solo carga datos; la regla de apertura es ``Laboratorio.esta_abierto_en``.
    Permite probar «reservar máquina» cargando turnos directamente, sin ejecutar
    «asignar turno».
    """

    def __init__(
        self,
        laboratorios: RepositorioLaboratoriosEnMemoria,
        turnos: RepositorioTurnosEnMemoria,
    ) -> None:
        self._laboratorios = laboratorios
        self._turnos = turnos

    def laboratorio_abierto_en(self, laboratorio_id: str, franja: FranjaHoraria) -> bool:
        laboratorio = self._laboratorios.obtener(laboratorio_id)
        if laboratorio is None:
            return False
        turnos = self._turnos.turnos_de_laboratorio_en(laboratorio_id, franja)
        return laboratorio.esta_abierto_en(franja, turnos)
