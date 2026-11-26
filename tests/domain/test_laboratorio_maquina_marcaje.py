import pytest

from domain.entidades.laboratorio import Laboratorio
from domain.entidades.maquina import EstadoMaquina, Maquina
from domain.entidades.marcaje import Marcaje
from domain.excepciones import MaquinaFueraDeServicio, MarcajeIncompleto
from domain.objetos_de_valor import FranjaHoraria
from tests.domain.fabricas import cr, franja, turno

LAB = Laboratorio("LAB-1", "Laboratorio 1", "Cartago")


# -- Laboratorio ---------------------------------------------------------------


@pytest.mark.parametrize(("id", "nombre", "campus"), [("", "L", "C"), ("L", "", "C"), ("L", "N", " ")])
def test_laboratorio_rechaza_datos_vacios(id: str, nombre: str, campus: str) -> None:
    with pytest.raises(ValueError):
        Laboratorio(id, nombre, campus)


def test_laboratorio_abierto_si_un_turno_cubre_la_franja() -> None:
    turnos = [turno("T-1", franja(16, 8, 12))]

    assert LAB.esta_abierto_en(franja(16, 9, 11), turnos)
    assert LAB.esta_abierto_en(franja(16, 8, 12), turnos)


def test_laboratorio_cerrado_si_la_franja_sale_del_turno() -> None:
    turnos = [turno("T-1", franja(16, 8, 12))]

    assert not LAB.esta_abierto_en(franja(16, 11, 13), turnos)
    assert not LAB.esta_abierto_en(franja(16, 13, 14), turnos)
    assert not LAB.esta_abierto_en(franja(16, 9, 10), [])


def test_turnos_contiguos_mantienen_el_laboratorio_abierto() -> None:
    turnos = [turno("T-2", franja(16, 10, 12), "A-2"), turno("T-1", franja(16, 8, 10))]

    assert LAB.esta_abierto_en(franja(16, 9, 11), turnos)


def test_un_hueco_entre_turnos_cierra_el_laboratorio() -> None:
    turnos = [turno("T-1", franja(16, 8, 10)), turno("T-2", franja(16, 11, 12), "A-2")]

    assert not LAB.esta_abierto_en(franja(16, 9, 12), turnos)


def test_turnos_de_otro_laboratorio_no_abren_este() -> None:
    turnos = [turno("T-1", franja(16, 8, 12), laboratorio_id="LAB-2")]

    assert not LAB.esta_abierto_en(franja(16, 9, 10), turnos)


def test_apertura_a_traves_de_la_medianoche() -> None:
    turnos = [turno("T-1", FranjaHoraria(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2)))]

    assert LAB.esta_abierto_en(FranjaHoraria(cr(2026, 11, 16, 23), cr(2026, 11, 17, 1)), turnos)


# -- Máquina -------------------------------------------------------------------


def test_maquina_en_servicio_es_reservable_y_pertenece_a_su_laboratorio() -> None:
    maquina = Maquina("PC-01", "LAB-1")

    maquina.verificar_reservable()
    assert maquina.pertenece_a("LAB-1") and not maquina.pertenece_a("LAB-2")


def test_maquina_fuera_de_servicio_no_es_reservable_hasta_repararse() -> None:
    maquina = Maquina("PC-01", "LAB-1")

    maquina.marcar_fuera_de_servicio()
    with pytest.raises(MaquinaFueraDeServicio):
        maquina.verificar_reservable()

    maquina.marcar_reparada()
    assert maquina.estado is EstadoMaquina.EN_SERVICIO


def test_maquina_rechaza_estado_invalido() -> None:
    with pytest.raises(ValueError, match="estado"):
        Maquina("PC-01", "LAB-1", "rota")  # type: ignore[arg-type]


# -- Marcaje -------------------------------------------------------------------


def test_marcaje_completo_calcula_minutos_reales() -> None:
    marcaje = Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 16, 8, 5), cr(2026, 11, 16, 9, 50))

    assert marcaje.esta_completo()
    assert marcaje.minutos_trabajados() == 105


def test_entrada_sin_salida_es_incompleta() -> None:
    marcaje = Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 16, 8, 0))

    assert not marcaje.esta_completo()
    with pytest.raises(MarcajeIncompleto):
        marcaje.minutos_trabajados()


def test_registrar_salida_completa_el_marcaje_una_sola_vez() -> None:
    marcaje = Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 16, 8, 0))

    marcaje.registrar_salida(cr(2026, 11, 16, 10, 0))
    assert marcaje.minutos_trabajados() == 120
    with pytest.raises(ValueError, match="ya tiene salida"):
        marcaje.registrar_salida(cr(2026, 11, 16, 11, 0))


def test_marcaje_rechaza_salida_no_posterior_a_la_entrada() -> None:
    with pytest.raises(ValueError, match="posterior"):
        Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 16, 8, 0), cr(2026, 11, 16, 8, 0))


def test_marcaje_rechaza_segundos_y_otra_zona_horaria() -> None:
    from datetime import datetime, timezone

    with pytest.raises(ValueError, match="precisión de minutos"):
        Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 16, 8, 0).replace(second=30))
    with pytest.raises(ValueError, match="America/Costa_Rica"):
        Marcaje("M-1", "A-1", "T-1", datetime(2026, 11, 16, 14, 0, tzinfo=timezone.utc))
