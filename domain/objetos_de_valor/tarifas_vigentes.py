"""Versión de las tarifas por categoría y del porcentaje de recargo, con vigencia.

La Coordinación de Soporte cambia estos valores casi cada semestre; por eso no
son constantes: se registran versiones con la fecha desde la que aplican, igual
que ``TopeSemanalVigente``. Cómo se aplica el recargo se define en el contrato
de «Cerrar mes»; este objeto solo conserva los valores.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from types import MappingProxyType
from typing import Iterable, Mapping

from domain.entidades.asistente import Categoria


class TarifasVigentes:
    """Objeto de valor inmutable con atributos privados."""

    __slots__ = ("_vigente_desde", "_registrado_en", "_tarifa_por_hora", "_porcentaje_recargo")

    def __init__(
        self,
        vigente_desde: date,
        registrado_en: datetime,
        tarifa_por_hora: Mapping[Categoria, Decimal],
        porcentaje_recargo: Decimal,
    ) -> None:
        if type(vigente_desde) is not date:
            raise ValueError("La vigencia de las tarifas debe ser una fecha sin hora.")
        if not isinstance(registrado_en, datetime) or registrado_en.utcoffset() is None:
            raise ValueError("La fecha de registro de las tarifas debe incluir zona horaria.")
        if not isinstance(tarifa_por_hora, Mapping):
            raise ValueError("Las tarifas deben indicarse por categoría.")
        if set(tarifa_por_hora) != set(Categoria):
            raise ValueError("Debe existir exactamente una tarifa por cada categoría.")
        for tarifa in tarifa_por_hora.values():
            if not _es_decimal_finito(tarifa) or tarifa <= 0:
                raise ValueError("Cada tarifa por hora debe ser un Decimal positivo.")
        if not _es_decimal_finito(porcentaje_recargo) or porcentaje_recargo < 0:
            raise ValueError("El porcentaje de recargo debe ser un Decimal no negativo.")

        object.__setattr__(self, "_vigente_desde", vigente_desde)
        object.__setattr__(self, "_registrado_en", registrado_en)
        object.__setattr__(self, "_tarifa_por_hora", MappingProxyType(dict(tarifa_por_hora)))
        object.__setattr__(self, "_porcentaje_recargo", porcentaje_recargo)

    def __setattr__(self, nombre: str, valor: object) -> None:
        raise AttributeError("TarifasVigentes es inmutable.")

    @property
    def vigente_desde(self) -> date:
        return self._vigente_desde

    @property
    def registrado_en(self) -> datetime:
        return self._registrado_en

    @property
    def porcentaje_recargo(self) -> Decimal:
        return self._porcentaje_recargo

    def tarifa_para(self, categoria: Categoria) -> Decimal:
        if not isinstance(categoria, Categoria):
            raise ValueError("La tarifa se consulta para una Categoria.")
        return self._tarifa_por_hora[categoria]

    def aplica_a(self, fecha: date) -> bool:
        if type(fecha) is not date:
            raise ValueError("La vigencia se comprueba contra una fecha sin hora.")
        return self._vigente_desde <= fecha

    def _clave(self) -> tuple:
        return (
            self._vigente_desde,
            self._registrado_en,
            tuple(sorted((c.value, t) for c, t in self._tarifa_por_hora.items())),
            self._porcentaje_recargo,
        )

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, TarifasVigentes) and otro._clave() == self._clave()

    def __hash__(self) -> int:
        return hash(self._clave())

    def __repr__(self) -> str:
        return (
            f"TarifasVigentes(vigente_desde={self._vigente_desde.isoformat()}, "
            f"recargo={self._porcentaje_recargo})"
        )


def seleccionar_tarifas_vigentes(
    versiones: Iterable[TarifasVigentes], fecha: date
) -> TarifasVigentes | None:
    """Mayor ``vigente_desde`` <= fecha; en empate, el registro más reciente."""
    aplicables = [version for version in versiones if version.aplica_a(fecha)]
    if not aplicables:
        return None
    return max(aplicables, key=lambda version: (version.vigente_desde, version.registrado_en))


def _es_decimal_finito(valor: object) -> bool:
    return isinstance(valor, Decimal) and valor.is_finite()
