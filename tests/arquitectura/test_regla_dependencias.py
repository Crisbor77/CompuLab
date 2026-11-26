"""Función de aptitud A: las dependencias entre capas apuntan hacia adentro."""

from pathlib import Path

import pytest

from tests.arquitectura.funciones_aptitud import (
    formatear,
    verificar_dependencias_entre_capas,
)

RAIZ_REPOSITORIO = Path(__file__).resolve().parents[2]


def _escribir(raiz: Path, ruta: str, codigo: str) -> None:
    """Crea un archivo en la estructura temporal, con los __init__ necesarios."""
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    for carpeta in archivo.relative_to(raiz).parents:
        if carpeta != Path("."):
            (raiz / carpeta / "__init__.py").touch()
    archivo.write_text(codigo, encoding="utf-8")


def test_el_repositorio_real_respeta_la_regla_de_dependencia() -> None:
    violaciones = verificar_dependencias_entre_capas(RAIZ_REPOSITORIO)

    assert violaciones == [], "Dependencias prohibidas:\n" + formatear(violaciones)


def test_detecta_dominio_que_importa_infraestructura(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/entidades/turno.py",
        "from infrastructure.adaptadores.en_memoria.turnos import RepositorioTurnos\n",
    )

    violaciones = verificar_dependencias_entre_capas(tmp_path)

    assert len(violaciones) == 1
    violacion = violaciones[0]
    assert violacion.archivo == "domain/entidades/turno.py"
    assert violacion.linea == 1
    assert "infrastructure.adaptadores.en_memoria.turnos" in violacion.detalle
    assert "'domain'" in violacion.detalle


@pytest.mark.parametrize(
    ("ruta", "codigo", "capa_destino"),
    [
        ("domain/servicios/x.py", "import application.casos_de_uso\n", "application"),
        ("domain/puertos/x.py", "from presentation import vistas\n", "presentation"),
        ("domain/entidades/x.py", "from ...application import casos_de_uso\n", "application"),
        ("application/casos_de_uso/x.py", "import infrastructure\n", "infrastructure"),
        ("application/casos_de_uso/x.py", "from presentation.vistas import y\n", "presentation"),
    ],
)
def test_detecta_toda_dependencia_hacia_una_capa_externa(
    tmp_path: Path, ruta: str, codigo: str, capa_destino: str
) -> None:
    _escribir(tmp_path, ruta, codigo)

    violaciones = verificar_dependencias_entre_capas(tmp_path)

    assert [v.archivo for v in violaciones] == [ruta]
    assert f"capa externa '{capa_destino}'" in violaciones[0].detalle


def test_detecta_importacion_anidada_dentro_de_una_funcion(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/servicios/x.py",
        "def f():\n    import infrastructure.adaptadores\n",
    )

    violaciones = verificar_dependencias_entre_capas(tmp_path)

    assert [(v.archivo, v.linea) for v in violaciones] == [("domain/servicios/x.py", 2)]


def test_permite_dependencias_hacia_adentro(tmp_path: Path) -> None:
    _escribir(tmp_path, "domain/entidades/turno.py", "from ..objetos_de_valor import x\n")
    _escribir(tmp_path, "application/casos_de_uso/a.py", "from domain.entidades import turno\n")
    _escribir(
        tmp_path,
        "infrastructure/adaptadores/en_memoria/t.py",
        "from domain.puertos import p\nfrom application.casos_de_uso import a\n",
    )
    _escribir(tmp_path, "presentation/vista.py", "import application.casos_de_uso\n")

    assert verificar_dependencias_entre_capas(tmp_path) == []


def test_ignora_menciones_en_comentarios_cadenas_y_docstrings(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/entidades/turno.py",
        '"""Nunca escribir: import infrastructure."""\n'
        "# from application import casos_de_uso\n"
        "TEXTO = 'from presentation import vistas'\n",
    )

    assert verificar_dependencias_entre_capas(tmp_path) == []


def test_reporta_una_sola_violacion_por_sentencia(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/entidades/turno.py",
        "from infrastructure.adaptadores import a, b, c\n",
    )

    assert len(verificar_dependencias_entre_capas(tmp_path)) == 1
