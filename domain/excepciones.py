"""Excepciones de reglas de negocio del dominio.

Los datos mal formados (tipos, valores vacíos, franjas invertidas) se rechazan
con ``ValueError`` en los constructores, igual que en los objetos de valor. Las
excepciones de este módulo representan reglas de negocio que impiden una
operación válida en su forma.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date, datetime

    from domain.objetos_de_valor import PeriodoMensual, Semana


class ErrorDeDominio(Exception):
    """Base de todas las reglas de negocio incumplidas."""


class AsistenteInactivo(ErrorDeDominio):
    """El asistente no está activo para la franja solicitada."""

    def __init__(self, asistente_id: str, motivo: str) -> None:
        self.asistente_id = asistente_id
        self.motivo = motivo
        super().__init__(f"El asistente {asistente_id} no está activo: {motivo}.")


class BloqueNoDeclarado(ErrorDeDominio):
    """La franja no está en la disponibilidad declarada y no hay aceptación expresa."""

    def __init__(self, asistente_id: str) -> None:
        self.asistente_id = asistente_id
        super().__init__(
            f"La franja no está en la disponibilidad declarada del asistente {asistente_id} "
            "y el asistente no la aceptó expresamente."
        )


class SinTopeVigente(ErrorDeDominio):
    """El asistente no tiene un tope semanal que aplique a la semana consultada."""

    def __init__(self, asistente_id: str, semana: Semana) -> None:
        self.asistente_id = asistente_id
        self.semana = semana
        super().__init__(
            f"El asistente {asistente_id} no tiene tope semanal vigente para la semana "
            f"del {semana.fecha_inicio.isoformat()}."
        )


class TraslapeDeTurnos(ErrorDeDominio):
    """El turno se traslapa con otros turnos del mismo asistente."""

    def __init__(self, asistente_id: str, turnos_en_conflicto: tuple[str, ...]) -> None:
        self.asistente_id = asistente_id
        self.turnos_en_conflicto = turnos_en_conflicto
        super().__init__(
            f"El turno se traslapa con turnos del asistente {asistente_id}: "
            f"{', '.join(turnos_en_conflicto)}."
        )


class TopeSemanalExcedido(ErrorDeDominio):
    """La asignación haría superar el tope semanal en alguna semana."""

    def __init__(
        self, asistente_id: str, semana: Semana, minutos_totales: int, minutos_tope: int
    ) -> None:
        self.asistente_id = asistente_id
        self.semana = semana
        self.minutos_totales = minutos_totales
        self.minutos_tope = minutos_tope
        super().__init__(
            f"El asistente {asistente_id} acumularía {minutos_totales} minutos en la semana "
            f"del {semana.fecha_inicio.isoformat()}, por encima de su tope de "
            f"{minutos_tope} minutos."
        )


class MaquinaFueraDeServicio(ErrorDeDominio):
    """La máquina no está en servicio."""

    def __init__(self, maquina_id: str) -> None:
        self.maquina_id = maquina_id
        super().__init__(f"La máquina {maquina_id} está fuera de servicio.")


class MarcajeIncompleto(ErrorDeDominio):
    """El marcaje tiene entrada pero no salida."""

    def __init__(self, marcaje_id: str) -> None:
        self.marcaje_id = marcaje_id
        super().__init__(f"El marcaje {marcaje_id} tiene entrada sin salida.")


# -- Reservar máquina (contrato 2) ---------------------------------------------


class FranjaEnElPasado(ErrorDeDominio):
    """La franja de la reserva ya empezó (E2)."""

    def __init__(self, inicio: datetime, ahora: datetime) -> None:
        self.inicio = inicio
        self.ahora = ahora
        super().__init__(
            f"La franja que empieza {inicio.isoformat()} ya empezó o está en el pasado; "
            "elija una hora posterior a la actual."
        )


class DuracionMaximaExcedida(ErrorDeDominio):
    """La reserva dura más de lo permitido (E3)."""

    def __init__(self, minutos: int, maximo: int) -> None:
        self.minutos = minutos
        self.maximo = maximo
        super().__init__(
            f"La reserva dura {minutos} minutos; el máximo permitido es {maximo} minutos."
        )


class LaboratorioCerrado(ErrorDeDominio):
    """Ningún turno de asistente cubre toda la franja (E6)."""

    def __init__(self, laboratorio_id: str) -> None:
        self.laboratorio_id = laboratorio_id
        super().__init__(
            f"El laboratorio {laboratorio_id} no estará abierto durante toda la franja: "
            "no hay turnos de asistente que la cubran."
        )


class ReservaActivaExistente(ErrorDeDominio):
    """El estudiante ya tiene otra reserva vigente (E7)."""

    def __init__(self, estudiante_id: str, reserva_id: str) -> None:
        self.estudiante_id = estudiante_id
        self.reserva_id = reserva_id
        super().__init__(
            f"El estudiante {estudiante_id} ya tiene la reserva vigente {reserva_id}; "
            "solo se permite una reserva activa a la vez."
        )


class HorasSemanalesExcedidas(ErrorDeDominio):
    """El estudiante superaría las horas reservadas permitidas en una semana (E8)."""

    def __init__(self, estudiante_id: str, semana: Semana, minutos_totales: int, maximo: int) -> None:
        self.estudiante_id = estudiante_id
        self.semana = semana
        self.minutos_totales = minutos_totales
        self.maximo = maximo
        super().__init__(
            f"El estudiante {estudiante_id} acumularía {minutos_totales} minutos reservados en la "
            f"semana del {semana.fecha_inicio.isoformat()}; el máximo es {maximo} minutos."
        )


class MaquinaOcupada(ErrorDeDominio):
    """La máquina ya tiene otra reserva vigente traslapada (E9)."""

    def __init__(self, maquina_id: str, reservas_en_conflicto: tuple[str, ...]) -> None:
        self.maquina_id = maquina_id
        self.reservas_en_conflicto = reservas_en_conflicto
        super().__init__(
            f"La máquina {maquina_id} ya está reservada en esa franja "
            f"({', '.join(reservas_en_conflicto)})."
        )


class PeriodoNoTerminado(ErrorDeDominio):
    """Se intenta cerrar un mes que todavía no terminó (contrato 3, E1)."""

    def __init__(self, periodo: PeriodoMensual) -> None:
        self.periodo = periodo
        super().__init__(
            f"El mes {periodo.anio}-{periodo.mes:02d} todavía no termina; se cierra a partir "
            "del primer día del mes siguiente."
        )


class MarcajesIncompletos(ErrorDeDominio):
    """Hay entradas sin salida; el cierre se bloquea (contrato 3, E3)."""

    def __init__(self, asistentes: tuple[str, ...], marcajes: tuple[str, ...]) -> None:
        self.asistentes = asistentes
        self.marcajes = marcajes
        super().__init__(
            "No se puede cerrar el mes: hay marcajes con entrada sin salida de los asistentes "
            f"{', '.join(asistentes)}. Corrija esos marcajes y vuelva a intentarlo."
        )


class SinTarifaVigente(ErrorDeDominio):
    """No hay tarifas registradas para una fecha con minutos trabajados (contrato 3, E5)."""

    def __init__(self, fecha: date) -> None:
        self.fecha = fecha
        super().__init__(
            f"No hay tarifas vigentes para el {fecha.isoformat()}; registre la configuración "
            "de tarifas antes de cerrar el mes."
        )


class PresentacionFueraDeTiempo(ErrorDeDominio):
    """El estudiante intenta presentarse antes del inicio o después de la tolerancia."""

    def __init__(self, reserva_id: str) -> None:
        self.reserva_id = reserva_id
        super().__init__(
            f"La reserva {reserva_id} solo admite presentarse desde su inicio y durante "
            "los primeros 15 minutos."
        )
