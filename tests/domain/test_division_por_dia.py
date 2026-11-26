from datetime import date

import pytest

from domain.objetos_de_valor import FranjaHoraria
from domain.objetos_de_valor.division_por_dia import dividir_por_dia
from tests.domain.fabricas import cr, franja


def test_franja_de_un_solo_dia_produce_un_tramo() -> None:
    tramos = dividir_por_dia(franja(16, 8, 12))

    assert tramos == ((date(2026, 11, 16), franja(16, 8, 12)),)


def test_franja_que_cruza_medianoche_produce_dos_tramos_contiguos() -> None:
    nocturna = FranjaHoraria(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2))

    tramos = dividir_por_dia(nocturna)

    assert [dia for dia, _ in tramos] == [date(2026, 11, 16), date(2026, 11, 17)]
    assert tramos[0][1] == FranjaHoraria(cr(2026, 11, 16, 20), cr(2026, 11, 17, 0))
    assert tramos[1][1] == FranjaHoraria(cr(2026, 11, 17, 0), cr(2026, 11, 17, 2))
    assert sum(t.duracion_minutos for _, t in tramos) == nocturna.duracion_minutos


def test_franja_que_termina_exactamente_a_medianoche_no_crea_tramo_vacio() -> None:
    tramos = dividir_por_dia(FranjaHoraria(cr(2026, 11, 16, 22), cr(2026, 11, 17, 0)))

    assert len(tramos) == 1
    assert tramos[0][0] == date(2026, 11, 16)


def test_franja_de_varios_dias_conserva_continuidad() -> None:
    larga = FranjaHoraria(cr(2026, 11, 16, 12), cr(2026, 11, 19, 6))

    tramos = dividir_por_dia(larga)

    assert len(tramos) == 4
    assert all(tramos[i][1].fin == tramos[i + 1][1].inicio for i in range(3))
    assert sum(t.duracion_minutos for _, t in tramos) == larga.duracion_minutos


def test_rechaza_valores_que_no_son_franjas() -> None:
    with pytest.raises(ValueError, match="franja"):
        dividir_por_dia("2026-11-16")  # type: ignore[arg-type]
