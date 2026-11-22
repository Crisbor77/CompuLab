from dataclasses import FrozenInstanceError
from datetime import date, datetime, timezone

import pytest

from domain.objetos_de_valor import Semana, TopeSemanalVigente

UTC = timezone.utc


def test_tope_aplica_desde_su_semana_de_inicio_hacia_adelante() -> None:
    tope = TopeSemanalVigente(
        600,
        Semana(date(2026, 11, 16)),
        datetime(2026, 11, 18, 10, 30, 45, tzinfo=UTC),
    )

    assert not tope.aplica_a(Semana(date(2026, 11, 9)))
    assert tope.aplica_a(Semana(date(2026, 11, 16)))
    assert tope.aplica_a(Semana(date(2026, 11, 23)))


@pytest.mark.parametrize("minutos", [0, -60, 1.5, True])
def test_rechaza_minutos_no_enteros_o_no_positivos(minutos: object) -> None:
    with pytest.raises(ValueError, match="minutos"):
        TopeSemanalVigente(
            minutos,  # type: ignore[arg-type]
            Semana(date(2026, 11, 16)),
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        )


def test_rechaza_registro_sin_zona_horaria() -> None:
    with pytest.raises(ValueError, match="zona horaria"):
        TopeSemanalVigente(
            600,
            Semana(date(2026, 11, 16)),
            datetime(2026, 11, 16, 8, 0),
        )


def test_tope_semanal_es_inmutable() -> None:
    tope = TopeSemanalVigente(
        600,
        Semana(date(2026, 11, 16)),
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
    )

    with pytest.raises(FrozenInstanceError):
        tope.minutos = 720
