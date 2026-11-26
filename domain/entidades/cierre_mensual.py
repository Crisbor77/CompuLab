"""Cierre mensual: resultado histórico e inmutable del cálculo de pago (contrato 3)."""

from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal
from typing import Iterable

from domain.entidades._validacion import exigir_identificador
from domain.entidades.asistente import Categoria
from domain.excepciones import PeriodoNoTerminado
from domain.objetos_de_valor import PeriodoMensual, Semana
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.zona_horaria import ZONA_FIJA_DEL_SISTEMA

CENTIMOS = Decimal("0.01")


class _Inmutable:
    """Impide modificar atributos después del constructor."""

    __slots__ = ()

    def __setattr__(self, nombre: str, valor: object) -> None:
        raise AttributeError(f"{type(self).__name__} es inmutable.")

    def _fijar(self, nombre: str, valor: object) -> None:
        object.__setattr__(self, nombre, valor)


class TarifaAplicada(_Inmutable):
    """Tarifa de la categoría del asistente y recargo de una versión de tarifas usada."""

    __slots__ = ("_vigente_desde", "_tarifa_por_hora", "_porcentaje_recargo")

    def __init__(self, vigente_desde: date, tarifa_por_hora: Decimal, porcentaje_recargo: Decimal) -> None:
        if type(vigente_desde) is not date:
            raise ValueError("La vigencia de la tarifa aplicada debe ser una fecha.")
        if not isinstance(tarifa_por_hora, Decimal) or tarifa_por_hora <= 0:
            raise ValueError("La tarifa aplicada debe ser un Decimal positivo.")
        if not isinstance(porcentaje_recargo, Decimal) or porcentaje_recargo < 0:
            raise ValueError("El recargo aplicado debe ser un Decimal no negativo.")
        self._fijar("_vigente_desde", vigente_desde)
        self._fijar("_tarifa_por_hora", tarifa_por_hora)
        self._fijar("_porcentaje_recargo", porcentaje_recargo)

    @property
    def vigente_desde(self) -> date:
        return self._vigente_desde

    @property
    def tarifa_por_hora(self) -> Decimal:
        return self._tarifa_por_hora

    @property
    def porcentaje_recargo(self) -> Decimal:
        return self._porcentaje_recargo

    def _clave(self) -> tuple:
        return (self._vigente_desde, self._tarifa_por_hora, self._porcentaje_recargo)

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, TarifaAplicada) and otro._clave() == self._clave()

    def __hash__(self) -> int:
        return hash(self._clave())


class TopeAplicado(_Inmutable):
    """Tope semanal que se usó para un asistente en una semana."""

    __slots__ = ("_asistente_id", "_semana", "_minutos")

    def __init__(self, asistente_id: str, semana: Semana, minutos: int) -> None:
        self._fijar("_asistente_id", exigir_identificador(asistente_id, "El asistente del tope"))
        if not isinstance(semana, Semana):
            raise ValueError("El tope aplicado requiere una Semana.")
        if type(minutos) is not int or minutos <= 0:
            raise ValueError("El tope aplicado debe ser un entero positivo de minutos.")
        self._fijar("_semana", semana)
        self._fijar("_minutos", minutos)

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def semana(self) -> Semana:
        return self._semana

    @property
    def minutos(self) -> int:
        return self._minutos

    def _clave(self) -> tuple:
        return (self._asistente_id, self._semana, self._minutos)

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, TopeAplicado) and otro._clave() == self._clave()

    def __hash__(self) -> int:
        return hash(self._clave())


class LineaCierre(_Inmutable):
    """Resultado de un asistente en el mes."""

    __slots__ = (
        "_asistente_id",
        "_categoria",
        "_minutos_trabajados",
        "_minutos_pagables",
        "_minutos_no_pagables",
        "_minutos_con_recargo",
        "_monto",
        "_tarifas_aplicadas",
    )

    def __init__(
        self,
        asistente_id: str,
        categoria: Categoria,
        minutos_trabajados: int,
        minutos_pagables: int,
        minutos_no_pagables: int,
        minutos_con_recargo: int,
        monto: Decimal,
        tarifas_aplicadas: Iterable[TarifaAplicada],
    ) -> None:
        self._fijar("_asistente_id", exigir_identificador(asistente_id, "El asistente de la línea"))
        if not isinstance(categoria, Categoria):
            raise ValueError("La línea requiere la Categoria del asistente.")
        minutos = (minutos_trabajados, minutos_pagables, minutos_no_pagables, minutos_con_recargo)
        if any(type(valor) is not int or valor < 0 for valor in minutos):
            raise ValueError("Los minutos de la línea deben ser enteros no negativos.")
        if minutos_trabajados == 0:
            raise ValueError("Una línea de cierre requiere minutos trabajados en el mes.")
        if minutos_pagables + minutos_no_pagables != minutos_trabajados:
            raise ValueError("Los minutos pagables y no pagables deben sumar los trabajados.")
        if minutos_con_recargo > minutos_pagables:
            raise ValueError("Los minutos con recargo no pueden superar los pagables.")
        if not isinstance(monto, Decimal) or monto < 0 or monto != monto.quantize(CENTIMOS):
            raise ValueError("El monto debe ser un Decimal no negativo redondeado a céntimos.")
        tarifas = tuple(tarifas_aplicadas)
        if not tarifas or not all(isinstance(t, TarifaAplicada) for t in tarifas):
            raise ValueError("La línea debe indicar las tarifas aplicadas.")
        self._fijar("_categoria", categoria)
        self._fijar("_minutos_trabajados", minutos_trabajados)
        self._fijar("_minutos_pagables", minutos_pagables)
        self._fijar("_minutos_no_pagables", minutos_no_pagables)
        self._fijar("_minutos_con_recargo", minutos_con_recargo)
        self._fijar("_monto", monto)
        self._fijar("_tarifas_aplicadas", tuple(sorted(tarifas, key=lambda t: t.vigente_desde)))

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def categoria(self) -> Categoria:
        return self._categoria

    @property
    def minutos_trabajados(self) -> int:
        return self._minutos_trabajados

    @property
    def minutos_pagables(self) -> int:
        return self._minutos_pagables

    @property
    def minutos_no_pagables(self) -> int:
        return self._minutos_no_pagables

    @property
    def minutos_con_recargo(self) -> int:
        return self._minutos_con_recargo

    @property
    def monto(self) -> Decimal:
        return self._monto

    @property
    def tarifas_aplicadas(self) -> tuple[TarifaAplicada, ...]:
        return self._tarifas_aplicadas

    def tiene_minutos_no_pagables(self) -> bool:
        return self._minutos_no_pagables > 0


