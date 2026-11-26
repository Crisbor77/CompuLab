"""Validaciones comunes de los constructores de entidades."""


def exigir_identificador(valor: object, descripcion: str) -> str:
    """Devuelve el identificador si es un texto no vacío; si no, lanza ``ValueError``."""
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{descripcion} debe ser un texto no vacío.")
    return valor


def exigir_texto(valor: object, descripcion: str) -> str:
    """Igual que ``exigir_identificador``, para atributos descriptivos."""
    return exigir_identificador(valor, descripcion)
