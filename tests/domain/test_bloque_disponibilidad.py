from dataclasses import FrozenInstanceError
from datetime import datetime, time, timezone

import pytest

from domain.objetos_de_valor import BloqueDisponibilidad, FranjaHoraria

UTC = timezone.utc


def test_calcula_duracion_del_bloque_en_minutos() -> None:
    bloque = BloqueDisponibilidad(0, time(8, 0), time(10, 30))

    assert bloque.duracion_minutos == 150


@pytest.mark.parametrize("dia", [-1, 7])
def test_rechaza_dia_fuera_de_rango(dia: int) -> None:
    with pytest.raises(ValueError, match="día"):
        BloqueDisponibilidad(dia, time(8, 0), time(10, 0))


@pytest.mark.parametrize(("inicio", "fin"), [(time(8, 0), time(8, 0)), (time(10, 0), time(8, 0))])
def test_rechaza_bloque_vacio_o_invertido(inicio: time, fin: time) -> None:
    with pytest.raises(ValueError, match="posterior"):
        BloqueDisponibilidad(0, inicio, fin)


def test_rechaza_precision_de_segundos() -> None:
    with pytest.raises(ValueError, match="precisión de minutos"):
        BloqueDisponibilidad(0, time(8, 0, 1), time(10, 0))


def test_rechaza_horas_con_zona_horaria() -> None:
    with pytest.raises(ValueError, match="no llevan zona horaria"):
        BloqueDisponibilidad(0, time(8, 0, tzinfo=UTC), time(10, 0))


def test_contiene_una_franja_en_los_limites_exactos() -> None:
    bloque = BloqueDisponibilidad(0, time(8, 0), time(12, 0))
    franja = FranjaHoraria(
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),  # Lunes.
        datetime(2026, 11, 16, 12, 0, tzinfo=UTC),
    )

    assert bloque.contiene(franja)


def test_no_contiene_franja_de_otro_dia_o_parcialmente_fuera() -> None:
    bloque = BloqueDisponibilidad(0, time(8, 0), time(12, 0))
    otro_dia = FranjaHoraria(
        datetime(2026, 11, 17, 9, 0, tzinfo=UTC),
        datetime(2026, 11, 17, 10, 0, tzinfo=UTC),
    )
    parcial = FranjaHoraria(
        datetime(2026, 11, 16, 11, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 12, 1, tzinfo=UTC),
    )

    assert not bloque.contiene(otro_dia)
    assert not bloque.contiene(parcial)


def test_no_contiene_una_franja_que_cruza_medianoche() -> None:
    bloque = BloqueDisponibilidad(6, time(20, 0), time(23, 59))
    franja = FranjaHoraria(
        datetime(2026, 11, 22, 23, 0, tzinfo=UTC),  # Domingo.
        datetime(2026, 11, 23, 0, 0, tzinfo=UTC),
    )

    assert not bloque.contiene(franja)


def test_bloque_disponibilidad_es_inmutable() -> None:
    bloque = BloqueDisponibilidad(0, time(8, 0), time(10, 0))

    with pytest.raises(FrozenInstanceError):
        bloque.hora_fin = time(11, 0)
