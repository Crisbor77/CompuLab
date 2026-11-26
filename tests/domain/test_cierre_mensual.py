from datetime import date, datetime
from decimal import Decimal

import pytest

from domain.entidades.asistente import Categoria
from domain.entidades.cierre_mensual import CierreMensual, LineaCierre, TarifaAplicada, TopeAplicado
from domain.excepciones import PeriodoNoTerminado
from domain.objetos_de_valor import PeriodoMensual, Semana
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.servicios.cierre_mensual import redondear_monto, ventana_de_calculo
from tests.domain.fabricas import cr

NOVIEMBRE = PeriodoMensual(2026, 11)
TARIFA = TarifaAplicada(date(2026, 7, 1), Decimal("1500"), Decimal("0.25"))
TARIFAS = TarifasVigentes(
    date(2026, 7, 1), cr(2026, 7, 1, 9),
    {Categoria.A: Decimal("1500"), Categoria.B: Decimal("1800")}, Decimal("0.25"),
)


def linea(asistente_id="A-1", trabajados=120, pagables=120, no_pagables=0, recargo=0, monto="3000.00"):
    return LineaCierre(asistente_id, Categoria.A, trabajados, pagables, no_pagables, recargo, Decimal(monto), (TARIFA,))


def cierre(*lineas, cerrado_en: datetime = cr(2026, 12, 1, 8)) -> CierreMensual:
    return CierreMensual(NOVIEMBRE, cerrado_en, lineas or (linea(),), (TARIFAS,),
                         (TopeAplicado("A-1", Semana(date(2026, 11, 2)), 600),))


def test_cierre_es_inmutable_y_con_atributos_privados() -> None:
    c = cierre()

    assert all(nombre.startswith("_") for nombre in CierreMensual.__slots__)
    with pytest.raises(AttributeError):
        c._lineas = ()  # type: ignore[misc]


def test_total_y_lineas_con_minutos_no_pagables() -> None:
    c = cierre(linea("A-1"), linea("A-2", 180, 120, 60, 0, "3000.00"))

    assert c.total_a_pagar() == Decimal("6000.00")
    assert [l.asistente_id for l in c.lineas_con_minutos_no_pagables()] == ["A-2"]
    assert c.linea_de("A-9") is None


def test_no_se_cierra_antes_del_primer_dia_del_mes_siguiente() -> None:
    with pytest.raises(PeriodoNoTerminado):
        cierre(cerrado_en=cr(2026, 11, 30, 23, 59))
    cierre(cerrado_en=cr(2026, 12, 1, 0, 0))


def test_una_sola_linea_por_asistente() -> None:
    with pytest.raises(ValueError, match="una sola línea"):
        cierre(linea("A-1"), linea("A-1"))


@pytest.mark.parametrize(
    ("trabajados", "pagables", "no_pagables", "recargo", "monto"),
    [
        (120, 100, 10, 0, "1.00"),  # No suman.
        (120, 120, 0, 130, "1.00"),  # Más recargo que pagables.
        (120, 120, 0, 0, "1.001"),  # Monto sin redondear a céntimos.
        (120, 120, 0, 0, "-1.00"),  # Monto negativo.
        (0, 0, 0, 0, "0.00"),  # Línea sin minutos.
    ],
)
def test_linea_valida_sus_invariantes(trabajados, pagables, no_pagables, recargo, monto) -> None:
    with pytest.raises(ValueError):
        linea("A-1", trabajados, pagables, no_pagables, recargo, monto)


def test_redondeo_half_up_a_centimos() -> None:
    assert redondear_monto(Decimal("50.025")) == Decimal("50.03")
    assert redondear_monto(Decimal("50.0249")) == Decimal("50.02")


def test_ventana_de_calculo_empieza_el_lunes_de_la_semana_del_dia_uno() -> None:
    ventana = ventana_de_calculo(NOVIEMBRE)

    assert ventana.inicio.date() == date(2026, 10, 26)
    assert ventana.fin.date() == date(2026, 12, 1)
    assert ventana.inicio.utcoffset() == ventana.fin.utcoffset() == cr(2026, 1, 1).utcoffset()
