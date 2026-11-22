from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone

import pytest

from domain.objetos_de_valor import FranjaHoraria, Semana

UTC = timezone.utc


def test_calcula_duracion_en_minutos_enteros() -> None:
    franja = FranjaHoraria(
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 9, 30, tzinfo=UTC),
    )

    assert franja.duracion_minutos == 90


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [
        (
            datetime(2026, 11, 16, 8, 0),
            datetime(2026, 11, 16, 9, 0, tzinfo=UTC),
        ),
        (
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
            datetime(2026, 11, 16, 9, 0),
        ),
        (
            datetime(2026, 11, 16, 8, 0),
            datetime(2026, 11, 16, 9, 0),
        ),
    ],
)
def test_rechaza_fechas_sin_zona_horaria(inicio: datetime, fin: datetime) -> None:
    with pytest.raises(ValueError, match="zona horaria"):
        FranjaHoraria(inicio, fin)


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [
        (
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        ),
        (
            datetime(2026, 11, 16, 9, 0, tzinfo=UTC),
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        ),
    ],
)
def test_rechaza_franja_vacia_o_invertida(inicio: datetime, fin: datetime) -> None:
    with pytest.raises(ValueError, match="posterior"):
        FranjaHoraria(inicio, fin)


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [
        (
            datetime(2026, 11, 16, 8, 0, 1, tzinfo=UTC),
            datetime(2026, 11, 16, 9, 0, tzinfo=UTC),
        ),
        (
            datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
            datetime(2026, 11, 16, 9, 0, 0, 1, tzinfo=UTC),
        ),
    ],
)
def test_rechaza_precision_menor_que_un_minuto(
    inicio: datetime, fin: datetime
) -> None:
    with pytest.raises(ValueError, match="precisión de minutos"):
        FranjaHoraria(inicio, fin)


def test_detecta_traslape_pero_no_en_limites_que_se_tocan() -> None:
    franja = FranjaHoraria(
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 10, 0, tzinfo=UTC),
    )
    traslapada = FranjaHoraria(
        datetime(2026, 11, 16, 9, 59, tzinfo=UTC),
        datetime(2026, 11, 16, 11, 0, tzinfo=UTC),
    )
    contigua = FranjaHoraria(
        datetime(2026, 11, 16, 10, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 11, 0, tzinfo=UTC),
    )

    assert franja.traslapa_con(traslapada)
    assert traslapada.traslapa_con(franja)
    assert not franja.traslapa_con(contigua)
    assert not contigua.traslapa_con(franja)


def test_contiene_franja_completa_incluyendo_igualdad_de_limites() -> None:
    externa = FranjaHoraria(
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 12, 0, tzinfo=UTC),
    )
    interna = FranjaHoraria(
        datetime(2026, 11, 16, 9, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 10, 0, tzinfo=UTC),
    )

    assert externa.contiene(interna)
    assert externa.contiene(externa)
    assert not interna.contiene(externa)


def test_divide_franja_que_cruza_dos_semanas_sin_perder_minutos() -> None:
    inicio = datetime(2026, 11, 22, 23, 0, tzinfo=UTC)  # Domingo.
    fin = datetime(2026, 11, 23, 1, 0, tzinfo=UTC)  # Lunes.
    franja = FranjaHoraria(inicio, fin)

    fragmentos = franja.dividir_por_semana()

    assert [semana.fecha_inicio for semana, _ in fragmentos] == [
        datetime(2026, 11, 16).date(),
        datetime(2026, 11, 23).date(),
    ]
    assert [fragmento.duracion_minutos for _, fragmento in fragmentos] == [60, 60]
    assert sum(
        fragmento.duracion_minutos for _, fragmento in fragmentos
    ) == franja.duracion_minutos
    assert fragmentos[0][1].fin == fragmentos[1][1].inicio


def test_division_en_limite_exacto_no_crea_fragmento_vacio() -> None:
    franja = FranjaHoraria(
        datetime(2026, 11, 22, 23, 0, tzinfo=UTC),
        datetime(2026, 11, 23, 0, 0, tzinfo=UTC),
    )

    fragmentos = franja.dividir_por_semana()

    assert len(fragmentos) == 1
    assert fragmentos[0][0] == Semana.desde_fecha(datetime(2026, 11, 22).date())
    assert fragmentos[0][1].duracion_minutos == 60


def test_division_en_varias_semanas_conserva_continuidad() -> None:
    franja = FranjaHoraria(
        datetime(2026, 11, 20, 10, 0, tzinfo=UTC),
        datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    )

    fragmentos = franja.dividir_por_semana()

    assert len(fragmentos) == 3
    assert all(
        fragmentos[indice][1].fin == fragmentos[indice + 1][1].inicio
        for indice in range(len(fragmentos) - 1)
    )
    assert sum(
        fragmento.duracion_minutos for _, fragmento in fragmentos
    ) == franja.duracion_minutos


def test_franja_horaria_es_inmutable() -> None:
    franja = FranjaHoraria(
        datetime(2026, 11, 16, 8, 0, tzinfo=UTC),
        datetime(2026, 11, 16, 9, 0, tzinfo=UTC),
    )

    with pytest.raises(FrozenInstanceError):
        franja.fin = franja.fin + timedelta(hours=1)
