"""Caso de uso «asignar turno» (contrato 1 de ``docs/contratos.md``)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from application.casos_de_uso._comun import construir_franja, semanas_completas
from application.errores import AsistenteNoEncontrado, LaboratorioNoEncontrado
from domain.entidades.turno import Turno
from domain.puertos.asignacion_turnos import RepositorioTurnos
from domain.puertos.comunes import RepositorioAsistentes, RepositorioLaboratorios
from domain.servicios.asignacion_turnos import ServicioAsignacionTurnos


@dataclass(frozen=True, slots=True)
class SolicitudAsignarTurno:
    laboratorio_id: str
    asistente_id: str
    inicio: datetime
    fin: datetime
    aceptacion_expresa: bool = False


@dataclass(frozen=True, slots=True)
class TurnoAsignado:
    turno_id: str
    laboratorio_id: str
    asistente_id: str
    inicio: datetime
    fin: datetime
    aceptado_fuera_de_disponibilidad: bool


class AsignarTurno:
    """Coordina la asignación; las reglas viven en el dominio."""

    def __init__(
        self,
        asistentes: RepositorioAsistentes,
        laboratorios: RepositorioLaboratorios,
        turnos: RepositorioTurnos,
        servicio: ServicioAsignacionTurnos | None = None,
    ) -> None:
        self._asistentes = asistentes
        self._laboratorios = laboratorios
        self._turnos = turnos
        self._servicio = servicio or ServicioAsignacionTurnos()

    def ejecutar(self, solicitud: SolicitudAsignarTurno) -> TurnoAsignado:
        # Pasos 1-2: franja [inicio, fin) en la zona del sistema (E1).
        franja = construir_franja(solicitud.inicio, solicitud.fin)

        # Paso 3: laboratorio (E2).
        if self._laboratorios.obtener(solicitud.laboratorio_id) is None:
            raise LaboratorioNoEncontrado(solicitud.laboratorio_id)

        # Paso 4: asistente (E3).
        asistente = self._asistentes.obtener(solicitud.asistente_id)
        if asistente is None:
            raise AsistenteNoEncontrado(solicitud.asistente_id)

        # Pasos 5-6: activo, dentro del semestre y disponibilidad declarada (E4, E5, E6).
        asistente.verificar_puede_recibir(franja, solicitud.aceptacion_expresa)
        fuera_de_disponibilidad = not asistente.tiene_disponible(franja)

        # Paso 7: turnos del asistente en todas las semanas que toca la franja.
        existentes = self._turnos.turnos_de_asistente_en(
            asistente.id, semanas_completas(franja)
        )

        # Paso 8: el turno nuevo, con exactamente un responsable.
        turno = Turno(
            self._turnos.siguiente_identificador(),
            solicitud.laboratorio_id,
            asistente.id,
            franja,
            aceptado_fuera_de_disponibilidad=fuera_de_disponibilidad,
        )

        # Pasos 9-10: traslapes globales y tope de cada semana (E7, E8, E9).
        self._servicio.validar(asistente, turno, existentes)

        # Paso 11: persistir solo después de todas las validaciones.
        self._turnos.guardar(turno)
        return TurnoAsignado(
            turno_id=turno.id,
            laboratorio_id=turno.laboratorio_id,
            asistente_id=turno.asistente_id,
            inicio=franja.inicio,
            fin=franja.fin,
            aceptado_fuera_de_disponibilidad=turno.aceptado_fuera_de_disponibilidad,
        )
