from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from domain.objetos_de_valor import PeriodoMensual


def test_obtiene_periodo_desde_una_fecha() -> None:
    assert PeriodoMensual.desde_fecha(date(2026, 11, 30)) == PeriodoMensual(2026, 11)


@pytest.mark.parametrize("mes", [0, 13])
def test_rechaza_meses_fuera_de_rango(mes: int) -> None:
    with pytest.raises(ValueError, match="mes"):
        PeriodoMensual(2026, mes)


def test_mes_anterior_en_enero_cruza_al_anio_anterior() -> None:
    assert PeriodoMensual(2026, 1).anterior() == PeriodoMensual(2025, 12)


def test_mes_siguiente_en_diciembre_cruza_al_anio_siguiente() -> None:
    assert PeriodoMensual(2026, 12).siguiente() == PeriodoMensual(2027, 1)


@pytest.mark.parametrize(
    ("anio", "mes", "ultimo_dia"),
    [(2024, 2, 29), (2025, 2, 28), (2026, 4, 30), (2026, 12, 31)],
)
def test_calcula_fecha_final_calendario(anio: int, mes: int, ultimo_dia: int) -> None:
    assert PeriodoMensual(anio, mes).fecha_fin == date(anio, mes, ultimo_dia)


def test_contiene_primer_y_ultimo_dia_pero_no_el_siguiente() -> None:
    periodo = PeriodoMensual(2026, 11)

    assert periodo.contiene_fecha(date(2026, 11, 1))
    assert periodo.contiene_fecha(date(2026, 11, 30))
    assert not periodo.contiene_fecha(date(2026, 12, 1))


def test_calcula_el_ultimo_dia_en_el_limite_de_fechas_representables() -> None:
    assert PeriodoMensual(9999, 12).fecha_fin == date(9999, 12, 31)


@pytest.mark.parametrize(
    ("periodo", "metodo"),
    [
        (PeriodoMensual(1, 1), "anterior"),
        (PeriodoMensual(9999, 12), "siguiente"),
    ],
)
def test_rechaza_navegacion_fuera_de_fechas_representables(
    periodo: PeriodoMensual, metodo: str
) -> None:
    with pytest.raises(ValueError, match="representable"):
        getattr(periodo, metodo)()


def test_periodo_mensual_es_inmutable() -> None:
    periodo = PeriodoMensual(2026, 11)

    with pytest.raises(FrozenInstanceError):
        periodo.mes = 12
