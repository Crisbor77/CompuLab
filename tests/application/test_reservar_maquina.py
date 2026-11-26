"""Pruebas del contrato 2 «Reservar máquina» (docs/contratos.md): una por PC y por E.

Escenario: miércoles 18 de noviembre de 2026, reloj falso a las 07:00. El LAB-1
tiene turnos contiguos de 08:00 a 12:00 y de 12:00 a 16:00; el LAB-2 no tiene
turnos ese día. La PC-03 está fuera de servicio.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import pytest

from application.casos_de_uso.reservar_maquina import (
    ReservaRegistrada,
    ReservarMaquina,
    SolicitudReservarMaquina,
)
from application.errores import FranjaInvalida, MaquinaNoEncontrada
from domain.entidades.laboratorio import Laboratorio
from domain.entidades.maquina import EstadoMaquina, Maquina
from domain.entidades.reserva import EstadoReserva, Reserva
from domain.excepciones import (
    DuracionMaximaExcedida,
    FranjaEnElPasado,
    HorasSemanalesExcedidas,
    LaboratorioCerrado,
    MaquinaFueraDeServicio,
    MaquinaOcupada,
    ReservaActivaExistente,
)
from domain.objetos_de_valor import FranjaHoraria
from infrastructure.adaptadores.en_memoria.apertura import ConsultaAperturaEnMemoria
from infrastructure.adaptadores.en_memoria.laboratorios import RepositorioLaboratoriosEnMemoria
from infrastructure.adaptadores.en_memoria.maquinas import RepositorioMaquinasEnMemoria
from infrastructure.adaptadores.en_memoria.reloj import RelojFalso
from infrastructure.adaptadores.en_memoria.reservas import RepositorioReservasEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria
from tests.domain.fabricas import cr, turno


class RepositorioReservasEspia(RepositorioReservasEnMemoria):
    def __init__(self, reservas=()) -> None:
        super().__init__(reservas)
        self.guardadas: list[Reserva] = []

    def guardar(self, reserva: Reserva) -> None:
        self.guardadas.append(reserva)
        super().guardar(reserva)


@dataclass
class Escenario:
    caso: ReservarMaquina
    reservas: RepositorioReservasEspia
    reloj: RelojFalso

    def reservar(self, inicio, fin, maquina="PC-01", estudiante="E-1") -> ReservaRegistrada:
        return self.caso.ejecutar(SolicitudReservarMaquina(estudiante, maquina, inicio, fin))


def escenario(reservas=()) -> Escenario:
    laboratorios = RepositorioLaboratoriosEnMemoria(
        [Laboratorio("LAB-1", "Laboratorio 1", "Cartago"), Laboratorio("LAB-2", "Laboratorio 2", "Cartago")]
    )
    turnos = RepositorioTurnosEnMemoria(
        [
            turno("T-1", FranjaHoraria(cr(2026, 11, 18, 8), cr(2026, 11, 18, 12)), "A-1"),
            turno("T-2", FranjaHoraria(cr(2026, 11, 18, 12), cr(2026, 11, 18, 16)), "A-2"),
            turno("T-3", FranjaHoraria(cr(2026, 11, 19, 8), cr(2026, 11, 19, 12)), "A-1"),
        ]
    )
    maquinas = RepositorioMaquinasEnMemoria(
        [
            Maquina("PC-01", "LAB-1"),
            Maquina("PC-02", "LAB-1"),
            Maquina("PC-03", "LAB-1", EstadoMaquina.FUERA_DE_SERVICIO),
            Maquina("PC-20", "LAB-2"),
        ]
    )
    repo_reservas = RepositorioReservasEspia(reservas)
    reloj = RelojFalso(cr(2026, 11, 18, 7, 0))
    caso = ReservarMaquina(maquinas, repo_reservas, ConsultaAperturaEnMemoria(laboratorios, turnos), reloj)
    return Escenario(caso, repo_reservas, reloj)


def usada(id: str, dia: int, hora: int, horas: int, estudiante: str = "E-1") -> Reserva:
    """Reserva pasada en la que el estudiante sí se presentó (cuenta horas)."""
    inicio = cr(2026, 11, dia, hora)
    return Reserva(id, estudiante, "PC-02", "LAB-1",
                   FranjaHoraria(inicio, inicio + timedelta(hours=horas)), presentada_en=inicio)


# -- Poscondiciones ------------------------------------------------------------


def test_reservar_maquina_pc1_crea_reserva_activa_para_lo_solicitado() -> None:
    esc = escenario()

    resultado = esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    creada = esc.reservas.obtener(resultado.reserva_id)
    assert creada.estado is EstadoReserva.ACTIVA
    assert (creada.estudiante_id, creada.maquina_id, creada.laboratorio_id) == ("E-1", "PC-01", "LAB-1")
    assert creada.franja == FranjaHoraria(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))


def test_reservar_maquina_pc2_guarda_la_reserva_una_vez() -> None:
    esc = escenario()

    resultado = esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    assert [r.id for r in esc.reservas.guardadas] == [resultado.reserva_id]


def test_reservar_maquina_pc3_la_maquina_queda_ocupada_en_la_franja() -> None:
    esc = escenario()
    esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    with pytest.raises(MaquinaOcupada):
        esc.reservar(cr(2026, 11, 18, 10), cr(2026, 11, 18, 12), estudiante="E-2")
    otra_maquina = esc.reservar(cr(2026, 11, 18, 10), cr(2026, 11, 18, 12), maquina="PC-02", estudiante="E-2")
    assert otra_maquina.maquina_id == "PC-02"


def test_reservar_maquina_pc4_el_estudiante_queda_con_una_sola_reserva_vigente() -> None:
    esc = escenario()

    esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    ahora = esc.reloj.ahora()
    vigentes = [r for r in esc.reservas.reservas_activas_de_estudiante("E-1") if r.esta_vigente_en(ahora)]
    assert len(vigentes) == 1


def test_reservar_maquina_pc5_puede_llegar_exactamente_a_seis_horas_semanales() -> None:
    previas = [usada("R-0101", 16, 8, 2), usada("R-0102", 17, 8, 2)]  # 4 h ya usadas.
    esc = escenario(previas)

    esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))  # +2 h = 6 h.

    total = sum(r.franja.duracion_minutos for r in esc.reservas.reservas_de_estudiante_en(
        "E-1", FranjaHoraria(cr(2026, 11, 16), cr(2026, 11, 23))))
    assert total == 360


def test_reservar_maquina_pc6_sin_presentarse_a_los_15_minutos_la_maquina_se_libera() -> None:
    esc = escenario()
    resultado = esc.reservar(cr(2026, 11, 18, 8), cr(2026, 11, 18, 10))
    assert resultado.presentarse_antes_de == cr(2026, 11, 18, 8, 15)

    esc.reloj.fijar(cr(2026, 11, 18, 8, 14))
    with pytest.raises(MaquinaOcupada):
        esc.reservar(cr(2026, 11, 18, 8, 30), cr(2026, 11, 18, 10), estudiante="E-2")

    esc.reloj.fijar(cr(2026, 11, 18, 8, 15))
    liberada = esc.reservar(cr(2026, 11, 18, 8, 30), cr(2026, 11, 18, 10), estudiante="E-2")
    assert liberada.maquina_id == "PC-01"
    # La reserva vencida tampoco cuenta ya como «reserva activa» de su estudiante.
    esc.reservar(cr(2026, 11, 18, 10), cr(2026, 11, 18, 11), estudiante="E-1")


# -- Extensiones ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [
        (cr(2026, 11, 18, 11), cr(2026, 11, 18, 9)),
        (datetime(2026, 11, 18, 9), datetime(2026, 11, 18, 10)),
        (datetime(2026, 11, 18, 15, tzinfo=timezone.utc), datetime(2026, 11, 18, 16, tzinfo=timezone.utc)),
        (None, None),
    ],
)
def test_reservar_maquina_e1_franja_invalida(inicio, fin) -> None:
    esc = escenario()

    with pytest.raises(FranjaInvalida):
        esc.reservar(inicio, fin)

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e2_franja_que_ya_empezo() -> None:
    esc = escenario()
    esc.reloj.fijar(cr(2026, 11, 18, 9, 0))

    with pytest.raises(FranjaEnElPasado):
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 10))

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e3_mas_de_dos_horas() -> None:
    esc = escenario()

    with pytest.raises(DuracionMaximaExcedida):
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11, 1))

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e4_maquina_inexistente() -> None:
    esc = escenario()

    with pytest.raises(MaquinaNoEncontrada):
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 10), maquina="PC-99")

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e5_maquina_fuera_de_servicio() -> None:
    esc = escenario()

    with pytest.raises(MaquinaFueraDeServicio):
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 10), maquina="PC-03")

    assert esc.reservas.guardadas == []


@pytest.mark.parametrize(
    ("maquina", "inicio", "fin"),
    [
        ("PC-20", cr(2026, 11, 18, 9), cr(2026, 11, 18, 10)),  # LAB-2 sin turnos.
        ("PC-01", cr(2026, 11, 18, 15), cr(2026, 11, 18, 17)),  # Sale del último turno.
        ("PC-01", cr(2026, 11, 18, 7, 30), cr(2026, 11, 18, 8, 30)),  # Antes de abrir.
    ],
)
def test_reservar_maquina_e6_laboratorio_cerrado_en_la_franja(maquina, inicio, fin) -> None:
    esc = escenario()

    with pytest.raises(LaboratorioCerrado):
        esc.reservar(inicio, fin, maquina=maquina)

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e7_estudiante_con_otra_reserva_vigente_en_otra_franja() -> None:
    esc = escenario()
    esc.reservar(cr(2026, 11, 19, 9), cr(2026, 11, 19, 10))  # Jueves.
    esc.reservas.guardadas.clear()

    with pytest.raises(ReservaActivaExistente):
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 10), maquina="PC-02")

    assert esc.reservas.guardadas == []


def test_reservar_maquina_e8_superaria_seis_horas_semanales() -> None:
    previas = [usada("R-0101", 16, 8, 2), usada("R-0102", 17, 8, 2), usada("R-0103", 17, 13, 1)]
    esc = escenario(previas)

    with pytest.raises(HorasSemanalesExcedidas) as error:
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    assert (error.value.minutos_totales, error.value.maximo) == (420, 360)
    assert esc.reservas.guardadas == []


def test_reservar_maquina_e8_las_reservas_vencidas_no_suman_horas() -> None:
    inicio = cr(2026, 11, 17, 13)
    vencida = Reserva("R-0103", "E-1", "PC-02", "LAB-1", FranjaHoraria(inicio, inicio + timedelta(hours=2)))
    esc = escenario([usada("R-0101", 16, 8, 2), usada("R-0102", 17, 8, 2), vencida])

    esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))  # 4 h + 2 h; la vencida no cuenta.

    assert len(esc.reservas.guardadas) == 1


def test_reservar_maquina_e9_maquina_con_otra_reserva_vigente_traslapada() -> None:
    inicio = cr(2026, 11, 18, 10)
    de_otro = Reserva("R-0100", "E-2", "PC-01", "LAB-1", FranjaHoraria(inicio, inicio + timedelta(hours=2)))
    esc = escenario([de_otro])

    with pytest.raises(MaquinaOcupada) as error:
        esc.reservar(cr(2026, 11, 18, 9), cr(2026, 11, 18, 11))

    assert error.value.reservas_en_conflicto == ("R-0100",)
    assert esc.reservas.guardadas == []
