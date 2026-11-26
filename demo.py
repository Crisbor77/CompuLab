"""Demostración ejecutable de CompuLab: raíz de composición con adaptadores en memoria.

Ejecuta los tres casos de uso sobre los mismos repositorios, de modo que cada
caso usa lo que produjo el anterior: los turnos asignados abren el laboratorio
para las reservas, y los marcajes de esos turnos alimentan el cierre de
noviembre de 2026. No usa red, PostgreSQL ni credenciales; el reloj es falso
para que el resultado sea reproducible. Uso: ``python demo.py``.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from application.casos_de_uso.asignar_turno import AsignarTurno, SolicitudAsignarTurno
from application.casos_de_uso.cerrar_mes import CerrarMes
from application.casos_de_uso.reservar_maquina import ReservarMaquina, SolicitudReservarMaquina
from domain.entidades.asistente import Asistente, Categoria
from domain.entidades.laboratorio import Laboratorio
from domain.entidades.maquina import EstadoMaquina, Maquina
from domain.entidades.marcaje import Marcaje
from domain.excepciones import LaboratorioCerrado, ReservaActivaExistente, TraslapeDeTurnos
from domain.objetos_de_valor import (
    BloqueDisponibilidad,
    FranjaHoraria,
    PeriodoMensual,
    Semana,
    Semestre,
    TopeSemanalVigente,
)
from domain.objetos_de_valor.tarifas_vigentes import TarifasVigentes
from domain.zona_horaria import NOMBRE_ZONA_HORARIA
from infrastructure.adaptadores.en_memoria.apertura import ConsultaAperturaEnMemoria
from infrastructure.adaptadores.en_memoria.asistentes import RepositorioAsistentesEnMemoria
from infrastructure.adaptadores.en_memoria.cierres import (
    GeneradorArchivoBecasEnMemoria,
    RepositorioCierresEnMemoria,
)
from infrastructure.adaptadores.en_memoria.laboratorios import RepositorioLaboratoriosEnMemoria
from infrastructure.adaptadores.en_memoria.maquinas import RepositorioMaquinasEnMemoria
from infrastructure.adaptadores.en_memoria.marcajes import RepositorioMarcajesEnMemoria
from infrastructure.adaptadores.en_memoria.notificador import NotificadorEnMemoria
from infrastructure.adaptadores.en_memoria.reloj import RelojFalso
from infrastructure.adaptadores.en_memoria.reservas import RepositorioReservasEnMemoria
from infrastructure.adaptadores.en_memoria.tarifas import ConfiguracionTarifasEnMemoria
from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnosEnMemoria

CR = ZoneInfo(NOMBRE_ZONA_HORARIA)
NOVIEMBRE = PeriodoMensual(2026, 11)
COORDINADOR_SOPORTE = "COORD-SOPORTE"
DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def hora(dia: int, hh: int, mm: int = 0, mes: int = 11) -> datetime:
    return datetime(2026, mes, dia, hh, mm, tzinfo=CR)


def titulo(texto: str) -> None:
    print(f"\n{'=' * 72}\n{texto}\n{'=' * 72}")


class Sistema:
    """Adaptadores en memoria compartidos y casos de uso ya conectados."""

    def __init__(self) -> None:
        self.reloj = RelojFalso(hora(2, 7))
        self.asistentes = RepositorioAsistentesEnMemoria(_asistentes())
        self.laboratorios = RepositorioLaboratoriosEnMemoria(
            [
                Laboratorio("LAB-1", "Laboratorio 1", "Cartago"),
                Laboratorio("LAB-SJ", "Laboratorio San José", "San José"),
            ]
        )
        self.maquinas = RepositorioMaquinasEnMemoria(
            [Maquina(f"PC-0{n}", "LAB-1") for n in range(1, 4)]
            + [Maquina("PC-04", "LAB-1", EstadoMaquina.FUERA_DE_SERVICIO)]
        )
        self.turnos = RepositorioTurnosEnMemoria()
        self.reservas = RepositorioReservasEnMemoria()
        self.marcajes = RepositorioMarcajesEnMemoria()
        self.tarifas = ConfiguracionTarifasEnMemoria(
            [
                TarifasVigentes(
                    date(2026, 7, 1),
                    hora(1, 9, mes=7),
                    {Categoria.A: Decimal("1500.00"), Categoria.B: Decimal("1800.00")},
                    Decimal("0.25"),
                )
            ]
        )
        self.cierres = RepositorioCierresEnMemoria()
        self.generador = GeneradorArchivoBecasEnMemoria()
        self.notificador = NotificadorEnMemoria()

        self.asignar_turno = AsignarTurno(self.asistentes, self.laboratorios, self.turnos)
        self.reservar_maquina = ReservarMaquina(
            self.maquinas,
            self.reservas,
            ConsultaAperturaEnMemoria(self.laboratorios, self.turnos),
            self.reloj,
        )
        self.cerrar_mes = CerrarMes(
            self.marcajes,
            self.asistentes,
            self.turnos,
            self.tarifas,
            self.cierres,
            self.generador,
            self.notificador,
            self.reloj,
            COORDINADOR_SOPORTE,
        )


def _asistentes() -> list[Asistente]:
    semestre = Semestre("2026-2", date(2026, 7, 1), date(2026, 11, 30))
    registro = hora(1, 9, mes=7)
    desde = Semana(date(2026, 7, 6))
    ana = Asistente(
        "A-1", "Ana Rodríguez", Categoria.A, semestre,
        [BloqueDisponibilidad(dia, time(7, 0), time(13, 0)) for dia in (0, 2, 5)],
        [TopeSemanalVigente(12 * 60, desde, registro)],
    )
    bruno = Asistente(
        "A-2", "Bruno Mora", Categoria.B, semestre,
        [BloqueDisponibilidad(dia, time(12, 0), time(23, 59)) for dia in (0, 1, 3)],
        [TopeSemanalVigente(8 * 60, desde, registro)],
    )
    return [ana, bruno]


def demostrar_asignar_turno(sistema: Sistema) -> list[str]:
    titulo("1. Asignar turno: horario de noviembre de 2026 (LAB-1)")
    asignados: list[str] = []
    for semana in range(4):  # Semanas que empiezan los lunes 2, 9, 16 y 23.
        lunes = 2 + 7 * semana
        plan = [
            ("A-1", hora(lunes, 8), hora(lunes, 12)),  # Lunes de mañana.
            ("A-1", hora(lunes + 2, 8), hora(lunes + 2, 12)),  # Miércoles de mañana.
            ("A-1", hora(lunes + 5, 8), hora(lunes + 5, 12)),  # Sábado: lleva recargo.
            ("A-2", hora(lunes, 12), hora(lunes, 16)),  # Lunes de tarde, contiguo al de Ana.
            ("A-2", hora(lunes + 1, 18), hora(lunes + 1, 22)),  # Martes desde las 18:00.
        ]
        for asistente_id, inicio, fin in plan:
            resultado = sistema.asignar_turno.ejecutar(
                SolicitudAsignarTurno("LAB-1", asistente_id, inicio, fin)
            )
            asignados.append(resultado.turno_id)
    print(f"Turnos asignados: {len(asignados)} ({asignados[0]} a {asignados[-1]}).")
    lunes_2 = FranjaHoraria(hora(2, 0), hora(3, 0))
    for turno in sistema.turnos.turnos_de_laboratorio_en("LAB-1", lunes_2):
        inicio = turno.franja.inicio
        print(f"  {turno.id}: {turno.asistente_id} {DIAS[inicio.weekday()]} "
              f"{inicio:%d/%m %H:%M}-{turno.franja.fin:%H:%M}")

    print("\nRegla aplicada: Ana no puede quedar en dos laboratorios a la vez.")
    try:
        sistema.asignar_turno.ejecutar(
            SolicitudAsignarTurno("LAB-SJ", "A-1", hora(2, 10), hora(2, 12))
        )
    except TraslapeDeTurnos as rechazo:
        print(f"  Rechazado: {rechazo}")
    return asignados


def demostrar_reservar_maquina(sistema: Sistema) -> None:
    titulo("2. Reservar máquina: lunes 2 de noviembre, 07:00")
    reserva = sistema.reservar_maquina.ejecutar(
        SolicitudReservarMaquina("E-100", "PC-01", hora(2, 9), hora(2, 11))
    )
    print(f"Reserva {reserva.reserva_id}: {reserva.estudiante_id} en {reserva.maquina_id} "
          f"({reserva.laboratorio_id}) de {reserva.inicio:%H:%M} a {reserva.fin:%H:%M}.")
    print(f"  Debe presentarse antes de las {reserva.presentarse_antes_de:%H:%M}; "
          "si no, la máquina se libera.")

    print("\nReglas aplicadas:")
    try:
        sistema.reservar_maquina.ejecutar(
            SolicitudReservarMaquina("E-100", "PC-02", hora(2, 13), hora(2, 14))
        )
    except ReservaActivaExistente as rechazo:
        print(f"  Rechazado: {rechazo}")
    try:
        sistema.reservar_maquina.ejecutar(
            SolicitudReservarMaquina("E-200", "PC-02", hora(2, 15), hora(2, 17))
        )
    except LaboratorioCerrado as rechazo:
        print(f"  Rechazado: {rechazo}")

    sistema.reloj.fijar(hora(2, 9, 15))
    liberada = sistema.reservar_maquina.ejecutar(
        SolicitudReservarMaquina("E-200", "PC-01", hora(2, 9, 30), hora(2, 11))
    )
    print(f"  09:15 sin presentarse: la PC-01 quedó libre y {liberada.estudiante_id} "
          f"la reservó ({liberada.reserva_id}).")


def registrar_marcajes(sistema: Sistema, turnos_asignados: list[str]) -> None:
    """Simula lo que los asistentes marcaron (el flujo de marcaje no se programa)."""
    for indice, turno_id in enumerate(turnos_asignados):
        turno = sistema.turnos.obtener(turno_id)
        entrada = turno.franja.inicio + timedelta(minutes=indice % 3)  # Llegadas reales.
        salida = turno.franja.fin
        if turno.asistente_id == "A-2" and turno.franja.inicio.date() == date(2026, 11, 10):
            salida += timedelta(hours=1)  # Bruno se quedó una hora más: supera su tope.
        sistema.marcajes.guardar(
            Marcaje(f"M-{indice + 1:03d}", turno.asistente_id, turno_id, entrada, salida)
        )


def demostrar_cerrar_mes(sistema: Sistema) -> None:
    titulo("3. Cerrar mes: noviembre de 2026 (1 de diciembre, 08:00)")
    sistema.reloj.fijar(hora(1, 8, mes=12))
    resultado = sistema.cerrar_mes.ejecutar(NOVIEMBRE)
    cierre = resultado.cierre
    print(f"{'Asistente':<10}{'Cat.':<6}{'Trab.':>8}{'Pagables':>10}{'No pag.':>9}"
          f"{'Recargo':>9}{'Monto':>14}")
    for linea in cierre.lineas:
        print(f"{linea.asistente_id:<10}{linea.categoria.value:<6}"
              f"{linea.minutos_trabajados:>8}{linea.minutos_pagables:>10}"
              f"{linea.minutos_no_pagables:>9}{linea.minutos_con_recargo:>9}"
              f"{linea.monto:>14,.2f}")
    print(f"Total a pagar: CRC {cierre.total_a_pagar():,.2f} "
          "(tiempos en minutos; recargo del 25 %).")
    for aviso in sistema.notificador.enviadas:
        print(f"  Aviso a {aviso.destinatario_id}: {aviso.mensaje}")

    print(f"\nArchivo {resultado.archivo.nombre} (formato provisional):")
    print(resultado.archivo.contenido, end="")

    otra_vez = sistema.cerrar_mes.ejecutar(NOVIEMBRE)
    print(f"\nSegunda solicitud: recuperado={otra_vez.recuperado}; el mes cerrado no se recalcula.")


def main() -> None:
    sistema = Sistema()
    turnos = demostrar_asignar_turno(sistema)
    demostrar_reservar_maquina(sistema)
    registrar_marcajes(sistema, turnos)
    demostrar_cerrar_mes(sistema)


if __name__ == "__main__":
    main()
