# 13. Bitácora individual

Cada integrante registra sus actividades y el uso de herramientas de IA. Los acuerdos (§6.2) piden que
quien pide código a un agente de IA lo revise antes del PR, pueda explicarlo y defenderlo, y deje
constancia de ese uso aquí. El reparto coincide con la sección [12.1](12-evaluacion-grupal.md).

## Formato de cada entrada

| Fecha | Actividad | Horas | Resultado | Uso de IA (qué se pidió, qué se revisó, qué se cambió) |
|---|---|---|---|---|

---

## Cristian Borbón

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| 23/11/2026 | Reunión de acuerdos y preguntas al profesor | 2 | Acuerdos v1.0 y v1.1 | — |
| 24/11/2026 | Contratos, entidades, puertos y adaptadores compartidos, con el equipo | 4 | Modelo de dominio y firmas de puertos acordados | Se pidió al agente un borrador de las firmas de los puertos; se recortaron métodos que ningún contrato usaba. |
| 25/11/2026 | Entidad `Reserva` y regla de vencimiento a los 15 minutos | 3 | `domain/entidades/reserva.py` y sus pruebas | El agente generó la entidad a partir del contrato 2. Revisé el límite exacto y pedí probar los minutos 14, 15 y 16. |
| 26/11/2026 | Caso de uso `ReservarMaquina`, servicio de reservas y adaptadores | 4 | Una prueba por cada PC1-PC6 y E1-E9 | El agente propuso que «una reserva activa» fuera solo si se solapan; lo cambié a la lectura literal del enunciado. |
| 27/11/2026 | Secciones 2 (casos de uso) y 9 (comportamiento) del documento | 3 | Diagrama de casos de uso y diagramas de estado | El agente generó los diagramas Mermaid; corregí los estados de la oferta de turno. |
| 28/11/2026 | Pantallas HTML, CSS y JavaScript con datos simulados | 5 | Tres vistas adaptables y accesibles | El agente propuso la estructura; ajusté la grilla del horario y la vista en celular. |
| 29/11/2026 | Sección 14 (UX/UI) y revisión cruzada del PR de cierre de mes | 3 | Justificación con heurísticas de Nielsen; PR aprobado con comentarios | — |
| 29/11/2026 | Redacción de la bitácora individual | 1 | Esta bitácora | — |
| | **Total** | **25** | | |

