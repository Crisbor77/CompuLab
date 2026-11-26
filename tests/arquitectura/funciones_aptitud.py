"""Funciones de aptitud arquitectónica de CompuLab (acuerdos v1.2, sección 4.11).

Cada verificador recibe la carpeta raíz de un proyecto con la estructura de
capas acordada y devuelve la lista de violaciones encontradas. Una lista vacía
significa que el código cumple la regla. El análisis usa el árbol sintáctico
(``ast``) de cada archivo, de modo que los comentarios, las cadenas y los
docstrings que solo mencionan un módulo no se cuentan como dependencias.

Limitación conocida: no se detectan importaciones dinámicas construidas con
cadenas (``importlib.import_module(...)`` o ``__import__(...)``).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

# ---------------------------------------------------------------------------
# Función de aptitud A: regla de dependencia entre capas.
# ---------------------------------------------------------------------------

# Anillos de la arquitectura hexagonal: un número mayor es una capa más externa.
# Una capa solo puede importar capas de su mismo anillo o de anillos internos.
# Entre ``infrastructure`` y ``presentation`` (mismo anillo) no se impone una
# regla adicional porque los acuerdos no la establecen.
ANILLOS_POR_CAPA: dict[str, int] = {
    "domain": 0,
    "application": 1,
    "infrastructure": 2,
    "presentation": 2,
}

# ---------------------------------------------------------------------------
# Función de aptitud B: aislamiento del dominio de efectos externos.
# ---------------------------------------------------------------------------

CAPA_DOMINIO = "domain"

# Módulos cuya importación implica acceso a red o a clientes HTTP.
MODULOS_DE_RED: frozenset[str] = frozenset(
    {
        "requests",
        "httpx",
        "aiohttp",
        "urllib3",
        "socket",
        "http.client",
        "urllib.request",
        "ftplib",
        "smtplib",
    }
)

# Módulos cuya importación implica acceso directo al sistema de archivos.
MODULOS_DE_ARCHIVOS: frozenset[str] = frozenset({"pathlib", "shutil", "tempfile"})

# Llamadas que abren archivos.
LLAMADAS_DE_ARCHIVOS: frozenset[str] = frozenset({"open", "io.open", "os.open"})

# Llamadas que consultan el reloj real. Construir fechas (``datetime(...)``),
# combinarlas o restarlas es inocuo y no se prohíbe.
LLAMADAS_DE_RELOJ: frozenset[str] = frozenset(
    {
        "datetime.datetime.now",
        "datetime.datetime.utcnow",
        "datetime.datetime.today",
        "datetime.date.today",
        "time.time",
        "time.time_ns",
        "time.monotonic",
        "time.perf_counter",
    }
)


@dataclass(frozen=True, slots=True)
class Violacion:
    """Infracción detectada por una función de aptitud."""

    archivo: str
    linea: int
    regla: str
    detalle: str

    def __str__(self) -> str:
        return f"{self.archivo}:{self.linea}: [{self.regla}] {self.detalle}"


def verificar_dependencias_entre_capas(raiz: Path) -> list[Violacion]:
    """Detecta importaciones desde una capa interna hacia una más externa."""
    raiz = Path(raiz)
    violaciones: list[Violacion] = []
    for capa_origen in ANILLOS_POR_CAPA:
        for archivo, arbol in _archivos_de_capa(raiz, capa_origen):
            modulo_actual = _nombre_de_modulo(raiz, archivo)
            reportados: set[int] = set()  # Una violación por sentencia import.
            for nodo, importado in _modulos_importados(arbol, modulo_actual):
                capa_destino = importado.split(".")[0]
                if capa_destino not in ANILLOS_POR_CAPA or id(nodo) in reportados:
                    continue
                if ANILLOS_POR_CAPA[capa_destino] > ANILLOS_POR_CAPA[capa_origen]:
                    reportados.add(id(nodo))
                    violaciones.append(
                        Violacion(
                            archivo=_relativo(raiz, archivo),
                            linea=nodo.lineno,
                            regla="dependencia-entre-capas",
                            detalle=(
                                f"la capa '{capa_origen}' importa '{importado}' "
                                f"de la capa externa '{capa_destino}'"
                            ),
                        )
                    )
    return violaciones


def verificar_aislamiento_del_dominio(raiz: Path) -> list[Violacion]:
    """Detecta uso directo de red, archivos o reloj real dentro de ``domain``."""
    raiz = Path(raiz)
    violaciones: list[Violacion] = []
    for archivo, arbol in _archivos_de_capa(raiz, CAPA_DOMINIO):
        modulo_actual = _nombre_de_modulo(raiz, archivo)
        ruta = _relativo(raiz, archivo)

        reportados: set[int] = set()  # Una violación por sentencia import.
        for nodo, importado in _modulos_importados(arbol, modulo_actual):
            if id(nodo) in reportados:
                continue
            if _pertenece_a(importado, MODULOS_DE_RED) or _pertenece_a(
                importado, MODULOS_DE_ARCHIVOS
            ):
                reportados.add(id(nodo))
            if _pertenece_a(importado, MODULOS_DE_RED):
                violaciones.append(
                    Violacion(ruta, nodo.lineno, "acceso-a-red", f"importa '{importado}'")
                )
            elif _pertenece_a(importado, MODULOS_DE_ARCHIVOS):
                violaciones.append(
                    Violacion(ruta, nodo.lineno, "acceso-a-archivos", f"importa '{importado}'")
                )

        alias = _alias_de_importacion(arbol)
        for nodo in ast.walk(arbol):
            if not isinstance(nodo, ast.Call):
                continue
            llamada = _nombre_calificado(nodo.func, alias)
            if llamada in LLAMADAS_DE_ARCHIVOS:
                violaciones.append(
                    Violacion(ruta, nodo.lineno, "acceso-a-archivos", f"llama a '{llamada}()'")
                )
            elif llamada in LLAMADAS_DE_RELOJ:
                violaciones.append(
                    Violacion(ruta, nodo.lineno, "reloj-real", f"llama a '{llamada}()'")
                )
    return violaciones


def formatear(violaciones: list[Violacion]) -> str:
    """Texto legible para los mensajes de falla de pytest."""
    return "\n".join(str(violacion) for violacion in violaciones)


# ---------------------------------------------------------------------------
# Utilidades internas.
# ---------------------------------------------------------------------------


def _archivos_de_capa(raiz: Path, capa: str) -> Iterator[tuple[Path, ast.Module]]:
    carpeta = raiz / capa
    if not carpeta.is_dir():
        return
    for archivo in sorted(carpeta.rglob("*.py")):
        if "__pycache__" in archivo.parts:
            continue
        codigo = archivo.read_text(encoding="utf-8")
        yield archivo, ast.parse(codigo, filename=str(archivo))


def _nombre_de_modulo(raiz: Path, archivo: Path) -> tuple[str, bool]:
    """Nombre punteado del módulo e indicador de si es un ``__init__``."""
    partes = list(archivo.relative_to(raiz).with_suffix("").parts)
    es_paquete = partes[-1] == "__init__"
    if es_paquete:
        partes.pop()
    return ".".join(partes), es_paquete


def _modulos_importados(
    arbol: ast.Module, modulo_actual: tuple[str, bool]
) -> Iterator[tuple[ast.stmt, str]]:
    """Recorre las importaciones y las devuelve con nombre absoluto."""
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for nombre in nodo.names:
                yield nodo, nombre.name
        elif isinstance(nodo, ast.ImportFrom):
            base = _resolver_base(nodo, modulo_actual)
            if base is None:
                continue
            if base:
                yield nodo, base
            # ``from paquete import submodulo`` también depende de ``paquete.submodulo``.
            for nombre in nodo.names:
                if nombre.name != "*":
                    yield nodo, f"{base}.{nombre.name}" if base else nombre.name


def _resolver_base(nodo: ast.ImportFrom, modulo_actual: tuple[str, bool]) -> str | None:
    if nodo.level == 0:
        return nodo.module or ""
    nombre, es_paquete = modulo_actual
    partes = nombre.split(".") if nombre else []
    paquete = partes if es_paquete else partes[:-1]
    subir = nodo.level - 1
    if subir > len(paquete):
        return None  # Importación relativa más allá del nivel superior.
    base = paquete[: len(paquete) - subir]
    if nodo.module:
        base = base + nodo.module.split(".")
    return ".".join(base)


def _alias_de_importacion(arbol: ast.Module) -> dict[str, str]:
    """Relaciona cada nombre local importado con su nombre calificado."""
    alias: dict[str, str] = {}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for nombre in nodo.names:
                if nombre.asname:
                    alias[nombre.asname] = nombre.name
                else:
                    raiz_modulo = nombre.name.split(".")[0]
                    alias[raiz_modulo] = raiz_modulo
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
            for nombre in nodo.names:
                if nombre.name != "*":
                    alias[nombre.asname or nombre.name] = f"{nodo.module}.{nombre.name}"
    return alias


def _nombre_calificado(funcion: ast.expr, alias: dict[str, str]) -> str | None:
    """Convierte ``dt.now`` en ``datetime.datetime.now`` según los alias."""
    partes: list[str] = []
    actual = funcion
    while isinstance(actual, ast.Attribute):
        partes.append(actual.attr)
        actual = actual.value
    if not isinstance(actual, ast.Name):
        return None
    primero = alias.get(actual.id, actual.id)
    return ".".join([primero, *reversed(partes)])


def _pertenece_a(modulo: str, prohibidos: frozenset[str]) -> bool:
    return any(modulo == p or modulo.startswith(p + ".") for p in prohibidos)


def _relativo(raiz: Path, archivo: Path) -> str:
    return archivo.relative_to(raiz).as_posix()
