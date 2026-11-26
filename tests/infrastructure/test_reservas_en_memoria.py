from datetime import timedelta

from domain.entidades.reserva import Reserva
from domain.objetos_de_valor import FranjaHoraria
from domain.puertos.reservas_maquinas import RepositorioReservas
from infrastructure.adaptadores.en_memoria.reservas import RepositorioReservasEnMemoria
from tests.domain.fabricas import cr


def reserva(id: str, estudiante: str, maquina: str, dia: int, hora: int) -> Reserva:
    inicio = cr(2026, 11, dia, hora)
    return Reserva(id, estudiante, maquina, "LAB-1", FranjaHoraria(inicio, inicio + timedelta(hours=1)))


def test_implementa_el_puerto_de_reservas() -> None:
    assert isinstance(RepositorioReservasEnMemoria(), RepositorioReservas)


def test_siguiente_identificador_no_repite_existentes() -> None:
    repo = RepositorioReservasEnMemoria([reserva("R-0001", "E-1", "PC-01", 18, 8)])

    assert repo.siguiente_identificador() == "R-0002"


def test_filtra_por_estudiante_maquina_y_franja_en_orden() -> None:
    repo = RepositorioReservasEnMemoria(
        [
            reserva("R-3", "E-1", "PC-02", 18, 14),
            reserva("R-1", "E-1", "PC-01", 18, 8),
            reserva("R-2", "E-2", "PC-01", 18, 9),
            reserva("R-4", "E-1", "PC-01", 19, 8),
        ]
    )
    dia_18 = FranjaHoraria(cr(2026, 11, 18), cr(2026, 11, 19))

    assert [r.id for r in repo.reservas_de_estudiante_en("E-1", dia_18)] == ["R-1", "R-3"]
    assert [r.id for r in repo.reservas_de_maquina_en("PC-01", dia_18)] == ["R-1", "R-2"]


def test_reservas_activas_excluyen_canceladas() -> None:
    cancelada = reserva("R-1", "E-1", "PC-01", 18, 8)
    cancelada.cancelar()
    repo = RepositorioReservasEnMemoria([cancelada, reserva("R-2", "E-1", "PC-01", 25, 8)])

    assert [r.id for r in repo.reservas_activas_de_estudiante("E-1")] == ["R-2"]
    assert repo.obtener("R-1") is cancelada