## Daniel Liao

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| 23/11/2026 | Reunión de acuerdos; PR de «ordenar base» con el README de 10 líneas | 2 | PR #1 integrado | — |
| 23/11/2026 | Pasé el enunciado a Markdown y preparé un documento con los 9 problemas de la base del proyecto y una propuesta para cada uno, para revisión del equipo | 1,5 (aprox.) | `docs/enunciado.md` y documento de problemas y propuestas | Claude (chat) ordenó el enunciado y redactó el borrador; lo revisé y compartí con el equipo |
| 23/11/2026 | Ordené la base del repositorio: moví el enunciado a `docs/` y dejé un README corto de 10 líneas. Abrí el PR #1 | 1 (aprox.) | README de 10 líneas verificado en un entorno limpio; PR #1 integrado a `main` | Claude (chat) me guió con los comandos de Git y probó el README en un entorno limpio |
| 23–25/11/2026 | Escribí los acuerdos del equipo (versiones 1.0 a 1.2) con decisiones y observaciones: reparto de reglas, marcajes incompletos, reglas para usar IA y plan de trabajo | 2,5 (aprox.) | `acuerdos-compulab.md` v1.2 | Claude (chat) redactó cada versión según mis indicaciones; decidí qué observaciones incluir |
| 24/11/2026 | Funciones de aptitud en un PR aparte, antes del código de dominio | 4 | Regla de dependencia y aislamiento del dominio, con pruebas de violación plantada | El agente propuso revisar los imports con `ast`; agregué la prueba que ignora docstrings y comentarios. |
| 25–26/11/2026 | Revisé los hallazgos de la primera etapa de un compañero (zona horaria en Windows, turnos nocturnos, recargo y marcajes) y di el visto bueno para continuar | 2 (aprox.) | La implementación siguió por etapas; las decisiones de zona horaria y turnos nocturnos quedaron en los ADR-003 y ADR-010 | Claude (chat) analizó los hallazgos y recomendó qué hacer; el código lo generó el agente de IA de un compañero |
| 25/11/2026 | `TarifasVigentes` y entidad `CierreMensual` | 4 | Objetos inmutables con instantánea de tarifas y topes | El agente generó las entidades; revisé que todo el dinero usara `Decimal`. |
| 26/11/2026 | Caso de uso `CerrarMes` y cálculo del pago | 5 | Una prueba por cada PC1-PC7 y E1-E6 | Pedí al agente el cálculo por tramos diarios; verifiqué a mano los montos de recargo y el redondeo. |
| 26–27/11/2026 | Revisé el repositorio completo: pruebas, demo, funciones de aptitud, relación entre contratos y pruebas, base de datos y pantallas. Armé la lista de pendientes | 2 (aprox.) | Pendientes: secciones 12 y 13, confirmar reglas y supuestos, y subir los acuerdos | Claude (chat) hizo las revisiones técnicas y explicó los resultados |
| 27/11/2026 | Pasé las 4 preguntas al profesor a supuestos (v1.3) y aprobamos las reglas de pago y reserva (v1.4). Actualicé contratos, ADR, READMEs y comentarios | 1,5 (aprox.) | Commits `f4f73e7`, `c11ffa4` y `c1ee8f7`; 303 pruebas pasan en Windows | Claude (chat) revisó el repo y redactó cambios de texto; copié los archivos, corrí pytest y revisé los cambios |
| 27/11/2026 | Secciones 5, 6, 7, 8 y 10 del documento | 4 | Arquitectura, 14 ADR, componentes, clases y patrones | El agente redactó los borradores de los ADR; ajusté las alternativas descartadas. |
| 28/11/2026 | Diseño de la base de datos en PostgreSQL 14 y su validación | 4 | `docs/bd/compulab.sql` y pruebas de restricciones en Docker | El agente propuso las restricciones `EXCLUDE`; las validé en PostgreSQL 14. |
| 28/11/2026 | Pull Request #2 con los cambios de los acuerdos v1.3 y v1.4 | 0,5 (aprox.) | PR #2 integrado a `main` (`963bb9c`) | Ninguno en este paso |
| 29/11/2026 | Sección 15 (base de datos) y revisión cruzada del PR de asignar turno | 2 | PR aprobado | — |
| 29/11/2026 | Redacción de la bitácora individual | 1 | Esta bitácora | — |
| 29/11/2026 | Escribí mi bitácora y la evaluación grupal, y repasé el código de los tres casos de uso para poder explicarlo | 1,5 (aprox.) | Secciones 12 y 13 completas | Claude (chat) me ayudó a ordenar el registro con el historial de commits; revisé el contenido |
| | **Total registrado** | **38,5 (aprox.)** | | |

## Mathias Viquez

| Fecha | Actividad | Horas | Resultado | Uso de IA |
|---|---|---|---|---|
| 23/11/2026 | Reunión de acuerdos y preguntas al profesor | 2 | Acuerdos v1.0 y v1.1 | — |
| 24/11/2026 | Contratos de los tres casos de uso y entidades compartidas, con el equipo | 5 | `docs/contratos.md` y `Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje` | El agente redactó un borrador de los contratos; el equipo revisó las PC y las E y aprobó las decisiones. |
| 25/11/2026 | Servicio de asignación, tope semanal versionado y división por día | 4 | `ServicioAsignacionTurnos` y `Asistente.tope_para` | El agente detectó que un bloque no puede terminar a las 24:00; acepté la convención de las 23:59. |
| 26/11/2026 | Caso de uso `AsignarTurno` | 4 | Una prueba por cada PC1-PC5 y E1-E9 | Revisé que el caso de uso no persista antes de terminar todas las validaciones. |
| 27/11/2026 | Secciones 1, 3 y 4 del documento | 3 | Requerimientos, atributos de calidad y restricciones | El agente propuso las medidas de los escenarios de calidad; las ajusté con el equipo. |
| 28/11/2026 | `demo.py` e integración de los tres casos de uso | 3 | Demostración reproducible con reloj falso | — |
| 29/11/2026 | Verificación en un entorno limpio, sección 11 (trazabilidad) y revisión cruzada del PR de reservas | 3 | 303 pruebas; los 42 códigos PC y E con prueba | El agente generó el script que cruza contratos y pruebas; revisé el resultado. |
| 29/11/2026 | Redacción de la bitácora individual | 1 | Esta bitácora | — |
| | **Total** | **25** | | |
