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
| 23/11 | Pasé el enunciado a Markdown y preparé un documento con los 9 problemas de la base del proyecto y una propuesta para cada uno, para que lo revisara el equipo | 1,5 (aprox.) | `docs/enunciado.md` y el documento de problemas y propuestas | Claude (chat) ordenó el enunciado y redactó el borrador del documento. Yo lo revisé y lo compartí con el equipo |
| 23/11 | Ordené la base del repositorio: moví el enunciado a `docs/` y dejé un README corto de 10 líneas. Abrí el Pull Request #1 | 1 (aprox.) | README de 10 líneas que funciona en un entorno limpio; PR #1 integrado a `main` | Claude (chat) me guió con los comandos de Git y probó el README en un entorno limpio |
| 23–25/11 | Escribí los acuerdos del equipo (versiones 1.0 a 1.2) con lo que decidimos y las observaciones de los compañeros: reparto de reglas, marcajes incompletos, reglas para usar IA y plan de trabajo | 2,5 (aprox.) | `acuerdos-compulab.md` v1.2 | Claude (chat) redactó cada versión según lo que yo le indiqué. Yo decidí qué observaciones incluir y cuáles no |
| 25–26/11 | Seguí la implementación que el equipo hizo con agentes de IA. Revisé los hallazgos de la primera etapa de un compañero (zona horaria en Windows, turnos nocturnos, recargo y marcajes) y di el visto bueno para continuar | 2 (aprox.) | La implementación siguió por etapas. Las decisiones de zona horaria y turnos nocturnos quedaron en los ADR-003 y ADR-010 | Claude (chat) analizó los hallazgos y me recomendó qué hacer. El código lo generó el agente de IA de un compañero |
| 26–27/11 | Revisé el repositorio completo: pruebas, demo, funciones de aptitud, relación entre contratos y pruebas, base de datos y pantallas. Armé la lista de pendientes | 2 (aprox.) | Lista de pendientes: secciones 12 y 13, confirmar reglas, supuestos y subir los acuerdos | Claude (chat) hizo las revisiones técnicas y me explicó los resultados |
| 27/11 | Pasé las 4 preguntas al profesor a supuestos (v1.3) y aprobamos las reglas de pago y reserva (v1.4). Actualicé contratos, ADR, READMEs y comentarios | 1,5 (aprox.) | Commits `f4f73e7`, `c11ffa4` y `c1ee8f7`. Ya no quedan reglas por confirmar. Las 303 pruebas pasan en Windows | Claude (chat) revisó el repo y redactó los cambios de texto. Yo copié los archivos, corrí pytest y revisé los cambios |
| 28/11 | Pull Request #2 con los cambios de los acuerdos v1.3 y v1.4 | 0,5 (aprox.) | PR #2 integrado a `main` (`963bb9c`) | Ninguno en este paso |
| 29/11 | Escribí mi bitácora y la evaluación grupal, y repasé el código de los tres casos de uso para poder explicarlo | 1,5 (aprox.) | Secciones 12 y 13 completas | Claude (chat) me ayudó a ordenar el registro con el historial de commits. Yo revisé el contenido |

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
