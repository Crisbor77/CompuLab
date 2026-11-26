"""Puertos compartidos por varios casos de uso."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol, runtime_checkable

from domain.entidades.asistente import Asistente
from domain.entidades.laboratorio import Laboratorio


@runtime_checkable
class Reloj(Protocol):
    """Fuente de la fecha y hora actual, siempre en America/Costa_Rica."""

    def ahora(self) -> datetime: ...


@runtime_checkable
class Notificador(Protocol):
    """Salida de avisos a estudiantes, asistentes o coordinadores."""

    def notificar(self, destinatario_id: str, mensaje: str) -> None: ...


@runtime_checkable
class RepositorioAsistentes(Protocol):
    def obtener(self, asistente_id: str) -> Asistente | None:
        """Devuelve el asistente o ``None`` si no existe."""
        ...


@runtime_checkable
class RepositorioLaboratorios(Protocol):
    def obtener(self, laboratorio_id: str) -> Laboratorio | None:
        """Devuelve el laboratorio o ``None`` si no existe."""
        ...