class CierreMensual(_Inmutable):
    """Resultado histórico del mes: no se recalcula ni se corrige (enunciado)."""

    __slots__ = ("_periodo", "_cerrado_en", "_lineas", "_tarifas_usadas", "_topes_usados")

    def __init__(
        self,
        periodo: PeriodoMensual,
        cerrado_en: datetime,
        lineas: Iterable[LineaCierre],
        tarifas_usadas: Iterable[TarifasVigentes],
        topes_usados: Iterable[TopeAplicado],
    ) -> None:
        if not isinstance(periodo, PeriodoMensual):
            raise ValueError("El cierre requiere un PeriodoMensual.")
        if not isinstance(cerrado_en, datetime) or cerrado_en.utcoffset() is None:
            raise ValueError("La fecha de cierre debe incluir zona horaria.")
        CierreMensual.verificar_periodo_terminado(periodo, cerrado_en)
        lineas_validas = tuple(lineas)
        if not all(isinstance(linea, LineaCierre) for linea in lineas_validas):
            raise ValueError("Las líneas del cierre deben ser LineaCierre.")
        ids = [linea.asistente_id for linea in lineas_validas]
        if len(ids) != len(set(ids)):
            raise ValueError("El cierre admite una sola línea por asistente.")
        tarifas = tuple(tarifas_usadas)
        if not all(isinstance(t, TarifasVigentes) for t in tarifas):
            raise ValueError("Las tarifas usadas deben ser TarifasVigentes.")
        if lineas_validas and not tarifas:
            raise ValueError("Un cierre con líneas debe guardar las tarifas usadas.")
        topes = tuple(topes_usados)
        if not all(isinstance(t, TopeAplicado) for t in topes):
            raise ValueError("Los topes usados deben ser TopeAplicado.")
        self._fijar("_periodo", periodo)
        self._fijar("_cerrado_en", cerrado_en)
        self._fijar("_lineas", tuple(sorted(lineas_validas, key=lambda l: l.asistente_id)))
        self._fijar("_tarifas_usadas", tuple(sorted(set(tarifas), key=lambda t: (t.vigente_desde, t.registrado_en))))
        self._fijar("_topes_usados", tuple(sorted(set(topes), key=lambda t: (t.asistente_id, t.semana))))

    @staticmethod
    def inicio_del_mes_siguiente(periodo: PeriodoMensual) -> datetime:
        return datetime.combine(periodo.siguiente().fecha_inicio, time.min, tzinfo=ZONA_FIJA_DEL_SISTEMA)

    @staticmethod
    def verificar_periodo_terminado(periodo: PeriodoMensual, ahora: datetime) -> None:
        """El mes se cierra a partir del primer día del mes siguiente a las 00:00 (E1)."""
        if ahora < CierreMensual.inicio_del_mes_siguiente(periodo):
            raise PeriodoNoTerminado(periodo)

    @property
    def periodo(self) -> PeriodoMensual:
        return self._periodo

    @property
    def cerrado_en(self) -> datetime:
        return self._cerrado_en

    @property
    def lineas(self) -> tuple[LineaCierre, ...]:
        return self._lineas

    @property
    def tarifas_usadas(self) -> tuple[TarifasVigentes, ...]:
        return self._tarifas_usadas

    @property
    def topes_usados(self) -> tuple[TopeAplicado, ...]:
        return self._topes_usados

    def linea_de(self, asistente_id: str) -> LineaCierre | None:
        return next((l for l in self._lineas if l.asistente_id == asistente_id), None)

    def total_a_pagar(self) -> Decimal:
        return sum((linea.monto for linea in self._lineas), Decimal("0.00"))

    def lineas_con_minutos_no_pagables(self) -> tuple[LineaCierre, ...]:
        return tuple(linea for linea in self._lineas if linea.tiene_minutos_no_pagables())

    def __repr__(self) -> str:
        return (
            f"CierreMensual(periodo={self._periodo.anio}-{self._periodo.mes:02d}, "
            f"lineas={len(self._lineas)}, total={self.total_a_pagar()})"
        )
