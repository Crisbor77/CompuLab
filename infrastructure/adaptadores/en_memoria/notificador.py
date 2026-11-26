"""Notificador en memoria: registra los avisos en lugar de enviarlos."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NotificacionRegistrada:
    destinatario_id: str
    mensaje: str


class NotificadorEnMemoria:
    """Implementa ``Notificador``; no hay correo, SMS ni push reales."""

    def __init__(self) -> None:
        self._enviadas: list[NotificacionRegistrada] = []

    def notificar(self, destinatario_id: str, mensaje: str) -> None:
        self._enviadas.append(NotificacionRegistrada(destinatario_id, mensaje))

    @property
    def enviadas(self) -> tuple[NotificacionRegistrada, ...]:
        return tuple(self._enviadas)
