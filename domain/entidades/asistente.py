"""Asistente estudiantil: estado, categoría, disponibilidad declarada y topes semanales."""

from __future__ import annotations

from datetime import datetime, time, timedelta
from enum import Enum
from typing import Iterable

from domain.entidades._validacion import exigir_identificador, exigir_texto
from domain.excepciones import AsistenteInactivo, BloqueNoDeclarado, SinTopeVigente
from domain.objetos_de_valor import (
    BloqueDisponibilidad,
    FranjaHoraria,
    Semana,
    Semestre,
    TopeSemanalVigente,
)
from domain.objetos_de_valor.division_por_dia import dividir_por_dia

# ``BloqueDisponibilidad`` no puede terminar a las 24:00. Por convención, un bloque
# que termina a las 23:59 significa «disponible hasta el fin del día» y cubre un
# tramo de turno que termina exactamente a la medianoche siguiente.
FIN_DEL_DIA = time(23, 59)


class Categoria(Enum):
    """Las dos categorías de asistente; cada una tiene su tarifa por hora."""

    A = "A"
    B = "B"


class EstadoAsistente(Enum):
    """Estados del asistente admitido (enunciado: puede renunciar o ser dado de baja)."""

    ACTIVO = "activo"
    RENUNCIO = "renuncio"
    DADO_DE_BAJA = "dado_de_baja"


class Asistente:
    """Asistente admitido; queda activo mientras dure su semestre."""

    __slots__ = (
        "_id",
        "_nombre",
        "_categoria",
        "_estado",
        "_semestre",
        "_disponibilidad",
        "_topes",
    )

    def __init__(
        self,
        id: str,
        nombre: str,
        categoria: Categoria,
        semestre: Semestre,
        disponibilidad: Iterable[BloqueDisponibilidad],
        topes: Iterable[TopeSemanalVigente],
        estado: EstadoAsistente = EstadoAsistente.ACTIVO,
    ) -> None:
        self._id = exigir_identificador(id, "El identificador del asistente")
        self._nombre = exigir_texto(nombre, "El nombre del asistente")
        if not isinstance(categoria, Categoria):
            raise ValueError("La categoría del asistente debe ser una Categoria.")
        if not isinstance(semestre, Semestre):
            raise ValueError("El asistente requiere el semestre en que está admitido.")
        if not isinstance(estado, EstadoAsistente):
            raise ValueError("El estado del asistente debe ser un EstadoAsistente.")
        bloques = tuple(disponibilidad)
        if not all(isinstance(bloque, BloqueDisponibilidad) for bloque in bloques):
            raise ValueError("La disponibilidad debe contener solo BloqueDisponibilidad.")
        versiones = tuple(topes)
        if not versiones:
            raise ValueError("El asistente requiere al menos un tope semanal registrado.")
        if not all(isinstance(tope, TopeSemanalVigente) for tope in versiones):
            raise ValueError("Los topes deben ser TopeSemanalVigente.")

        self._categoria = categoria
        self._semestre = semestre
        self._estado = estado
        self._disponibilidad = bloques
        self._topes = versiones

    # -- Lectura -----------------------------------------------------------

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def categoria(self) -> Categoria:
        return self._categoria

    @property
    def estado(self) -> EstadoAsistente:
        return self._estado

    @property
    def semestre(self) -> Semestre:
        return self._semestre

    @property
    def disponibilidad(self) -> tuple[BloqueDisponibilidad, ...]:
        return self._disponibilidad

    @property
    def topes(self) -> tuple[TopeSemanalVigente, ...]:
        return self._topes

    # -- Estado ------------------------------------------------------------

    def esta_activo(self) -> bool:
        return self._estado is EstadoAsistente.ACTIVO

    def esta_activo_durante(self, franja: FranjaHoraria) -> bool:
        """Activo y con la franja completa dentro de su semestre."""
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("La actividad solo se comprueba contra una franja.")
        ultimo_minuto = franja.fin - timedelta(minutes=1)
        return (
            self.esta_activo()
            and self._semestre.contiene_fecha(franja.inicio.date())
            and self._semestre.contiene_fecha(ultimo_minuto.date())
        )

    # -- Disponibilidad ----------------------------------------------------

    def tiene_disponible(self, franja: FranjaHoraria) -> bool:
        """Cada tramo diario de la franja cabe en algún bloque declarado."""
        if not isinstance(franja, FranjaHoraria):
            raise ValueError("La disponibilidad solo se comprueba contra una franja.")
        return all(
            any(self._bloque_cubre(bloque, tramo) for bloque in self._disponibilidad)
            for _, tramo in dividir_por_dia(franja)
        )

    def verificar_puede_recibir(
        self, franja: FranjaHoraria, aceptacion_expresa: bool = False
    ) -> None:
        """Lanza la regla incumplida si no se le puede asignar la franja."""
        if not isinstance(aceptacion_expresa, bool):
            raise ValueError("La aceptación expresa debe ser un valor booleano.")
        if not self.esta_activo():
            raise AsistenteInactivo(self._id, f"su estado es {self._estado.value}")
        if not self.esta_activo_durante(franja):
            raise AsistenteInactivo(
                self._id, f"la franja está fuera del semestre {self._semestre.identificador}"
            )
        if not aceptacion_expresa and not self.tiene_disponible(franja):
            raise BloqueNoDeclarado(self._id)

    # -- Tope semanal ------------------------------------------------------

    def tope_para(self, semana: Semana) -> TopeSemanalVigente:
        """Versión aplicable: mayor ``aplica_desde_semana`` <= semana; empate, registro más reciente."""
        if not isinstance(semana, Semana):
            raise ValueError("El tope se consulta para una semana.")
        aplicables = [tope for tope in self._topes if tope.aplica_a(semana)]
        if not aplicables:
            raise SinTopeVigente(self._id, semana)
        return max(aplicables, key=lambda tope: (tope.aplica_desde_semana, tope.registrado_en))

    def corregir_tope(self, tope: TopeSemanalVigente) -> None:
        """Registra una nueva versión del tope; las anteriores se conservan."""
        if not isinstance(tope, TopeSemanalVigente):
            raise ValueError("El tope corregido debe ser un TopeSemanalVigente.")
        self._topes = self._topes + (tope,)

    # -- Identidad ---------------------------------------------------------

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Asistente) and otro._id == self._id

    def __hash__(self) -> int:
        return hash((Asistente, self._id))

    def __repr__(self) -> str:
        return f"Asistente(id={self._id!r}, estado={self._estado.value!r})"

    @staticmethod
    def _bloque_cubre(bloque: BloqueDisponibilidad, tramo: FranjaHoraria) -> bool:
        if _termina_a_medianoche(tramo):
            return (
                bloque.dia_semana == tramo.inicio.weekday()
                and bloque.hora_fin == FIN_DEL_DIA
                and bloque.hora_inicio <= tramo.inicio.time()
            )
        return bloque.contiene(tramo)


def _termina_a_medianoche(tramo: FranjaHoraria) -> bool:
    fin_local: datetime = tramo.fin.astimezone(tramo.inicio.tzinfo)
    return fin_local.time() == time.min and fin_local.date() == tramo.inicio.date() + timedelta(
        days=1
    )
