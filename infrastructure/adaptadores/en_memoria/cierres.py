"""Adaptadores en memoria del caso de uso «cerrar mes»."""

from __future__ import annotations

from typing import Iterable

from domain.entidades.cierre_mensual import CierreMensual
from domain.objetos_de_valor import PeriodoMensual
from domain.puertos.cierre_mensual import ArchivoBecas


class RepositorioCierresEnMemoria:
    """Implementa ``RepositorioCierres``. Como una restricción única en la base de datos,
    no permite guardar dos cierres del mismo periodo: un mes cerrado no se corrige."""

    def __init__(self, cierres: Iterable[CierreMensual] = ()) -> None:
        self._cierres: dict[PeriodoMensual, CierreMensual] = {}
        for cierre in cierres:
            self.guardar(cierre)

    def obtener(self, periodo: PeriodoMensual) -> CierreMensual | None:
        return self._cierres.get(periodo)

    def guardar(self, cierre: CierreMensual) -> None:
        if not isinstance(cierre, CierreMensual):
            raise ValueError("Solo se guardan objetos CierreMensual.")
        if cierre.periodo in self._cierres:
            raise ValueError("El periodo ya está cerrado y no se puede reemplazar.")
        self._cierres[cierre.periodo] = cierre


class GeneradorArchivoBecasEnMemoria:
    """Implementa ``GeneradorArchivoBecas`` con un CSV **provisional** en memoria.

    El formato institucional no está definido (supuesto 3 de los acuerdos: Becas
    y Planilla son el mismo destino). Este formato no se declara como el oficial:
    el nombre del archivo lo indica. No escribe en disco.
    """

    ENCABEZADO = (
        "asistente_id,categoria,minutos_trabajados,minutos_pagables,"
        "minutos_no_pagables,minutos_con_recargo,monto"
    )

    def __init__(self) -> None:
        self._generados: list[ArchivoBecas] = []

    def generar(self, cierre: CierreMensual) -> ArchivoBecas:
        filas = [self.ENCABEZADO]
        for linea in cierre.lineas:
            filas.append(
                ",".join(
                    [
                        linea.asistente_id,
                        linea.categoria.value,
                        str(linea.minutos_trabajados),
                        str(linea.minutos_pagables),
                        str(linea.minutos_no_pagables),
                        str(linea.minutos_con_recargo),
                        f"{linea.monto:.2f}",
                    ]
                )
            )
        periodo = cierre.periodo
        archivo = ArchivoBecas(
            nombre=f"becas_{periodo.anio}-{periodo.mes:02d}_PROVISIONAL.csv",
            contenido="\n".join(filas) + "\n",
        )
        self._generados.append(archivo)
        return archivo

    @property
    def generados(self) -> tuple[ArchivoBecas, ...]:
        return tuple(self._generados)
