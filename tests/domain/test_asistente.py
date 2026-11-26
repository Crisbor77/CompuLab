from datetime import date, time

import pytest

from domain.entidades.asistente import Asistente, Categoria, EstadoAsistente
from domain.excepciones import AsistenteInactivo, BloqueNoDeclarado, SinTopeVigente
from domain.objetos_de_valor import BloqueDisponibilidad, FranjaHoraria, Semana
from tests.domain.fabricas import SEMESTRE, asistente, cr, franja, tope

LUNES_MANANA = BloqueDisponibilidad(0, time(8, 0), time(12, 0))


# -- Constructor e invariantes -------------------------------------------------


def test_construye_asistente_valido_con_atributos_de_solo_lectura() -> None:
    a = asistente()

    assert a.id == "A-1"
    assert a.categoria is Categoria.A
    assert a.esta_activo()
    with pytest.raises(AttributeError):
        a.categoria = Categoria.B  # type: ignore[misc]


def test_atributos_son_privados() -> None:
    a = asistente()

    assert not hasattr(a, "__dict__")
    assert all(nombre.startswith("_") for nombre in Asistente.__slots__)


@pytest.mark.parametrize("id_invalido", ["", "   ", None, 7])
def test_rechaza_identificador_invalido(id_invalido: object) -> None:
    with pytest.raises(ValueError, match="identificador"):
        Asistente(id_invalido, "Ana", Categoria.A, SEMESTRE, (), (tope(600),))  # type: ignore[arg-type]


def test_rechaza_categoria_que_no_es_categoria() -> None:
    with pytest.raises(ValueError, match="categoría"):
        Asistente("A-1", "Ana", "A", SEMESTRE, (), (tope(600),))  # type: ignore[arg-type]


def test_exige_al_menos_un_tope_registrado() -> None:
    with pytest.raises(ValueError, match="tope"):
        Asistente("A-1", "Ana", Categoria.A, SEMESTRE, (), ())


def test_rechaza_disponibilidad_con_elementos_invalidos() -> None:
    with pytest.raises(ValueError, match="BloqueDisponibilidad"):
        Asistente("A-1", "Ana", Categoria.A, SEMESTRE, ("lunes",), (tope(600),))  # type: ignore[arg-type]


# -- Estado --------------------------------------------------------------------


@pytest.mark.parametrize("estado", [EstadoAsistente.RENUNCIO, EstadoAsistente.DADO_DE_BAJA])
def test_asistente_que_no_esta_activo_no_puede_recibir_turnos(estado: EstadoAsistente) -> None:
    a = asistente(estado=estado)

    with pytest.raises(AsistenteInactivo, match=estado.value):
        a.verificar_puede_recibir(franja(16, 8, 10))


def test_no_puede_recibir_turnos_fuera_de_su_semestre() -> None:
    a = asistente()

    with pytest.raises(AsistenteInactivo, match="semestre"):
        a.verificar_puede_recibir(franja(1, 8, 10, mes=12))


def test_turno_que_termina_a_medianoche_del_ultimo_dia_sigue_en_el_semestre() -> None:
    a = asistente()

    assert a.esta_activo_durante(FranjaHoraria(cr(2026, 11, 30, 22), cr(2026, 12, 1, 0)))


# -- Disponibilidad ------------------------------------------------------------


def test_franja_dentro_de_la_disponibilidad_declarada() -> None:
    a = asistente(disponibilidad=(LUNES_MANANA,))

    assert a.tiene_disponible(franja(16, 9, 11))
    a.verificar_puede_recibir(franja(16, 9, 11))


def test_franja_fuera_de_la_disponibilidad_requiere_aceptacion_expresa() -> None:
    a = asistente(disponibilidad=(LUNES_MANANA,))

    with pytest.raises(BloqueNoDeclarado):
        a.verificar_puede_recibir(franja(16, 13, 15))
    a.verificar_puede_recibir(franja(16, 13, 15), aceptacion_expresa=True)


def test_franja_que_cruza_medianoche_se_valida_por_tramos() -> None:
    nocturna = FranjaHoraria(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2))
    lunes_noche = BloqueDisponibilidad(0, time(18, 0), time(23, 59))
    martes_madrugada = BloqueDisponibilidad(1, time(0, 0), time(3, 0))

    assert asistente(disponibilidad=(lunes_noche, martes_madrugada)).tiene_disponible(nocturna)
    assert not asistente(disponibilidad=(lunes_noche,)).tiene_disponible(nocturna)
    assert not asistente(disponibilidad=(martes_madrugada,)).tiene_disponible(nocturna)


def test_bloque_hasta_las_23_59_cubre_tramo_que_termina_a_medianoche() -> None:
    hasta_medianoche = FranjaHoraria(cr(2026, 11, 16, 22), cr(2026, 11, 17, 0))

    assert asistente(
        disponibilidad=(BloqueDisponibilidad(0, time(20, 0), time(23, 59)),)
    ).tiene_disponible(hasta_medianoche)
    assert not asistente(
        disponibilidad=(BloqueDisponibilidad(0, time(20, 0), time(23, 30)),)
    ).tiene_disponible(hasta_medianoche)
    assert not asistente(
        disponibilidad=(BloqueDisponibilidad(0, time(22, 30), time(23, 59)),)
    ).tiene_disponible(hasta_medianoche)


def test_sin_disponibilidad_declarada_todo_requiere_aceptacion() -> None:
    a = asistente(disponibilidad=())

    assert not a.tiene_disponible(franja(16, 8, 10))


# -- Tope semanal --------------------------------------------------------------


def test_tope_para_elige_la_version_vigente_mas_reciente_por_semana() -> None:
    inicial = tope(600, desde=date(2026, 7, 6))
    aumento = tope(900, desde=date(2026, 11, 16), registrado=cr(2026, 11, 10, 9))
    a = asistente(topes=(inicial, aumento))

    assert a.tope_para(Semana(date(2026, 11, 9))) == inicial
    assert a.tope_para(Semana(date(2026, 11, 16))) == aumento
    assert a.tope_para(Semana(date(2026, 11, 23))) == aumento


def test_correccion_de_tope_en_la_misma_semana_gana_por_registro_mas_reciente() -> None:
    original = tope(900, desde=date(2026, 11, 16), registrado=cr(2026, 11, 10, 9))
    a = asistente(topes=(tope(600), original))

    correccion = tope(720, desde=date(2026, 11, 16), registrado=cr(2026, 11, 12, 15))
    a.corregir_tope(correccion)

    assert a.tope_para(Semana(date(2026, 11, 16))) == correccion
    assert original in a.topes  # La versión anterior se conserva.


def test_tope_para_semana_anterior_a_toda_version_lanza_sin_tope_vigente() -> None:
    a = asistente(topes=(tope(600, desde=date(2026, 11, 16)),))

    with pytest.raises(SinTopeVigente):
        a.tope_para(Semana(date(2026, 11, 9)))


def test_identidad_por_identificador() -> None:
    assert asistente("A-1") == asistente("A-1")
    assert asistente("A-1") != asistente("A-2")
    assert len({asistente("A-1"), asistente("A-1")}) == 1
