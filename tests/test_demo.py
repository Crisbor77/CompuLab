"""Prueba de humo de la integración: ``demo.py`` ejecuta los tres casos de uso juntos."""

from decimal import Decimal

import demo
from domain.objetos_de_valor import PeriodoMensual


def test_la_demo_ejecuta_los_tres_casos_de_uso_integrados(capsys) -> None:
    demo.main()

    salida = capsys.readouterr().out
    assert "Turnos asignados: 20" in salida
    assert "Reserva R-0001" in salida
    assert "becas_2026-11_PROVISIONAL.csv" in salida
    assert "recuperado=True" in salida


def test_los_casos_comparten_los_mismos_adaptadores() -> None:
    sistema = demo.Sistema()
    turnos = demo.demostrar_asignar_turno(sistema)
    demo.demostrar_reservar_maquina(sistema)  # Usa los turnos recién asignados para abrir LAB-1.
    demo.registrar_marcajes(sistema, turnos)
    demo.demostrar_cerrar_mes(sistema)

    cierre = sistema.cierres.obtener(PeriodoMensual(2026, 11))
    assert [linea.asistente_id for linea in cierre.lineas] == ["A-1", "A-2"]
    assert cierre.linea_de("A-2").minutos_no_pagables > 0
    assert cierre.total_a_pagar() > Decimal("0")
    assert sistema.reservas.obtener("R-0001").maquina_id == "PC-01"
