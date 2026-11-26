"""Función de aptitud B: el dominio no usa red, archivos ni reloj real."""

from pathlib import Path

import pytest

from tests.arquitectura.funciones_aptitud import (
    formatear,
    verificar_aislamiento_del_dominio,
)

RAIZ_REPOSITORIO = Path(__file__).resolve().parents[2]


def _escribir(raiz: Path, ruta: str, codigo: str) -> None:
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(codigo, encoding="utf-8")


def test_el_dominio_real_no_usa_red_archivos_ni_reloj() -> None:
    violaciones = verificar_aislamiento_del_dominio(RAIZ_REPOSITORIO)

    assert violaciones == [], "Efectos externos en el dominio:\n" + formatear(violaciones)


@pytest.mark.parametrize(
    ("codigo", "regla", "patron"),
    [
        ("import requests\n", "acceso-a-red", "requests"),
        ("from http import client\n", "acceso-a-red", "http.client"),
        ("import urllib.request\n", "acceso-a-red", "urllib.request"),
        ("import socket\n", "acceso-a-red", "socket"),
        ("datos = open('tarifas.csv').read()\n", "acceso-a-archivos", "open()"),
        ("import io\nio.open('x')\n", "acceso-a-archivos", "io.open()"),
        ("from pathlib import Path\n", "acceso-a-archivos", "pathlib"),
        ("from datetime import datetime\nahora = datetime.now()\n", "reloj-real", "datetime.datetime.now()"),
        ("import datetime\nahora = datetime.datetime.now()\n", "reloj-real", "datetime.datetime.now()"),
        ("from datetime import datetime as dt\nahora = dt.now()\n", "reloj-real", "datetime.datetime.now()"),
        ("from datetime import date\nhoy = date.today()\n", "reloj-real", "datetime.date.today()"),
        ("import time\nt = time.time()\n", "reloj-real", "time.time()"),
    ],
)
def test_detecta_efecto_externo_plantado(
    tmp_path: Path, codigo: str, regla: str, patron: str
) -> None:
    _escribir(tmp_path, "domain/servicios/plantado.py", codigo)

    violaciones = verificar_aislamiento_del_dominio(tmp_path)

    assert len(violaciones) == 1, formatear(violaciones)
    violacion = violaciones[0]
    assert violacion.archivo == "domain/servicios/plantado.py"
    assert violacion.regla == regla
    assert patron in violacion.detalle


def test_identifica_archivo_y_linea_de_la_infraccion(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/entidades/reserva.py",
        "from datetime import datetime\n\n\ndef vencida():\n    return datetime.now()\n",
    )

    violaciones = verificar_aislamiento_del_dominio(tmp_path)

    assert [str(v) for v in violaciones] == [
        "domain/entidades/reserva.py:5: [reloj-real] llama a 'datetime.datetime.now()'"
    ]


def test_permite_operaciones_de_fecha_que_no_consultan_el_reloj(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/objetos_de_valor/x.py",
        "from datetime import date, datetime, time, timedelta, timezone\n"
        "from http import HTTPStatus\n"
        "inicio = datetime(2026, 11, 16, 8, 0, tzinfo=timezone.utc)\n"
        "fin = inicio + timedelta(hours=2)\n"
        "lunes = datetime.combine(date(2026, 11, 16), time.min)\n"
        "dia = inicio.date().weekday()\n",
    )

    assert verificar_aislamiento_del_dominio(tmp_path) == []


def test_ignora_menciones_en_docstrings_y_comentarios(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "domain/entidades/x.py",
        '"""No usar datetime.now() ni open() aquí; import requests está prohibido."""\n'
        "# date.today()\n",
    )

    assert verificar_aislamiento_del_dominio(tmp_path) == []


def test_no_revisa_capas_fuera_del_dominio(tmp_path: Path) -> None:
    _escribir(
        tmp_path,
        "infrastructure/adaptadores/reloj_sistema.py",
        "from datetime import datetime\nimport requests\nahora = datetime.now()\nopen('x')\n",
    )

    assert verificar_aislamiento_del_dominio(tmp_path) == []
