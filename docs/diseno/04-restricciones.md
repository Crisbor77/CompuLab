# 4. Restricciones tecnológicas

## 4.1 Impuestas por la Escuela (no negociables)

| Restricción | Consecuencia en el diseño |
|---|---|
| Despliegue en la infraestructura del TEC con **contenedores Linux** | Imágenes de contenedor para el servicio, el trabajador de procesos y el proxy (sección 5.4). Nada depende de servicios de una nube externa. |
| Base de datos **PostgreSQL 14** | El diseño usa capacidades disponibles en la versión 14: `tstzrange`, restricciones `EXCLUDE` con `btree_gist` y replicación por *streaming*. No se usan funciones de versiones posteriores. |
| **Sin presupuesto** para nube externa ni licencias | Todo el software es de código abierto: Python, pytest, PostgreSQL, nginx y Mermaid. |
| El sistema debe **responder rápido y con alta disponibilidad**, aun en matrícula y fin de semestre | Se traduce en los atributos de la sección 3 y en ADR-007 y ADR-008. |

## 4.2 Decididas por el equipo (acuerdos v1.2)

| Restricción | Motivo |
|---|---|
| Python 3.10 o superior y pytest | Lenguaje conocido por el equipo, de código abierto, con `Protocol` y `dataclass` en la biblioteca estándar. |
| Arquitectura hexagonal como monolito modular | Ver ADR-001. |
| Repositorios en memoria en el núcleo ejecutable | El enunciado pide pruebas con dobles y sin base de datos. |
| Frontend en HTML, CSS y JavaScript sin framework, con datos simulados | El enunciado no exige conexión a la BD; evita dependencias y herramientas de compilación. |
| Zona horaria única `America/Costa_Rica` | Ver ADR-003. |
| Dependencia `tzdata` | Windows no incluye la base de zonas horarias que usa `zoneinfo`. |

## 4.3 Restricciones del núcleo ejecutable (entregable B)

- Las dependencias externas se declaran como interfaces (`Protocol`) y se inyectan.
- El dominio no accede a la red, a archivos ni al reloj real. Lo verifica la función de aptitud B.
- Las clases con reglas tienen atributos privados e invariantes en el constructor.
- Las pruebas usan dobles, sin base de datos.
- El README tiene como máximo 10 líneas.

## 4.4 Supuestos

- El directorio institucional ofrece un mecanismo estándar de autenticación: LDAP, SAML u OpenID Connect.
  El protocolo concreto queda abierto. El sistema lo aísla detrás de un puerto `DirectorioInstitucional`.
- El celular del asistente tiene red en la puerta del laboratorio para marcar.
- El formato del archivo para Becas no está definido (supuesto 3 de los acuerdos). El núcleo genera un CSV provisional.
- Si se pide un `Dockerfile` (supuesto 2 de los acuerdos: no se pide), el README sigue funcionando sin Docker.
