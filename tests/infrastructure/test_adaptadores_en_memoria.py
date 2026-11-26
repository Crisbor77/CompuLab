from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest

from domain.entidades.asistente import Categoria
from domain.entidades.laboratorio import Laboratorio
from domain.entidades.maquina import Maquina
from domain.entidades.marcaje import Marcaje
from domain.objetos_de_valor import FranjaHoraria
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.puertos.asignacion_turnos import RepositorioTurnos
from domain.puertos.cierre_mensual import (
    ConfiguracionTarifas,
    ConsultaTurnos,
    RepositorioMarcajes,
)
from domain.puertos.comunes import (
    Notificador,
    Reloj,
    RepositorioAsistentes,
    RepositorioLaboratorios,
)
from domain.puertos.reservas_maquinas import ConsultaAperturaLaboratorio, RepositorioMaquinas
from domain.zona_horaria import DESFASE_ZONA_HORARIA
from infrastructure.adaptadores.en_memoria.apertura import ConsultaAperturaEnMemoria
from infrastructure.adaptadores.en_memoria.asistentes import RepositorioAsistentesEnMemoria
from infrastructure.adaptadores.en_memoria.laboratorios import RepositorioLaboratoriosEnMemoria
from infrastructure.adaptadores.en_memoria.maquinas import RepositorioMaquinasEnMemoria
from infrastructure.adaptadores.en_memoria.marcajes import RepositorioMarcajesEnMemoria
from infrastructure.adaptadores.en_memoria.notificador import (
    NotificacionRegistrada,
    NotificadorEnMemoria,
)
from infrastructure.adaptadores.en_memoria.reloj import RelojFalso
from infrastructure.adaptadores.en_memoria.tarifas import ConfiguracionTarifasEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria
from infrastructure.adaptadores.reloj_sistema import RelojSistema
from tests.domain.fabricas import asistente, cr, franja, turno

LAB_1 = Laboratorio("LAB-1", "Laboratorio 1", "Cartago")


def _apertura(*turnos_iniciales):
    return ConsultaAperturaEnMemoria(
        RepositorioLaboratoriosEnMemoria([LAB_1]), RepositorioTurnosEnMemoria(turnos_iniciales)
    )


# -- Conformidad con los puertos ----------------------------------------------


@pytest.mark.parametrize(
    ("adaptador", "puertos"),
    [
        (RepositorioAsistentesEnMemoria(), (RepositorioAsistentes,)),
        (RepositorioLaboratoriosEnMemoria(), (RepositorioLaboratorios,)),
        (RepositorioTurnosEnMemoria(), (RepositorioTurnos, ConsultaTurnos)),
        (RepositorioMaquinasEnMemoria(), (RepositorioMaquinas,)),
        (RepositorioMarcajesEnMemoria(), (RepositorioMarcajes,)),
        (ConfiguracionTarifasEnMemoria(), (ConfiguracionTarifas,)),
        (_apertura(), (ConsultaAperturaLaboratorio,)),
        (RelojFalso(cr(2026, 11, 16, 8)), (Reloj,)),
        (RelojSistema(), (Reloj,)),
        (NotificadorEnMemoria(), (Notificador,)),
    ],
)
def test_cada_adaptador_implementa_sus_puertos(adaptador: object, puertos: tuple) -> None:
    assert all(isinstance(adaptador, puerto) for puerto in puertos)


# -- Repositorios por identificador -------------------------------------------


def test_repositorios_obtienen_por_identificador_y_devuelven_none_si_no_existe() -> None:
    asistentes = RepositorioAsistentesEnMemoria([asistente("A-1")])
    maquinas = RepositorioMaquinasEnMemoria([Maquina("PC-01", "LAB-1")])
    laboratorios = RepositorioLaboratoriosEnMemoria([LAB_1])

    assert asistentes.obtener("A-1") == asistente("A-1")
    assert maquinas.obtener("PC-01").laboratorio_id == "LAB-1"
    assert laboratorios.obtener("LAB-1") == LAB_1
    assert asistentes.obtener("X") is None
    assert maquinas.obtener("X") is None
    assert laboratorios.obtener("X") is None


def test_maquinas_de_un_laboratorio_en_orden_determinista() -> None:
    maquinas = RepositorioMaquinasEnMemoria(
        [Maquina("PC-02", "LAB-1"), Maquina("PC-09", "LAB-2"), Maquina("PC-01", "LAB-1")]
    )

    assert [m.id for m in maquinas.de_laboratorio("LAB-1")] == ["PC-01", "PC-02"]


# -- Turnos --------------------------------------------------------------------


def test_guardar_turno_agrega_o_reemplaza_por_identificador() -> None:
    repo = RepositorioTurnosEnMemoria()

    repo.guardar(turno("T-1", franja(16, 8, 10)))
    repo.guardar(turno("T-1", franja(16, 12, 14)))

    assert repo.obtener("T-1").franja == franja(16, 12, 14)


