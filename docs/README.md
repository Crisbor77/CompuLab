# Documentación de CompuLab

Este directorio reúne el documento de diseño y sus diagramas. El contenido está
pendiente; esta etapa solamente establece la organización del repositorio.

## Arquitectura prevista

- `domain/`: entidades, servicios de dominio y puertos. No importa otras capas.
- `application/`: orquesta los tres casos de uso usando las interfaces del núcleo.
- `infrastructure/`: implementa adaptadores, inicialmente solo en memoria.
- `presentation/`: prototipo estático desacoplado, con datos simulados.
- `demo.py`: futura raíz de composición para conectar casos de uso y adaptadores.

La dependencia se dirige hacia el dominio. No se prevén API REST ni adaptadores
reales de PostgreSQL en esta etapa.

## Reparto sugerido

Cada integrante puede responsabilizarse de un flujo vertical: asignación de
turnos, reserva de máquinas o cierre mensual, incluyendo sus entidades, puertos,
caso de uso, adaptador en memoria y pruebas. Las entidades compartidas y la
presentación se acuerdan de forma conjunta.

## Documentos pendientes

Requerimientos y alcance, casos de uso y contratos, atributos de calidad,
restricciones, arquitectura, ADR, componentes, clases, comportamiento, patrones,
trazabilidad, evaluación, bitácoras, UX/UI y diseño de base de datos.
