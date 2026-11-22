from dataclasses import FrozenInstanceError
from datetime import date, timedelta

import pytest

from domain.objetos_de_valor import Semana


@pytest.mark.parametrize(
    ("fecha", "lunes_esperado"),
    [
        (date(2026, 11, 16), date(2026, 11, 16)),
        (date(2026, 11, 18), date(2026, 11, 16)),
        (date(2026, 11, 22), date(2026, 11, 16)),
    ],
)
def test_obtiene_el_lunes_de_la_semana(fecha: date, lunes_esperado: date) -> None:
    assert Semana.desde_fecha(fecha).fecha_inicio == lunes_esperado


def test_semana_termina_el_domingo_y_contiene_sus_limites() -> None:
    semana = Semana(date(2026, 11, 16))

    assert semana.fecha_fin == date(2026, 11, 22)
    assert semana.contiene_fecha(date(2026, 11, 16))
    assert semana.contiene_fecha(date(2026, 11, 22))
    assert not semana.contiene_fecha(date(2026, 11, 23))


def test_siguiente_avanza_siete_dias() -> None:
    semana = Semana(date(2026, 11, 16))

    assert semana.siguiente() == Semana(date(2026, 11, 23))


def test_rechaza_una_fecha_de_inicio_que_no_sea_lunes() -> None:
    with pytest.raises(ValueError, match="lunes"):
        Semana(date(2026, 11, 17))


def test_semana_es_inmutable() -> None:
    semana = Semana(date(2026, 11, 16))

    with pytest.raises(FrozenInstanceError):
        semana.fecha_inicio = semana.fecha_inicio + timedelta(days=7)
