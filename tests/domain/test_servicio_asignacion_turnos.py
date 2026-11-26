from datetime import date

import pytest

from domain.excepciones import SinTopeVigente, TopeSemanalExcedido, TraslapeDeTurnos
from domain.objetos_de_valor import FranjaHoraria, Semana
from domain.servicios.asignacion_turnos import ServicioAsignacionTurnos
from tests.domain.fabricas import asistente, cr, franja, tope, turno

SERVICIO = ServicioAsignacionTurnos()


def test_asignacion_valida_no_lanza() -> None:
    a = asistente()
    existentes = [turno("T-1", franja(16, 8, 10))]

    SERVICIO.validar(a, turno("T-2", franja(16, 10, 12)), existentes)


def test_detecta_traslape_en_el_mismo_laboratorio() -> None:
    with pytest.raises(TraslapeDeTurnos) as error:
        SERVICIO.validar(
            asistente(), turno("T-2", franja(16, 9, 11)), [turno("T-1", franja(16, 8, 10))]
        )

    assert error.value.turnos_en_conflicto == ("T-1",)


def test_detecta_traslape_con_turno_de_otro_laboratorio_y_campus() -> None:
    otro_campus = turno("T-1", franja(16, 8, 10), laboratorio_id="LAB-SJ")

    with pytest.raises(TraslapeDeTurnos):
        SERVICIO.validar(asistente(), turno("T-2", franja(16, 9, 11), laboratorio_id="LAB-1"), [otro_campus])


def test_ignora_turnos_de_otros_asistentes() -> None:
    de_otro = turno("T-1", franja(16, 8, 10), asistente_id="A-2")

    SERVICIO.validar(asistente(), turno("T-2", franja(16, 8, 10)), [de_otro])


def test_el_mismo_turno_no_se_cuenta_dos_veces_al_revalidar() -> None:
    t = turno("T-1", franja(16, 8, 10))

    SERVICIO.validar(asistente(topes=(tope(120),)), t, [t])


def test_permite_llegar_exactamente_al_tope() -> None:
    a = asistente(topes=(tope(240),))

    SERVICIO.validar(a, turno("T-2", franja(17, 8, 10)), [turno("T-1", franja(16, 8, 10))])


def test_rechaza_superar_el_tope_semanal() -> None:
    a = asistente(topes=(tope(240),))

    with pytest.raises(TopeSemanalExcedido) as error:
        SERVICIO.validar(a, turno("T-2", franja(17, 8, 11)), [turno("T-1", franja(16, 8, 10))])

    assert (error.value.minutos_totales, error.value.minutos_tope) == (300, 240)
    assert error.value.semana == Semana(date(2026, 11, 16))


def test_turnos_de_otras_semanas_no_cuentan_para_el_tope() -> None:
    a = asistente(topes=(tope(180),))
    semana_anterior = turno("T-1", franja(13, 8, 11))

    SERVICIO.validar(a, turno("T-2", franja(16, 8, 11)), [semana_anterior])


def test_turno_que_cruza_de_semana_se_reparte_entre_ambas_semanas() -> None:
    # Tope 3 h. La semana del 16 ya tiene 2 h; el turno nuevo aporta 1 h a esa
    # semana (domingo 23:00-24:00) y 2 h a la siguiente: ninguna semana pasa de 3 h.
    a = asistente(topes=(tope(180),))
    existentes = [turno("T-1", franja(20, 8, 10))]
    cruza = turno("T-2", FranjaHoraria(cr(2026, 11, 22, 23), cr(2026, 11, 23, 2)))

    SERVICIO.validar(a, cruza, existentes)


def test_turno_que_cruza_de_semana_falla_en_la_semana_que_excede() -> None:
    a = asistente(topes=(tope(180),))
    existentes = [turno("T-1", franja(24, 8, 10))]  # Semana del 23.
    cruza = turno("T-2", FranjaHoraria(cr(2026, 11, 22, 23), cr(2026, 11, 23, 2)))

    with pytest.raises(TopeSemanalExcedido) as error:
        SERVICIO.validar(a, cruza, existentes)

    assert error.value.semana == Semana(date(2026, 11, 23))
    assert error.value.minutos_totales == 240


def test_usa_el_tope_vigente_de_cada_semana() -> None:
    a = asistente(topes=(tope(600), tope(120, desde=date(2026, 11, 16), registrado=cr(2026, 11, 10))))

    with pytest.raises(TopeSemanalExcedido):
        SERVICIO.validar(a, turno("T-1", franja(16, 8, 11)), [])


def test_sin_tope_vigente_para_la_semana_lanza_error() -> None:
    a = asistente(topes=(tope(600, desde=date(2026, 11, 23)),))

    with pytest.raises(SinTopeVigente):
        SERVICIO.validar(a, turno("T-1", franja(16, 8, 10)), [])


def test_rechaza_turno_nuevo_de_otro_asistente() -> None:
    with pytest.raises(ValueError, match="no pertenece"):
        SERVICIO.validar(asistente("A-1"), turno("T-1", franja(16, 8, 10), asistente_id="A-2"), [])
