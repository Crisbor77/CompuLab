from datetime import datetime, timedelta, timezone

import pytest

from domain.entidades.reserva import EstadoReserva, Reserva
from domain.excepciones import DuracionMaximaExcedida, FranjaEnElPasado, PresentacionFueraDeTiempo
from domain.objetos_de_valor import FranjaHoraria
from tests.domain.fabricas import cr

INICIO = cr(2026, 11, 18, 10, 0)


def reserva(fin=None, inicio=INICIO, estado=EstadoReserva.ACTIVA, presentada_en=None) -> Reserva:
    return Reserva(
        "R-1", "E-1", "PC-01", "LAB-1",
        FranjaHoraria(inicio, fin or inicio + timedelta(hours=2)),
        estado, presentada_en,
    )


# -- Invariantes ---------------------------------------------------------------


def test_construye_reserva_activa_con_atributos_privados() -> None:
    r = reserva()

    assert r.estado is EstadoReserva.ACTIVA and r.presentada_en is None
    assert all(nombre.startswith("_") for nombre in Reserva.__slots__)
    with pytest.raises(AttributeError):
        r.estado = EstadoReserva.CANCELADA  # type: ignore[misc]


def test_permite_exactamente_dos_horas_y_rechaza_mas() -> None:
    reserva(fin=INICIO + timedelta(hours=2))

    with pytest.raises(DuracionMaximaExcedida) as error:
        reserva(fin=INICIO + timedelta(hours=2, minutes=1))

    assert (error.value.minutos, error.value.maximo) == (121, 120)


@pytest.mark.parametrize("campo", ["id", "estudiante", "maquina", "laboratorio"])
def test_exige_identificadores(campo: str) -> None:
    datos = {"id": "R-1", "estudiante": "E-1", "maquina": "PC-01", "laboratorio": "LAB-1"}
    datos[campo] = " "

    with pytest.raises(ValueError):
        Reserva(datos["id"], datos["estudiante"], datos["maquina"], datos["laboratorio"],
                FranjaHoraria(INICIO, INICIO + timedelta(hours=1)))


def test_exige_la_zona_horaria_del_sistema() -> None:
    utc = FranjaHoraria(datetime(2026, 11, 18, 16, tzinfo=timezone.utc),
                        datetime(2026, 11, 18, 17, tzinfo=timezone.utc))

    with pytest.raises(ValueError, match="America/Costa_Rica"):
        Reserva("R-1", "E-1", "PC-01", "LAB-1", utc)


def test_una_reserva_vencida_no_puede_tener_presentacion() -> None:
    with pytest.raises(ValueError, match="vencida"):
        reserva(estado=EstadoReserva.VENCIDA, presentada_en=INICIO + timedelta(minutes=5))


def test_franja_que_ya_empezo_no_se_puede_reservar() -> None:
    franja = FranjaHoraria(INICIO, INICIO + timedelta(hours=1))

    Reserva.verificar_que_no_empezo(franja, INICIO - timedelta(minutes=1))
    with pytest.raises(FranjaEnElPasado):
        Reserva.verificar_que_no_empezo(franja, INICIO)


# -- Vencimiento por inasistencia (instantes 14, 15 y 16 minutos) ------------------


@pytest.mark.parametrize(
    ("minutos", "vigente", "vencida"),
    [(14, True, False), (15, False, True), (16, False, True)],
)
def test_vence_al_cumplirse_exactamente_los_15_minutos_sin_presentarse(
    minutos: int, vigente: bool, vencida: bool
) -> None:
    r = reserva()
    instante = INICIO + timedelta(minutes=minutos)

    assert r.esta_vigente_en(instante) is vigente
    assert r.vencio_por_inasistencia_en(instante) is vencida
    assert r.vencer_si_corresponde(instante) is vencida
    assert r.estado is (EstadoReserva.VENCIDA if vencida else EstadoReserva.ACTIVA)


def test_limite_de_presentacion_es_el_inicio_mas_quince_minutos() -> None:
    assert reserva().limite_presentacion == INICIO + timedelta(minutes=15)


@pytest.mark.parametrize("minutos", [0, 14])
def test_presentarse_dentro_de_la_tolerancia_mantiene_la_reserva(minutos: int) -> None:
    r = reserva()

    r.registrar_presentacion(INICIO + timedelta(minutes=minutos))

    assert r.esta_vigente_en(INICIO + timedelta(minutes=90))
    assert not r.vencer_si_corresponde(INICIO + timedelta(minutes=30))


@pytest.mark.parametrize("minutos", [-1, 15])
def test_presentarse_fuera_de_la_tolerancia_se_rechaza(minutos: int) -> None:
    with pytest.raises(PresentacionFueraDeTiempo):
        reserva().registrar_presentacion(INICIO + timedelta(minutes=minutos))


def test_no_se_presenta_dos_veces() -> None:
    r = reserva()
    r.registrar_presentacion(INICIO)

    with pytest.raises(PresentacionFueraDeTiempo):
        r.registrar_presentacion(INICIO + timedelta(minutes=1))


def test_deja_de_estar_vigente_al_terminar_la_franja() -> None:
    r = reserva(presentada_en=INICIO)

    assert r.esta_vigente_en(INICIO + timedelta(minutes=119))
    assert not r.esta_vigente_en(INICIO + timedelta(hours=2))


# -- Horas semanales y cancelación ---------------------------------------------


def test_reservas_vencidas_o_canceladas_no_cuentan_para_las_horas() -> None:
    usada = reserva(presentada_en=INICIO + timedelta(minutes=3))
    sin_presentarse = reserva()
    cancelada = reserva()
    cancelada.cancelar()
    despues = INICIO + timedelta(hours=3)

    assert usada.cuenta_para_horas_semanales_en(despues)
    assert not sin_presentarse.cuenta_para_horas_semanales_en(despues)
    assert not cancelada.cuenta_para_horas_semanales_en(despues)
    assert reserva().cuenta_para_horas_semanales_en(INICIO - timedelta(hours=1))


def test_solo_se_cancela_una_reserva_activa() -> None:
    r = reserva()
    r.cancelar()

    assert r.estado is EstadoReserva.CANCELADA
    with pytest.raises(ValueError, match="activa"):
        r.cancelar()
