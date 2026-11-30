# Documento de diseño · CompuLab

Entregable A del proyecto (ver `docs/enunciado.md`). Cada sección vive en su propio archivo
para que el equipo pueda repartirlas y revisarlas por separado. El material técnico que ya
existe no se duplica: estas secciones lo enlazan.

**Estado:** actualizado el 29 de noviembre de 2026. Los contratos y las decisiones (ADR) fueron
aprobados por el equipo. Las 15 secciones están completas, incluidas la evaluación grupal (12) y la
bitácora de cada integrante (13).

| # | Sección | Archivo |
|---|---|---|
| 1 | Requerimientos, contexto y alcance | [01-requerimientos.md](01-requerimientos.md) |
| 2 | Casos de uso | [02-casos-de-uso.md](02-casos-de-uso.md) y [contratos](../contratos.md) |
| 3 | Atributos de calidad | [03-atributos-de-calidad.md](03-atributos-de-calidad.md) |
| 4 | Restricciones tecnológicas | [04-restricciones.md](04-restricciones.md) |
| 5 | Arquitectura | [05-arquitectura.md](05-arquitectura.md) |
| 6 | Decisiones (ADR) | [06-adr.md](06-adr.md) |
| 7 | Componentes | [07-componentes.md](07-componentes.md) y [puertos](../puertos.md) |
| 8 | Clases | [08-clases.md](08-clases.md) y [modelo de dominio](../modelo-de-dominio.md) |
| 9 | Comportamiento | [09-comportamiento.md](09-comportamiento.md) |
| 10 | Patrones | [10-patrones.md](10-patrones.md) |
| 11 | Trazabilidad | [11-trazabilidad.md](11-trazabilidad.md) |
| 12 | Evaluación grupal | [12-evaluacion-grupal.md](12-evaluacion-grupal.md)  |
| 13 | Bitácora individual | [13-bitacora-individual.md](13-bitacora-individual.md) |
| 14 | Descripción y justificación del diseño UX/UI | [14-ux-ui.md](14-ux-ui.md) |
| 15 | Diseño de base de datos | [15-base-de-datos.md](15-base-de-datos.md) y [script SQL](../bd/compulab.sql) |

Los diagramas usan Mermaid, que GitHub muestra directamente.

## Convenciones

- **RF-nn / RNF-nn:** requerimientos funcionales y no funcionales (sección 1).
- **CU-nn:** casos de uso (sección 2). Los tres que se programan son CU-05, CU-12 y CU-16.
- **PCn / En:** poscondiciones y extensiones de los contratos (`docs/contratos.md`).
- **ADR-nnn:** decisiones de arquitectura (sección 6).
- **Supuesto:** decisión sobre un punto que el enunciado no define; el equipo la adoptó y se cambia
  si el profesor indica otra cosa (sección 8 de los acuerdos).
