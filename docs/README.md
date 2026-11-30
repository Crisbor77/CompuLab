# Documentación de CompuLab

Este directorio reúne el documento de diseño y sus diagramas.

## Documentos técnicos disponibles

- `diseno/`: documento de diseño (entregable A), una sección por archivo; empieza en `diseno/README.md`.
- `bd/compulab.sql`: esquema de PostgreSQL 14 (solo diseño), validado con `bd/pruebas_restricciones.sql`.
- `enunciado.md`: requisitos originales del proyecto.
- `contratos.md`: contratos de los tres casos de uso (PC y E numeradas).
- `modelo-de-dominio.md`: entidades, invariantes, estados y decisiones del dominio.
- `puertos.md`: firmas de los puertos y adaptadores en memoria.
- `descripcion-del-proyecto.md`: descripción general del proyecto.

## Arquitectura

- `domain/`: entidades, servicios de dominio y puertos. No importa otras capas.
- `application/`: orquesta los tres casos de uso usando las interfaces del núcleo.
- `infrastructure/`: implementa adaptadores, inicialmente solo en memoria.
- `presentation/`: prototipo estático desacoplado, con datos simulados.
- `demo.py`: raíz de composición; conecta los casos de uso con los adaptadores en memoria.

La dependencia se dirige hacia el dominio y la verifican las funciones de aptitud de
`tests/arquitectura/`. No hay API REST ni adaptadores reales de PostgreSQL.

## Reparto

Cada integrante se responsabilizó de un flujo vertical, con sus entidades, puertos, caso de
uso, adaptadores en memoria y pruebas: Mathias Viquez (asignar turno), Cristian Borbón
(reservar máquina y pantallas) y Daniel Liao (cerrar mes, funciones de aptitud y base de
datos). Las entidades compartidas se definieron entre los tres. El detalle está en
`diseno/12-evaluacion-grupal.md`.

## Estado

Las reglas de `contratos.md` y las decisiones de la sección 6 (ADR) fueron aprobadas por el
equipo el 27/11/2026. Las 15 secciones del documento de diseño están completas, incluidas la
evaluación grupal (12) y la bitácora de cada integrante (13).
