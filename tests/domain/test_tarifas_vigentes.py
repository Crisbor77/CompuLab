from datetime import date
from decimal import Decimal

import pytest

from domain.entidades.asistente import Categoria
from domain.objetos_de_valor.tarifas_vigentes import (
    TarifasVigentes,
    seleccionar_tarifas_vigentes,
)
from tests.domain.fabricas import cr

TARIFAS = {Categoria.A: Decimal("1500.00"), Categoria.B: Decimal("1800.00")}


def tarifas(desde: date, recargo: str = "0.25", registrado=None, por_categoria=None):
    return TarifasVigentes(
        desde, registrado or cr(2026, 7, 1, 9), por_categoria or TARIFAS, Decimal(recargo)
    )


def test_expone_tarifa_por_categoria_y_recargo() -> None:
    version = tarifas(date(2026, 7, 1))

    assert version.tarifa_para(Categoria.B) == Decimal("1800.00")
    assert version.porcentaje_recargo == Decimal("0.25")


def test_es_inmutable_con_atributos_privados() -> None:
    version = tarifas(date(2026, 7, 1))

    assert all(nombre.startswith("_") for nombre in TarifasVigentes.__slots__)
    with pytest.raises(AttributeError):
        version.porcentaje_recargo = Decimal("0.5")  # type: ignore[misc]


def test_copia_las_tarifas_para_que_un_cambio_externo_no_lo_altere() -> None:
    origen = dict(TARIFAS)
    version = tarifas(date(2026, 7, 1), por_categoria=origen)

    origen[Categoria.A] = Decimal("1.00")

    assert version.tarifa_para(Categoria.A) == Decimal("1500.00")


@pytest.mark.parametrize(
    "por_categoria",
    [
        {Categoria.A: Decimal("1500")},
        {Categoria.A: Decimal("1500"), Categoria.B: 1800.0},
        {Categoria.A: Decimal("0"), Categoria.B: Decimal("1800")},
        {Categoria.A: Decimal("NaN"), Categoria.B: Decimal("1800")},
    ],
)
def test_exige_una_tarifa_decimal_positiva_por_categoria(por_categoria) -> None:
    with pytest.raises(ValueError, match="tarifa"):
        tarifas(date(2026, 7, 1), por_categoria=por_categoria)


@pytest.mark.parametrize("recargo", ["-0.1", "Infinity"])
def test_rechaza_recargo_negativo_o_no_finito(recargo: str) -> None:
    with pytest.raises(ValueError, match="recargo"):
        tarifas(date(2026, 7, 1), recargo=recargo)


def test_selecciona_la_version_vigente_mas_reciente() -> None:
    julio = tarifas(date(2026, 7, 1))
    noviembre = tarifas(date(2026, 11, 1), recargo="0.30")
    correccion = tarifas(date(2026, 11, 1), recargo="0.35", registrado=cr(2026, 11, 3, 8))
    versiones = [noviembre, correccion, julio]

    assert seleccionar_tarifas_vigentes(versiones, date(2026, 10, 31)) == julio
    assert seleccionar_tarifas_vigentes(versiones, date(2026, 11, 15)) == correccion
    assert seleccionar_tarifas_vigentes(versiones, date(2026, 6, 30)) is None
