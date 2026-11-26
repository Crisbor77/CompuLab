from datetime import date, datetime, timezone

import pytest

from domain.entidades.turno import Turno
from domain.objetos_de_valor import FranjaHoraria, Semana
from tests.domain.fabricas import cr, franja, turno


def test_construye_turno_valido() -> None:
    t = turno("T-1", franja(16, 8, 10))

    assert (t.id, t.laboratorio_id, t.asistente_id) == ("T-1", "LAB-1", "A-1")
    assert t.duracion_minutos == 120
    assert t.es_responsable("A-1") and not t.es_responsable("A-2")


def test_atributos_privados_y_de_solo_lectura() -> None:
    t = turno("T-1", franja(16, 8, 10))

    assert all(nombre.startswith("_") for nombre in Turno.__slots__)
    with pytest.raises(AttributeError):
        t.asistente_id = "A-2"  # type: ignore[misc]


@pytest.mark.parametrize("asistente_id", ["", "  ", None, ("A-1", "A-2")])
def test_exige_exactamente_un_asistente_responsable(asistente_id: object) -> None:
    with pytest.raises(ValueError, match="asistente responsable"):
        Turno("T-1", "LAB-1", asistente_id, franja(16, 8, 10))  # type: ignore[arg-type]


def test_exige_laboratorio() -> None:
    with pytest.raises(ValueError, match="laboratorio"):
        Turno("T-1", "", "A-1", franja(16, 8, 10))


def test_inicio_anterior_al_fin_lo_garantiza_la_franja() -> None:
    with pytest.raises(ValueError, match="posterior"):
        Turno("T-1", "LAB-1", "A-1", FranjaHoraria(cr(2026, 11, 16, 10), cr(2026, 11, 16, 8)))


def test_rechaza_franja_fuera_de_la_zona_horaria_del_sistema() -> None:
    en_utc = FranjaHoraria(
        datetime(2026, 11, 16, 14, 0, tzinfo=timezone.utc),
        datetime(2026, 11, 16, 16, 0, tzinfo=timezone.utc),
    )

    with pytest.raises(ValueError, match="America/Costa_Rica"):
        Turno("T-1", "LAB-1", "A-1", en_utc)


def test_traslape_con_turno_de_otro_laboratorio() -> None:
    lab_1 = turno("T-1", franja(16, 8, 10), laboratorio_id="LAB-1")
    lab_3 = turno("T-2", franja(16, 9, 11), laboratorio_id="LAB-3")
    contiguo = turno("T-3", franja(16, 10, 12), laboratorio_id="LAB-3")

    assert lab_1.traslapa_con(lab_3)
    assert not lab_1.traslapa_con(contiguo)


def test_turno_nocturno_se_divide_por_dia() -> None:
    nocturno = turno("T-1", FranjaHoraria(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2)))

    assert [dia for dia, _ in nocturno.tramos_por_dia()] == [date(2026, 11, 16), date(2026, 11, 17)]


def test_turno_que_cruza_de_semana_reparte_minutos_por_semana() -> None:
    domingo_a_lunes = turno("T-1", FranjaHoraria(cr(2026, 11, 22, 22), cr(2026, 11, 23, 3)))

    assert domingo_a_lunes.minutos_por_semana() == {
        Semana(date(2026, 11, 16)): 120,
        Semana(date(2026, 11, 23)): 180,
    }


def test_registra_si_se_acepto_fuera_de_disponibilidad() -> None:
    assert turno("T-1", franja(16, 8, 10)).aceptado_fuera_de_disponibilidad is False
    aceptado = Turno("T-1", "LAB-1", "A-1", franja(16, 8, 10), aceptado_fuera_de_disponibilidad=True)
    assert aceptado.aceptado_fuera_de_disponibilidad is True
    with pytest.raises(ValueError, match="booleana"):
        Turno("T-1", "LAB-1", "A-1", franja(16, 8, 10), aceptado_fuera_de_disponibilidad="sí")  # type: ignore[arg-type]


def test_identidad_por_identificador() -> None:
    assert turno("T-1", franja(16, 8, 10)) == turno("T-1", franja(17, 8, 10))
    assert turno("T-1", franja(16, 8, 10)) != turno("T-2", franja(16, 8, 10))
