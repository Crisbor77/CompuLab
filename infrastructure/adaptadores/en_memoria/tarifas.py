"""Configuración de tarifas en memoria."""

from __future__ import annotations

from datetime import date
from typing import Iterable

from domain.objetos_de_valor.tarifas_vigentes import (
    TarifasVigentes,
    seleccionar_tarifas_vigentes,
)


class ConfiguracionTarifasEnMemoria:
    """Implementa ``ConfiguracionTarifas``; la selección de versión vive en el dominio."""

    def __init__(self, versiones: Iterable[TarifasVigentes] = ()) -> None:
        self._versiones: list[TarifasVigentes] = []
        for version in versiones:
            self.registrar(version)

    def registrar(self, version: TarifasVigentes) -> None:
        if not isinstance(version, TarifasVigentes):
            raise ValueError("Solo se registran TarifasVigentes.")
        self._versiones.append(version)

    def vigentes_en(self, fecha: date) -> TarifasVigentes | None:
        return seleccionar_tarifas_vigentes(self._versiones, fecha)
