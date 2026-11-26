"""Puertos del caso de uso «cerrar mes».

También usa ``RepositorioAsistentes``, ``Notificador`` y ``Reloj`` de ``comunes``.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol, runtime_checkable

from domain.entidades.cierre_mensual import CierreMensual
from domain.entidades.marcaje import Marcaje
from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria, PeriodoMensual
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes


@dataclass(frozen=True, slots=True)
class ArchivoBecas:
    """Archivo generado para Becas: nombre y contenido de texto."""

    nombre: str
    contenido: str


@runtime_checkable
class RepositorioCierres(Protocol):
    def obtener(self, periodo: PeriodoMensual) -> CierreMensual | None:
        """El cierre guardado del periodo o ``None`` si el mes no está cerrado."""
        ...

    def guardar(self, cierre: CierreMensual) -> None:
        """Guarda un cierre nuevo; un periodo cerrado no se reemplaza."""
        ...


@runtime_checkable
class GeneradorArchivoBecas(Protocol):
    def generar(self, cierre: CierreMensual) -> ArchivoBecas:
        """Genera el archivo a partir de un cierre ya guardado. Aísla el formato."""
        ...


@runtime_checkable
class RepositorioMarcajes(Protocol):
    def marcajes_en(self, franja: FranjaHoraria) -> tuple[Marcaje, ...]:
        """Marcajes que tocan la franja: completos cuyo intervalo se traslapa con ella
        e incompletos cuya entrada es anterior al fin de la franja. Ordenados por entrada."""
        ...


@runtime_checkable
class ConsultaTurnos(Protocol):
    def obtener(self, turno_id: str) -> Turno | None:
        """Devuelve el turno o ``None`` si no existe."""
        ...


@runtime_checkable
class ConfiguracionTarifas(Protocol):
    def vigentes_en(self, fecha: date) -> TarifasVigentes | None:
        """Versión de tarifas y recargo aplicable a la fecha, o ``None`` si no hay."""
        ...
