from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from domain.objetos_de_valor import Semestre


def test_semestre_contiene_sus_fechas_limite() -> None:
    semestre = Semestre("2026-2", date(2026, 7, 1), date(2026, 11, 30))

    assert semestre.contiene_fecha(date(2026, 7, 1))
    assert semestre.contiene_fecha(date(2026, 11, 30))
    assert not semestre.contiene_fecha(date(2026, 12, 1))


def test_permite_un_semestre_de_un_solo_dia() -> None:
    semestre = Semestre("especial", date(2026, 8, 1), date(2026, 8, 1))

    assert semestre.contiene_fecha(date(2026, 8, 1))


@pytest.mark.parametrize("identificador", ["", "   "])
def test_rechaza_identificador_vacio(identificador: str) -> None:
    with pytest.raises(ValueError, match="identificador"):
        Semestre(identificador, date(2026, 7, 1), date(2026, 11, 30))


def test_rechaza_fecha_final_anterior_al_inicio() -> None:
    with pytest.raises(ValueError, match="anterior"):
        Semestre("2026-2", date(2026, 12, 1), date(2026, 7, 1))


def test_semestre_es_inmutable() -> None:
    semestre = Semestre("2026-2", date(2026, 7, 1), date(2026, 11, 30))

    with pytest.raises(FrozenInstanceError):
        semestre.fecha_fin = date(2026, 12, 15)