def test_siguiente_identificador_no_repite_identificadores_existentes() -> None:
    repo = RepositorioTurnosEnMemoria([turno("T-0001", franja(16, 8, 10))])

    primero = repo.siguiente_identificador()
    segundo = repo.siguiente_identificador()

    assert primero == "T-0002" and segundo == "T-0003"


def test_turnos_de_asistente_en_cualquier_laboratorio_que_tocan_la_franja() -> None:
    repo = RepositorioTurnosEnMemoria(
        [
            turno("T-3", franja(16, 14, 16), laboratorio_id="LAB-2"),
            turno("T-1", franja(16, 8, 10), laboratorio_id="LAB-1"),
            turno("T-2", franja(16, 10, 12), asistente_id="A-2"),
            turno("T-4", franja(17, 8, 10)),
        ]
    )

    encontrados = repo.turnos_de_asistente_en("A-1", FranjaHoraria(cr(2026, 11, 16), cr(2026, 11, 17)))

    assert [t.id for t in encontrados] == ["T-1", "T-3"]


# -- Apertura ------------------------------------------------------------------


def test_apertura_usa_los_turnos_cargados_del_laboratorio() -> None:
    apertura = _apertura(turno("T-1", franja(16, 8, 10)), turno("T-2", franja(16, 10, 12), "A-2"))

    assert apertura.laboratorio_abierto_en("LAB-1", franja(16, 9, 11))
    assert not apertura.laboratorio_abierto_en("LAB-1", franja(16, 11, 13))


def test_apertura_de_laboratorio_inexistente_es_falsa() -> None:
    assert not _apertura(turno("T-1", franja(16, 8, 10))).laboratorio_abierto_en("LAB-X", franja(16, 8, 9))


# -- Marcajes ------------------------------------------------------------------


def test_marcajes_en_incluye_los_que_tocan_la_franja_y_los_incompletos() -> None:
    noviembre = FranjaHoraria(cr(2026, 11, 1), cr(2026, 12, 1))
    repo = RepositorioMarcajesEnMemoria(
        [
            Marcaje("M-3", "A-1", "T-3", cr(2026, 11, 20, 8), None),
            Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 2, 8), cr(2026, 11, 2, 10)),
            Marcaje("M-0", "A-1", "T-0", cr(2026, 10, 30, 8), cr(2026, 10, 30, 10)),
            Marcaje("M-2", "A-1", "T-2", cr(2026, 10, 31, 22), cr(2026, 11, 1, 2)),
            Marcaje("M-4", "A-1", "T-4", cr(2026, 12, 1, 8), None),
        ]
    )

    assert [m.id for m in repo.marcajes_en(noviembre)] == ["M-2", "M-1", "M-3"]


# -- Tarifas -------------------------------------------------------------------


def test_configuracion_de_tarifas_devuelve_la_version_vigente() -> None:
    julio = TarifasVigentes(
        date(2026, 7, 1), cr(2026, 7, 1, 9),
        {Categoria.A: Decimal("1500"), Categoria.B: Decimal("1800")}, Decimal("0.25"),
    )
    configuracion = ConfiguracionTarifasEnMemoria([julio])

    assert configuracion.vigentes_en(date(2026, 11, 15)) == julio
    assert configuracion.vigentes_en(date(2026, 6, 1)) is None
    with pytest.raises(ValueError):
        configuracion.registrar("tarifa")  # type: ignore[arg-type]


# -- Reloj y notificador --------------------------------------------------------


def test_reloj_falso_es_fijo_y_avanza_solo_cuando_se_pide() -> None:
    reloj = RelojFalso(cr(2026, 11, 16, 8, 0))

    assert reloj.ahora() == reloj.ahora() == cr(2026, 11, 16, 8, 0)
    reloj.avanzar(timedelta(minutes=15))
    assert reloj.ahora() == cr(2026, 11, 16, 8, 15)
    with pytest.raises(ValueError):
        reloj.avanzar(timedelta(minutes=-1))


def test_reloj_falso_exige_la_zona_del_sistema() -> None:
    with pytest.raises(ValueError, match="America/Costa_Rica"):
        RelojFalso(datetime(2026, 11, 16, 14, 0, tzinfo=timezone.utc))


def test_reloj_del_sistema_devuelve_hora_de_costa_rica() -> None:
    assert RelojSistema().ahora().utcoffset() == DESFASE_ZONA_HORARIA


def test_notificador_en_memoria_registra_las_notificaciones_en_orden() -> None:
    notificador = NotificadorEnMemoria()

    notificador.notificar("E-1", "Reserva cancelada")
    notificador.notificar("C-1", "Turno sin cubrir")

    assert notificador.enviadas == (
        NotificacionRegistrada("E-1", "Reserva cancelada"),
        NotificacionRegistrada("C-1", "Turno sin cubrir"),
    )
