from datetime import date
from decimal import Decimal

import pytest

from domain.entidades.asistente import Categoria
from domain.entidades.cierre_mensual import CierreMensual, LineaCierre, TarifaAplicada
from domain.objetos_de_valor import PeriodoMensual
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.puertos.cierre_mensual import GeneradorArchivoBecas, RepositorioCierres
from infrastructure.adaptadores.en_memoria.cierres import (
    GeneradorArchivoBecasEnMemoria,
    RepositorioCierresEnMemoria,
)
from tests.domain.fabricas import cr

TARIFAS = TarifasVigentes(
    date(2026, 7, 1), cr(2026, 7, 1, 9),
    {Categoria.A: Decimal("1500"), Categoria.B: Decimal("1800")}, Decimal("0.25"),
)


def cierre() -> CierreMensual:
    linea = LineaCierre("A-1", Categoria.A, 150, 120, 30, 60, Decimal("3375.00"),
                        (TarifaAplicada(date(2026, 7, 1), Decimal("1500"), Decimal("0.25")),))
    return CierreMensual(PeriodoMensual(2026, 11), cr(2026, 12, 1, 8), (linea,), (TARIFAS,), ())


def test_implementan_sus_puertos() -> None:
    assert isinstance(RepositorioCierresEnMemoria(), RepositorioCierres)
    assert isinstance(GeneradorArchivoBecasEnMemoria(), GeneradorArchivoBecas)


def test_repositorio_guarda_y_obtiene_por_periodo_sin_reemplazar() -> None:
    repo = RepositorioCierresEnMemoria()
    c = cierre()

    repo.guardar(c)

    assert repo.obtener(PeriodoMensual(2026, 11)) is c
    assert repo.obtener(PeriodoMensual(2026, 10)) is None
    with pytest.raises(ValueError, match="ya está cerrado"):
        repo.guardar(cierre())


def test_generador_produce_csv_provisional_en_memoria() -> None:
    generador = GeneradorArchivoBecasEnMemoria()

    archivo = generador.generar(cierre())

    assert archivo.nombre == "becas_2026-11_PROVISIONAL.csv"
    assert archivo.contenido.splitlines() == [
        GeneradorArchivoBecasEnMemoria.ENCABEZADO,
        "A-1,A,150,120,30,60,3375.00",
    ]
    assert generador.generados == (archivo,)
