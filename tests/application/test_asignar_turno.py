"""Pruebas del contrato 1 «Asignar turno» (docs/contratos.md): una por PC y por E.

Usan los adaptadores en memoria como dobles y un espía sobre el repositorio de
turnos para comprobar que las extensiones no persisten nada.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone

import pytest

from application.casos_de_uso.asignar_turno import (
    AsignarTurno,
    SolicitudAsignarTurno,
    TurnoAsignado,
)
from application.errores import AsistenteNoEncontrado, FranjaInvalida, LaboratorioNoEncontrado
from domain.entidades.asistente import EstadoAsistente
from domain.entidades.laboratorio import Laboratorio
from domain.entidades.turno import Turno
from domain.excepciones import (
    AsistenteInactivo,
    BloqueNoDeclarado,
    SinTopeVigente,
    TopeSemanalExcedido,
    TraslapeDeTurnos,
)
from domain.objetos_de_valor import BloqueDisponibilidad, FranjaHoraria, Semana
from infrastructure.adaptadores.en_memoria.asistentes import RepositorioAsistentesEnMemoria
from infrastructure.adaptadores.en_memoria.laboratorios import RepositorioLaboratoriosEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria
from tests.domain.fabricas import asistente, cr, tope, turno

TODO_NOVIEMBRE = FranjaHoraria(cr(2026, 11, 1), cr(2026, 12, 1))
MANANAS_LABORALES = tuple(BloqueDisponibilidad(d, time(8, 0), time(12, 0)) for d in range(5))


class RepositorioTurnosEspia(RepositorioTurnosEnMemoria):
    """Doble que registra cada llamada a ``guardar``."""

    def __init__(self, turnos=()) -> None:
        super().__init__(turnos)
        self.guardados: list[Turno] = []

    def guardar(self, turno: Turno) -> None:
        self.guardados.append(turno)
        super().guardar(turno)


@dataclass
class Escenario:
    caso: AsignarTurno
    turnos: RepositorioTurnosEspia
    asistentes: RepositorioAsistentesEnMemoria

    def asignar(self, inicio, fin, laboratorio="LAB-1", asistente_id="A-1", acepta=False):
        return self.caso.ejecutar(
            SolicitudAsignarTurno(laboratorio, asistente_id, inicio, fin, acepta)
        )


def escenario(*asistentes, turnos=()) -> Escenario:
    repo_asistentes = RepositorioAsistentesEnMemoria(asistentes or [asistente("A-1")])
    repo_laboratorios = RepositorioLaboratoriosEnMemoria(
        [
            Laboratorio("LAB-1", "Laboratorio 1", "Cartago"),
            Laboratorio("LAB-SJ", "Laboratorio San José", "San José"),
        ]
    )
    repo_turnos = RepositorioTurnosEspia(turnos)
    caso = AsignarTurno(repo_asistentes, repo_laboratorios, repo_turnos)
    return Escenario(caso, repo_turnos, repo_asistentes)


def turnos_de(esc: Escenario, asistente_id: str = "A-1") -> tuple[Turno, ...]:
    return esc.turnos.turnos_de_asistente_en(asistente_id, TODO_NOVIEMBRE)


# -- Poscondiciones ------------------------------------------------------------


def test_asignar_turno_pc1_crea_turno_con_identificador_propio_y_un_responsable() -> None:
    esc = escenario()

    resultado = esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10))

    assert resultado == TurnoAsignado(
        "T-0001", "LAB-1", "A-1", cr(2026, 11, 16, 8), cr(2026, 11, 16, 10), False
    )
    creado = esc.turnos.obtener(resultado.turno_id)
    assert (creado.laboratorio_id, creado.asistente_id) == ("LAB-1", "A-1")
    assert creado.franja == FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10))


def test_asignar_turno_pc2_guarda_el_turno_una_vez_y_queda_consultable() -> None:
    esc = escenario()

    resultado = esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10))

    assert [t.id for t in esc.turnos.guardados] == [resultado.turno_id]
    assert [t.id for t in turnos_de(esc)] == [resultado.turno_id]


def test_asignar_turno_pc3_turno_contiguo_en_otro_campus_no_deja_traslapes() -> None:
    previo = turno("T-0100", FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10)), laboratorio_id="LAB-SJ")
    esc = escenario(turnos=[previo])

    esc.asignar(cr(2026, 11, 16, 10), cr(2026, 11, 16, 12))

    propios = turnos_de(esc)
    assert len(propios) == 2
    assert not any(a.traslapa_con(b) for a in propios for b in propios if a is not b)


def test_asignar_turno_pc4_puede_llegar_exactamente_al_tope_semanal() -> None:
    esc = escenario(
        asistente(topes=(tope(240),)),
        turnos=[turno("T-0100", FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10)))],
    )

    esc.asignar(cr(2026, 11, 18, 8), cr(2026, 11, 18, 10))

    semana = Semana(date(2026, 11, 16))
    total = sum(t.minutos_por_semana().get(semana, 0) for t in turnos_de(esc))
    assert total == 240 == esc.asistentes.obtener("A-1").tope_para(semana).minutos


def test_asignar_turno_pc4_turno_que_cruza_de_semana_reparte_sus_minutos() -> None:
    # Tope 3 h; la semana del 16 ya tiene 2 h. El turno nuevo aporta 1 h a la semana
    # del 16 (domingo 23:00-24:00) y 2 h a la del 23: ninguna semana pasa de 3 h.
    esc = escenario(
        asistente(topes=(tope(180),)),
        turnos=[turno("T-0100", FranjaHoraria(cr(2026, 11, 20, 8), cr(2026, 11, 20, 10)))],
    )

    esc.asignar(cr(2026, 11, 22, 23), cr(2026, 11, 23, 2))

    for semana in (Semana(date(2026, 11, 16)), Semana(date(2026, 11, 23))):
        assert sum(t.minutos_por_semana().get(semana, 0) for t in turnos_de(esc)) <= 180


def test_asignar_turno_pc5_dentro_de_la_disponibilidad_no_requiere_aceptacion() -> None:
    esc = escenario(asistente(disponibilidad=MANANAS_LABORALES))

    resultado = esc.asignar(cr(2026, 11, 16, 9), cr(2026, 11, 16, 11), acepta=True)

    assert resultado.aceptado_fuera_de_disponibilidad is False


def test_asignar_turno_pc5_fuera_de_la_disponibilidad_queda_registrada_la_aceptacion() -> None:
    esc = escenario(asistente(disponibilidad=MANANAS_LABORALES))

    resultado = esc.asignar(cr(2026, 11, 16, 14), cr(2026, 11, 16, 16), acepta=True)

    assert resultado.aceptado_fuera_de_disponibilidad is True
    assert esc.turnos.obtener(resultado.turno_id).aceptado_fuera_de_disponibilidad is True


def test_asignar_turno_pc5_turno_nocturno_se_valida_por_tramo_diario() -> None:
    nocturna = (
        BloqueDisponibilidad(0, time(18, 0), time(23, 59)),  # Lunes hasta fin del día.
        BloqueDisponibilidad(1, time(0, 0), time(3, 0)),  # Martes de madrugada.
    )
    esc = escenario(asistente(disponibilidad=nocturna))

    resultado = esc.asignar(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2))

    assert resultado.aceptado_fuera_de_disponibilidad is False
    assert len(esc.turnos.obtener(resultado.turno_id).tramos_por_dia()) == 2


# -- Extensiones ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [
        (cr(2026, 11, 16, 10), cr(2026, 11, 16, 8)),
        (cr(2026, 11, 16, 8), cr(2026, 11, 16, 8)),
        (datetime(2026, 11, 16, 8), datetime(2026, 11, 16, 10)),
        (
            datetime(2026, 11, 16, 14, tzinfo=timezone.utc),
            datetime(2026, 11, 16, 16, tzinfo=timezone.utc),
        ),
        (cr(2026, 11, 16, 8).replace(second=30), cr(2026, 11, 16, 10)),
        ("2026-11-16 08:00", "2026-11-16 10:00"),
    ],
)
def test_asignar_turno_e1_franja_invalida(inicio, fin) -> None:
    esc = escenario()

    with pytest.raises(FranjaInvalida):
        esc.asignar(inicio, fin)

    assert esc.turnos.guardados == []


def test_asignar_turno_e2_laboratorio_inexistente() -> None:
    esc = escenario()

    with pytest.raises(LaboratorioNoEncontrado):
        esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10), laboratorio="LAB-X")

    assert esc.turnos.guardados == []


def test_asignar_turno_e3_asistente_inexistente() -> None:
    esc = escenario()

    with pytest.raises(AsistenteNoEncontrado):
        esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10), asistente_id="A-X")

    assert esc.turnos.guardados == []


@pytest.mark.parametrize("estado", [EstadoAsistente.RENUNCIO, EstadoAsistente.DADO_DE_BAJA])
def test_asignar_turno_e4_asistente_que_ya_no_esta_activo(estado: EstadoAsistente) -> None:
    esc = escenario(asistente(estado=estado))

    with pytest.raises(AsistenteInactivo):
        esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10))

    assert esc.turnos.guardados == []


def test_asignar_turno_e5_franja_fuera_del_semestre_del_asistente() -> None:
    esc = escenario()

    with pytest.raises(AsistenteInactivo, match="semestre"):
        esc.asignar(cr(2026, 12, 1, 8), cr(2026, 12, 1, 10))

    assert esc.turnos.guardados == []


def test_asignar_turno_e6_bloque_no_declarado_sin_aceptacion() -> None:
    esc = escenario(asistente(disponibilidad=MANANAS_LABORALES))

    with pytest.raises(BloqueNoDeclarado):
        esc.asignar(cr(2026, 11, 16, 14), cr(2026, 11, 16, 16))

    assert esc.turnos.guardados == []


def test_asignar_turno_e6_turno_nocturno_con_un_tramo_no_declarado() -> None:
    solo_lunes = (BloqueDisponibilidad(0, time(18, 0), time(23, 59)),)
    esc = escenario(asistente(disponibilidad=solo_lunes))

    with pytest.raises(BloqueNoDeclarado):
        esc.asignar(cr(2026, 11, 16, 20), cr(2026, 11, 17, 2))

    assert esc.turnos.guardados == []


def test_asignar_turno_e7_traslape_en_el_mismo_laboratorio() -> None:
    previo = turno("T-0100", FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10)))
    esc = escenario(turnos=[previo])

    with pytest.raises(TraslapeDeTurnos) as error:
        esc.asignar(cr(2026, 11, 16, 9), cr(2026, 11, 16, 11))

    assert error.value.turnos_en_conflicto == ("T-0100",)
    assert esc.turnos.guardados == []


def test_asignar_turno_e7_traslape_con_turno_de_otro_laboratorio_y_campus() -> None:
    previo = turno("T-0100", FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10)), laboratorio_id="LAB-SJ")
    esc = escenario(turnos=[previo])

    with pytest.raises(TraslapeDeTurnos):
        esc.asignar(cr(2026, 11, 16, 9), cr(2026, 11, 16, 11), laboratorio="LAB-1")

    assert esc.turnos.guardados == []


def test_asignar_turno_e8_superaria_el_tope_semanal() -> None:
    esc = escenario(
        asistente(topes=(tope(240),)),
        turnos=[turno("T-0100", FranjaHoraria(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10)))],
    )

    with pytest.raises(TopeSemanalExcedido) as error:
        esc.asignar(cr(2026, 11, 18, 8), cr(2026, 11, 18, 11))

    assert (error.value.minutos_totales, error.value.minutos_tope) == (300, 240)
    assert esc.turnos.guardados == []


def test_asignar_turno_e8_turno_que_cruza_de_semana_excede_en_la_segunda() -> None:
    esc = escenario(
        asistente(topes=(tope(180),)),
        turnos=[turno("T-0100", FranjaHoraria(cr(2026, 11, 24, 8), cr(2026, 11, 24, 10)))],
    )

    with pytest.raises(TopeSemanalExcedido) as error:
        esc.asignar(cr(2026, 11, 22, 23), cr(2026, 11, 23, 2))

    assert error.value.semana == Semana(date(2026, 11, 23))
    assert esc.turnos.guardados == []


def test_asignar_turno_e9_semana_sin_tope_vigente() -> None:
    esc = escenario(asistente(topes=(tope(600, desde=date(2026, 11, 23)),)))

    with pytest.raises(SinTopeVigente):
        esc.asignar(cr(2026, 11, 16, 8), cr(2026, 11, 16, 10))

    assert esc.turnos.guardados == []
