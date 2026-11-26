"""Errores de aplicación: datos de entrada inválidos o recursos inexistentes.

Las reglas de negocio incumplidas se informan con las excepciones del dominio
(``domain/excepciones.py``). Ver los contratos en ``docs/contratos.md``.
"""


class ErrorDeAplicacion(Exception):
    """Base de los errores de los casos de uso."""


class FranjaInvalida(ErrorDeAplicacion):
    """La franja solicitada no es válida (E1 de los contratos)."""


class RecursoNoEncontrado(ErrorDeAplicacion):
    """Un identificador de la solicitud no corresponde a ningún registro."""

    def __init__(self, tipo: str, identificador: str) -> None:
        self.identificador = identificador
        super().__init__(f"No existe {tipo} con identificador {identificador!r}.")


class LaboratorioNoEncontrado(RecursoNoEncontrado):
    def __init__(self, laboratorio_id: str) -> None:
        super().__init__("un laboratorio", laboratorio_id)


class AsistenteNoEncontrado(RecursoNoEncontrado):
    def __init__(self, asistente_id: str) -> None:
        super().__init__("un asistente", asistente_id)


class MaquinaNoEncontrada(RecursoNoEncontrado):
    def __init__(self, maquina_id: str) -> None:
        super().__init__("una máquina", maquina_id)


class DatosInconsistentes(ErrorDeAplicacion):
    """Los datos guardados no permiten calcular el cierre (contrato 3, E4)."""


class FalloGeneracionArchivo(ErrorDeAplicacion):
    """El cierre quedó guardado, pero no se pudo generar el archivo (contrato 3, E6)."""

    def __init__(self, periodo: object, causa: Exception) -> None:
        self.periodo = periodo
        self.causa = causa
        super().__init__(
            f"El cierre de {periodo} quedó guardado, pero falló la generación del archivo: "
            f"{causa}. Vuelva a solicitar el cierre para generarlo sin recalcular."
        )
