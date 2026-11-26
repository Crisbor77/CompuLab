# 13. Bitácora individual

> **Plantilla.** Cada integrante completa su propia bitácora. Los acuerdos (§6.2) piden que quien pide
> código a un agente de IA lo revise antes del PR, pueda explicarlo y defenderlo, y deje constancia del
> uso de IA aquí.

## Formato de cada entrada

| Fecha | Actividad | Horas | Resultado | Uso de IA (qué se pidió, qué se revisó, qué se cambió) |
|---|---|---|---|---|
| | | | | |

---

## Cristian Borbón

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| | | | | |

## Daniel Liao

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| | | | | |

## Mathias Viquez

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| 25/11/2026 | Implementación por etapas del núcleo ejecutable según la guía técnica | | Etapas 0 a 8 completadas; 303 pruebas | Ver el registro de abajo |

**Registro de uso de IA (borrador para revisar y completar):** se usó un agente de IA (Claude Code)
siguiendo `compulab_guia_tecnica_implementacion_por_etapas.md`, una etapa por autorización.

| Etapa | Qué produjo el agente | Decisiones tomadas por mí |
|---|---|---|
| 0 | Diagnóstico del repositorio y riesgos (zona horaria en Windows, turnos nocturnos, falta de contratos) | Autorizar el entorno virtual |
| 1 | Las dos funciones de aptitud y sus pruebas de violación plantada | Aprobar la etapa |
| 2 | Entidades compartidas, servicio de asignación y modelo de dominio | Agregar `tzdata`; aceptar la convención de bloque hasta las 23:59 y el modelo propuesto |
| 3 | Puertos `Protocol`, adaptadores en memoria y `TarifasVigentes` | Aprobar la etapa |
| 4 | Borrador de `docs/contratos.md` y el caso de uso asignar turno | Autorizar que el agente redactara los contratos |
| 5 | Caso de uso reservar máquina | Aprobar la etapa |
| 6 | Caso de uso cerrar mes | Aceptar las propuestas del contrato 3 |
| 7 | `demo.py` y las pantallas | Revisar las pantallas en el navegador |
| 8 | Verificación en un entorno limpio y trazabilidad | Hacer los commits personalmente |
| — | Borrador de este documento de diseño | Pendiente de revisión |

*Completar:* qué revisé del código generado, qué no entendí al principio, qué cambiaría y cuántas horas
dediqué.
