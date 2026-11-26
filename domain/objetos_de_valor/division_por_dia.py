"""División de una franja en tramos por día calendario (acuerdos v1.2, sección 4.5).

Complementa ``FranjaHoraria.dividir_por_semana`` sin modificar el objeto de valor
protegido. Los límites de día se calculan en la zona horaria del inicio de la
franja y los tramos siguen la semántica [inicio, fin).
"""

from datetime import date, datetime, time, timedelta

from .franja_horaria import FranjaHoraria


def dividir_por_dia(franja: FranjaHoraria) -> tuple[tuple[date, FranjaHoraria], ...]:
    """Divide la franja en tramos contiguos, uno por cada día que toca."""
    if not isinstance(franja, FranjaHoraria):
        raise ValueError("Solo se puede dividir por día una franja horaria.")

    zona = franja.inicio.tzinfo
    fin = franja.fin.astimezone(zona)
    inicio_actual = franja.inicio
    tramos: list[tuple[date, FranjaHoraria]] = []

    while inicio_actual < fin:
        dia = inicio_actual.date()
        medianoche_siguiente = datetime.combine(dia + timedelta(days=1), time.min, tzinfo=zona)
        fin_tramo = min(fin, medianoche_siguiente)
        tramos.append((dia, FranjaHoraria(inicio_actual, fin_tramo)))
        inicio_actual = fin_tramo

    return tuple(tramos)
