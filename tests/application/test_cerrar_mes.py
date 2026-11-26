"""Pruebas del contrato 3 «Cerrar mes» (docs/contratos.md): una por PC y por E.

Se cierra noviembre de 2026 (empieza en domingo: la semana del 26 de octubre al
1 de noviembre cruza de mes). Tarifas: A = 1500/h (25 por minuto) y
B = 1800/h (30 por minuto), con un recargo del 25 %. Reloj: 1 de diciembre, 08:00.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

import pytest

from application.casos_de_uso.cerrar_mes import CerrarMes, ResultadoCierre
from application.errores import DatosInconsistentes, FalloGeneracionArchivo
from domain.entidades.asistente import Asistente, Categoria
from domain.entidades.cierre_mensual import CierreMensual, TarifaAplicada, TopeAplicado
from domain.entidades.marcaje import Marcaje
from domain.entidades.turno import Turno
from domain.excepciones import MarcajesIncompletos, PeriodoNoTerminado, SinTarifaVigente
from domain.objetos_de_valor import FranjaHoraria, PeriodoMensual, Semana
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.puertos.cierre_mensual import ArchivoBecas
from infrastructure.adaptadores.en_memoria.asistentes import RepositorioAsistentesEnMemoria
from infrastructure.adaptadores.en_memoria.cierres import (
    GeneradorArchivoBecasEnMemoria,
    RepositorioCierresEnMemoria,
)
from infrastructure.adaptadores.en_memoria.marcajes import RepositorioMarcajesEnMemoria
from infrastructure.adaptadores.en_memoria.notificador import NotificadorEnMemoria
from infrastructure.adaptadores.en_memoria.reloj import RelojFalso
from infrastructure.adaptadores.en_memoria.tarifas import ConfiguracionTarifasEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria
from tests.domain.fabricas import SEMESTRE, asistente, cr, disponibilidad_completa, tope

NOVIEMBRE = PeriodoMensual(2026, 11)
COORDINADOR = "COORD-SOPORTE"


def tarifas(desde: date = date(2026, 7, 1), a: str = "1500", b: str = "1800", recargo: str = "0.25"):
    return TarifasVigentes(desde, cr(2026, 7, 1, 9), {Categoria.A: Decimal(a), Categoria.B: Decimal(b)}, Decimal(recargo))


TARIFAS_BASE = tarifas()


def asistente_b(id: str = "A-2") -> Asistente:
    return Asistente(id, "Bruno Mora", Categoria.B, SEMESTRE, disponibilidad_completa(), (tope(1200),))


class Bitacora(list):
    """Orden de las llamadas a los dobles, para comprobar «guardar antes de generar»."""


class RepositorioCierresEspia(RepositorioCierresEnMemoria):
    def __init__(self, bitacora: Bitacora) -> None:
        super().__init__()
        self.bitacora = bitacora
        self.guardados: list[CierreMensual] = []

    def guardar(self, cierre: CierreMensual) -> None:
        self.bitacora.append("guardar")
        self.guardados.append(cierre)
        super().guardar(cierre)


class GeneradorEspia(GeneradorArchivoBecasEnMemoria):
    def __init__(self, bitacora: Bitacora, cierres: RepositorioCierresEnMemoria, fallos: int = 0) -> None:
        super().__init__()
        self.bitacora = bitacora
        self.cierres = cierres
        self.fallos_pendientes = fallos
        self.recibidos: list[CierreMensual] = []
        self.guardado_al_generar: list[bool] = []

    def generar(self, cierre: CierreMensual) -> ArchivoBecas:
        self.bitacora.append("generar")
        self.recibidos.append(cierre)
        self.guardado_al_generar.append(self.cierres.obtener(cierre.periodo) is cierre)
        if self.fallos_pendientes:
            self.fallos_pendientes -= 1
            raise OSError("disco lleno")
        return super().generar(cierre)


@dataclass
class Escenario:
    caso: CerrarMes
    marcajes: RepositorioMarcajesEnMemoria
    turnos: RepositorioTurnosEnMemoria
    asistentes: RepositorioAsistentesEnMemoria
    configuracion: ConfiguracionTarifasEnMemoria
    cierres: RepositorioCierresEspia
    generador: GeneradorEspia
    notificador: NotificadorEnMemoria
    reloj: RelojFalso
    bitacora: Bitacora = field(default_factory=Bitacora)

    def cerrar(self) -> ResultadoCierre:
        return self.caso.ejecutar(NOVIEMBRE)

    def trabajo(self, id: str, inicio: datetime, fin: datetime | None, asistente_id: str = "A-1",
                turno_desde: datetime | None = None) -> None:
        """Agrega un turno y su marcaje. ``turno_desde`` fija la hora de inicio del turno."""
        inicio_turno = turno_desde or inicio
        fin_turno = fin if fin and fin > inicio_turno else inicio_turno.replace(hour=23, minute=59)
        self.turnos.guardar(Turno(f"T-{id}", "LAB-1", asistente_id, FranjaHoraria(inicio_turno, fin_turno)))
        self.marcajes.guardar(Marcaje(f"M-{id}", asistente_id, f"T-{id}", inicio, fin))


def escenario(*asistentes, configuracion=(TARIFAS_BASE,), fallos_generador: int = 0,
              ahora: datetime = cr(2026, 12, 1, 8)) -> Escenario:
    bitacora = Bitacora()
    repo_asistentes = RepositorioAsistentesEnMemoria(asistentes or [asistente("A-1")])
    marcajes = RepositorioMarcajesEnMemoria()
    turnos = RepositorioTurnosEnMemoria()
    config = ConfiguracionTarifasEnMemoria(configuracion)
    cierres = RepositorioCierresEspia(bitacora)
    generador = GeneradorEspia(bitacora, cierres, fallos_generador)
    notificador = NotificadorEnMemoria()
    reloj = RelojFalso(ahora)
    caso = CerrarMes(marcajes, repo_asistentes, turnos, config, cierres, generador, notificador, reloj, COORDINADOR)
    return Escenario(caso, marcajes, turnos, repo_asistentes, config, cierres, generador, notificador, reloj, bitacora)


# -- Poscondiciones ------------------------------------------------------------


def test_cerrar_mes_pc1_una_linea_por_asistente_con_minutos_de_sus_marcajes_reales() -> None:
    esc = escenario(asistente("A-1"), asistente_b("A-2"))
    # El turno es de 08:00 a 10:00, pero el asistente marcó de 08:05 a 09:50.
    esc.turnos.guardar(Turno("T-1", "LAB-1", "A-1", FranjaHoraria(cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))))
    esc.marcajes.guardar(Marcaje("M-1", "A-1", "T-1", cr(2026, 11, 3, 8, 5), cr(2026, 11, 3, 9, 50)))
    esc.trabajo("2", cr(2026, 11, 4, 9), cr(2026, 11, 4, 12), asistente_id="A-2")

    cierre = esc.cerrar().cierre

    assert [l.asistente_id for l in cierre.lineas] == ["A-1", "A-2"]
    a1, a2 = cierre.linea_de("A-1"), cierre.linea_de("A-2")
    assert (a1.categoria, a1.minutos_trabajados, a1.minutos_pagables, a1.monto) == (Categoria.A, 105, 105, Decimal("2625.00"))
    assert (a2.categoria, a2.minutos_trabajados, a2.monto) == (Categoria.B, 180, Decimal("5400.00"))
    assert cierre.cerrado_en == cr(2026, 12, 1, 8)


def test_cerrar_mes_pc1_marcajes_que_cruzan_el_fin_de_mes_se_dividen_por_calendario() -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 10, 31, 22), cr(2026, 11, 1, 2))  # 2 h en octubre, 2 h en noviembre.
    esc.trabajo("2", cr(2026, 11, 30, 22), cr(2026, 12, 1, 2))  # 2 h en noviembre, 2 h en diciembre.

    linea = esc.cerrar().cierre.linea_de("A-1")

    assert linea.minutos_trabajados == 240


@pytest.mark.parametrize(
    ("inicio", "fin", "turno_desde", "monto", "con_recargo"),
    [
        (cr(2026, 11, 3, 8), cr(2026, 11, 3, 10), None, "3000.00", 0),  # Martes de día.
        (cr(2026, 11, 3, 18), cr(2026, 11, 3, 20), None, "3750.00", 120),  # Turno desde las 18:00.
        (cr(2026, 11, 7, 8), cr(2026, 11, 7, 10), None, "3750.00", 120),  # Sábado.
        (cr(2026, 11, 8, 8), cr(2026, 11, 8, 10), None, "3750.00", 120),  # Domingo.
        (cr(2026, 11, 7, 19), cr(2026, 11, 7, 21), None, "3750.00", 120),  # Ambas: un solo recargo.
        (cr(2026, 11, 3, 18), cr(2026, 11, 3, 20), cr(2026, 11, 3, 17), "3000.00", 0),  # Turno de las 17:00.
    ],
)
def test_cerrar_mes_pc2_tarifa_de_la_categoria_y_un_unico_recargo(inicio, fin, turno_desde, monto, con_recargo) -> None:
    esc = escenario()
    esc.trabajo("1", inicio, fin, turno_desde=turno_desde)

    linea = esc.cerrar().cierre.linea_de("A-1")

    assert linea.monto == Decimal(monto)
    assert linea.minutos_con_recargo == con_recargo


def test_cerrar_mes_pc2_redondeo_unico_a_centimos_half_up() -> None:
    esc = escenario(configuracion=(tarifas(a="1000.50"),))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 8, 3))  # 3 × 1000.50 / 60 = 50.025.

    assert esc.cerrar().cierre.linea_de("A-1").monto == Decimal("50.03")


def test_cerrar_mes_pc2_usa_la_tarifa_vigente_de_cada_fecha() -> None:
    esc = escenario(configuracion=(TARIFAS_BASE, tarifas(desde=date(2026, 11, 16), a="1560")))
    esc.trabajo("1", cr(2026, 11, 10, 8), cr(2026, 11, 10, 9))
    esc.trabajo("2", cr(2026, 11, 17, 8), cr(2026, 11, 17, 9))

    linea = esc.cerrar().cierre.linea_de("A-1")

    assert linea.monto == Decimal("3060.00")
    assert [t.tarifa_por_hora for t in linea.tarifas_aplicadas] == [Decimal("1500"), Decimal("1560")]


def test_cerrar_mes_pc3_minutos_sobre_el_tope_no_se_pagan_en_orden_cronologico() -> None:
    esc = escenario(asistente("A-1", topes=(tope(180),)))
    esc.trabajo("1", cr(2026, 11, 2, 8), cr(2026, 11, 2, 10))  # Lunes: 120 pagables.
    esc.trabajo("2", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))  # Martes: 60 pagables, 60 no.

    linea = esc.cerrar().cierre.linea_de("A-1")

    assert (linea.minutos_trabajados, linea.minutos_pagables, linea.minutos_no_pagables) == (240, 180, 60)
    assert linea.monto == Decimal("4500.00")


def test_cerrar_mes_pc3_la_semana_que_cruza_de_mes_considera_lo_trabajado_en_octubre() -> None:
    esc = escenario(asistente("A-1", topes=(tope(180),)))
    esc.trabajo("1", cr(2026, 10, 30, 8), cr(2026, 10, 30, 10))  # Viernes de octubre: 120 del tope.
    esc.trabajo("2", cr(2026, 11, 1, 8), cr(2026, 11, 1, 10))  # Domingo 1: solo quedan 60.

    linea = esc.cerrar().cierre.linea_de("A-1")

    assert (linea.minutos_trabajados, linea.minutos_pagables, linea.minutos_no_pagables) == (120, 60, 60)
    assert linea.monto == Decimal("1875.00")  # 60 min × 25 × 1.25 (domingo).


def test_cerrar_mes_pc4_guarda_instantanea_que_no_cambia_con_la_configuracion() -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))
    cierre = esc.cerrar().cierre

    assert cierre.tarifas_usadas == (TARIFAS_BASE,)
    assert TopeAplicado("A-1", Semana(date(2026, 11, 2)), 1200) in cierre.topes_usados
    assert cierre.linea_de("A-1").tarifas_aplicadas == (TarifaAplicada(date(2026, 7, 1), Decimal("1500"), Decimal("0.25")),)

    esc.configuracion.registrar(tarifas(desde=date(2026, 11, 1), a="9999"))
    esc.asistentes.obtener("A-1").corregir_tope(tope(60, desde=date(2026, 11, 2), registrado=cr(2026, 12, 1, 9)))
    otra_vez = esc.cerrar()

    assert otra_vez.cierre.linea_de("A-1").monto == Decimal("3000.00")
    assert otra_vez.cierre.tarifas_usadas == (TARIFAS_BASE,)


def test_cerrar_mes_pc5_el_cierre_se_guarda_antes_de_generar_el_archivo() -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    esc.cerrar()

    assert esc.bitacora == ["guardar", "generar"]
    assert esc.generador.guardado_al_generar == [True]


def test_cerrar_mes_pc6_el_archivo_se_genera_desde_el_cierre_guardado() -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    resultado = esc.cerrar()

    assert esc.generador.recibidos == [esc.cierres.obtener(NOVIEMBRE)]
    assert resultado.archivo.nombre == "becas_2026-11_PROVISIONAL.csv"
    assert "A-1,A,120,120,0,0,3000.00" in resultado.archivo.contenido
    assert resultado.recuperado is False


def test_cerrar_mes_pc7_avisa_al_coordinador_de_soporte_las_horas_no_pagables() -> None:
    esc = escenario(asistente("A-1", topes=(tope(60),)), asistente_b("A-2"))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10), asistente_id="A-1")
    esc.trabajo("2", cr(2026, 11, 3, 8), cr(2026, 11, 3, 9), asistente_id="A-2")

    esc.cerrar()

    assert [n.destinatario_id for n in esc.notificador.enviadas] == [COORDINADOR]
    assert "A-1" in esc.notificador.enviadas[0].mensaje
    assert "60 minutos" in esc.notificador.enviadas[0].mensaje


# -- Extensiones ---------------------------------------------------------------


def test_cerrar_mes_e1_el_mes_todavia_no_termina() -> None:
    esc = escenario(ahora=cr(2026, 11, 30, 23, 59))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    with pytest.raises(PeriodoNoTerminado):
        esc.cerrar()

    assert esc.cierres.guardados == [] and esc.generador.recibidos == []


def test_cerrar_mes_e2_mes_ya_cerrado_no_se_recalcula_y_regenera_el_archivo() -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))
    primero = esc.cerrar()
    esc.trabajo("2", cr(2026, 11, 4, 8), cr(2026, 11, 4, 12))  # Un cambio posterior no se toma.

    segundo = esc.cerrar()

    assert segundo.recuperado is True
    assert segundo.cierre is primero.cierre
    assert segundo.cierre.linea_de("A-1").minutos_trabajados == 120
    assert len(esc.cierres.guardados) == 1
    assert esc.bitacora == ["guardar", "generar", "generar"]
    assert segundo.archivo == primero.archivo


def test_cerrar_mes_e3_entrada_sin_salida_bloquea_el_cierre() -> None:
    esc = escenario(asistente("A-1"), asistente_b("A-2"))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10), asistente_id="A-1")
    esc.trabajo("2", cr(2026, 11, 4, 8), None, asistente_id="A-2")

    with pytest.raises(MarcajesIncompletos) as error:
        esc.cerrar()

    assert error.value.asistentes == ("A-2",)
    assert error.value.marcajes == ("M-2",)
    assert esc.cierres.obtener(NOVIEMBRE) is None and esc.generador.recibidos == []


@pytest.mark.parametrize("dato", ["asistente", "turno"])
def test_cerrar_mes_e4_marcaje_con_referencias_inexistentes(dato: str) -> None:
    esc = escenario()
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))
    if dato == "asistente":
        esc.marcajes.guardar(Marcaje("M-X", "A-FANTASMA", "T-1", cr(2026, 11, 5, 8), cr(2026, 11, 5, 9)))
    else:
        esc.marcajes.guardar(Marcaje("M-X", "A-1", "T-FANTASMA", cr(2026, 11, 5, 8), cr(2026, 11, 5, 9)))

    with pytest.raises(DatosInconsistentes, match="FANTASMA"):
        esc.cerrar()

    assert esc.cierres.guardados == []


def test_cerrar_mes_e4_asistente_sin_tope_vigente_para_una_semana() -> None:
    esc = escenario(asistente("A-1", topes=(tope(600, desde=date(2026, 11, 9)),)))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    with pytest.raises(DatosInconsistentes, match="tope"):
        esc.cerrar()

    assert esc.cierres.guardados == []


def test_cerrar_mes_e5_fecha_trabajada_sin_tarifas_vigentes() -> None:
    esc = escenario(configuracion=(tarifas(desde=date(2026, 11, 15)),))
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    with pytest.raises(SinTarifaVigente) as error:
        esc.cerrar()

    assert error.value.fecha == date(2026, 11, 3)
    assert esc.cierres.guardados == []


def test_cerrar_mes_e6_falla_el_archivo_el_cierre_queda_y_se_reintenta_sin_recalcular() -> None:
    esc = escenario(fallos_generador=1)
    esc.trabajo("1", cr(2026, 11, 3, 8), cr(2026, 11, 3, 10))

    with pytest.raises(FalloGeneracionArchivo, match="disco lleno"):
        esc.cerrar()
    guardado = esc.cierres.obtener(NOVIEMBRE)
    assert guardado is not None

    reintento = esc.cerrar()

    assert reintento.recuperado is True and reintento.cierre is guardado
    assert len(esc.cierres.guardados) == 1
    assert reintento.archivo.nombre == "becas_2026-11_PROVISIONAL.csv"
