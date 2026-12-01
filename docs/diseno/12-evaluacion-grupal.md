# 12. Evaluación grupal

## 12.1 Integrantes y reparto

Las fases compartidas (acuerdos, contratos, entidades, puertos y adaptadores en memoria) se hicieron entre
los tres. Después, cada integrante tomó un caso de uso con sus pruebas y una parte del documento de
diseño, y todo se integró por Pull Request con revisión cruzada (acuerdos, §6 y §7).

| Integrante | Responsabilidades principales | Secciones del documento | Partes del código |
|---|---|---|---|
| Cristian Borbón | Responsable del caso de uso **Reservar máquina**, incluida la regla de vencimiento a los 15 minutos con reloj inyectado. Diseño e implementación de las pantallas y su justificación UX/UI. Revisión cruzada de los PR de cierre de mes. | 2 Casos de uso, 9 Comportamiento, 14 UX/UI | `domain/entidades/reserva.py`, `domain/servicios/reservas_maquinas.py`, `application/casos_de_uso/reservar_maquina.py`, adaptadores de máquinas, reservas, apertura y reloj, `presentation/`, `tests/application/test_reservar_maquina.py`, `tests/domain/test_reserva.py` |
| Mathias Viquez | Responsable del caso de uso **Asignar turno** y de las entidades compartidas (`Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`). Redacción de los contratos de los tres casos de uso. Integración final: `demo.py`, verificación en un entorno limpio y trazabilidad entre contratos y pruebas. | 1 Requerimientos, 3 Atributos de calidad, 4 Restricciones, 11 Trazabilidad | `domain/entidades/` (compartidas), `domain/servicios/asignacion_turnos.py`, `domain/puertos/comunes.py`, `application/casos_de_uso/asignar_turno.py`, `demo.py`, `docs/contratos.md`, `docs/modelo-de-dominio.md`, `tests/application/test_asignar_turno.py`, `tests/domain/` (entidades compartidas) |
| Daniel Liao | Funciones de aptitud, implementadas primero, en un PR aparte (acuerdos §4.11). Responsable del caso de uso **Cerrar mes**, con el cálculo en `Decimal`, la instantánea de tarifas y topes, y el archivo para Becas. Diseño de la base de datos en PostgreSQL 14 y su validación. | 5 Arquitectura, 6 ADR, 7 Componentes, 8 Clases, 10 Patrones, 15 Base de datos | `tests/arquitectura/`, `domain/entidades/cierre_mensual.py`, `domain/servicios/cierre_mensual.py`, `domain/objetos_de_valor/tarifas_vigentes.py`, `application/casos_de_uso/cerrar_mes.py`, adaptadores de marcajes, tarifas, cierres y notificador, `docs/puertos.md`, `docs/bd/`, `tests/application/test_cerrar_mes.py` |
| Los tres | Acuerdos y preguntas al profesor, revisión de contratos, entidades, puertos y adaptadores compartidos, revisión cruzada de cada PR. | 12 Evaluación grupal (cada uno, su bitácora en la 13) | Revisión de todo el repositorio |

## 12.2 Qué funcionó

**Decisiones tempranas que ahorraron trabajo**

- **Escribir los acuerdos el primer día.** El documento `acuerdos-compulab.md` fijó el alcance, la
  arquitectura y las reglas de trabajo antes de programar. Cuando surgía una duda, la respuesta ya
  estaba escrita o quedaba registrada como pregunta para el profesor. Así evitamos discutir dos veces
  lo mismo.
- **Contratos antes del código.** Con las poscondiciones y extensiones numeradas en `docs/contratos.md`,
  cada integrante sabía exactamente qué tenía que cumplir su caso de uso. Las pruebas salieron casi
  directamente de los contratos (`test_<caso>_pc1_…`), y al final pudimos comprobar con un script que
  los 42 códigos tenían prueba.
- **Funciones de aptitud primero.** Daniel dejó funcionando la regla de dependencia entre capas y el
  aislamiento del dominio antes de que escribiéramos código de dominio. Desde ese momento, cualquier
  import hacia la capa equivocada o un `datetime.now()` dentro del dominio hacía fallar las pruebas en
  el momento, en lugar de descubrirse en la revisión.
- **Fase compartida antes de repartir.** Definir entre los tres las entidades, los puertos y los
  adaptadores en memoria nos permitió trabajar en paralelo sin bloquearnos. Por ejemplo, Cristian
  probó «reservar máquina» cargando turnos directamente en el adaptador, sin esperar a que «asignar
  turno» estuviera terminado.
- **Pruebas sin base de datos.** Con adaptadores en memoria y un reloj falso, la suite completa corre
  en menos de un segundo. Las reglas que dependen del tiempo, como los 15 minutos de la reserva o el
  mes cerrado, se probaron sin esperar ni manipular el reloj del sistema.

**Prácticas de trabajo en equipo que mantendríamos**

- **Una rama por cambio y Pull Request con revisión cruzada.** Cada caso de uso lo revisó alguien que no
  lo había escrito. La revisión encontró detalles que el autor no veía, como guardar un dato antes de
  terminar todas las validaciones.
- **Commits pequeños, uno por tema.** El historial cuenta el proyecto por etapas, y es fácil ubicar
  cuándo entró cada regla.
- **Un responsable por caso de uso con apoyo de los otros dos.** Cada integrante pudo profundizar en su
  parte y, a la vez, conocer las demás por las revisiones.
- **Reglas explícitas para el uso de IA.** Definir de antemano qué podía hacer el agente y qué no
  (no inventar reglas, no tocar los objetos de valor, informar qué archivos cambió) hizo que su aporte
  fuera revisable y evitó cambios inesperados en el repositorio.

## 12.3 Qué mejorar

**Decisiones que costaron rehacer trabajo**

- **Esperar respuestas del profesor.** Durante cuatro días dejamos abiertas cuatro preguntas (objetos de
  valor con campos públicos, `Dockerfile`, formato del archivo para Becas y horario de los laboratorios)
  y marcamos como «pendiente» todo lo que dependía de ellas. El 27/11 decidimos adoptar supuestos
  documentados (acuerdos v1.3, sección 8) y tuvimos que actualizar las referencias en `docs/` y en el
  código. Habría sido mejor adoptar los supuestos desde el primer día y cambiarlos solo si el profesor
  indicaba otra cosa.
- **Contratos aprobados después de programar.** Escribimos los casos de uso con las reglas que el
  enunciado no define marcadas como propuestas, y el equipo las aprobó recién el 27/11 (acuerdos v1.4).
  Por suerte ninguna cambió, pero si alguna se hubiera rechazado habríamos tenido que rehacer código y
  pruebas del cierre de mes.
- **Entorno de desarrollo no verificado al inicio.** En Windows la base de zonas horarias no viene
  incluida y `python` en una de las máquinas era solo el acceso directo de la Microsoft Store. Lo
  descubrimos al correr las primeras pruebas y tuvimos que agregar `tzdata` a las dependencias.
- **Una regla de las pantallas que no se veía.** La casilla de aceptación del asistente aparecía aunque
  debía estar oculta, porque el CSS anulaba el atributo `hidden`. Solo lo detectamos al probar las
  pantallas en el navegador, no en el código.

**Lo que se entregó con menos calidad de la esperada**

- **El archivo para Becas es provisional.** Sin un formato institucional, el generador produce un CSV
  propio. El puerto `GeneradorArchivoBecas` aísla el cambio, pero el formato real no está implementado.
- **Las reglas de las pantallas están duplicadas.** El frontend simula en JavaScript las reglas del
  núcleo para responder al instante. Si cambia un contrato, hay que actualizar los dos lados.
- **El turno sin asignar solo existe en el diseño.** La entidad `Turno` del núcleo siempre tiene
  responsable; los turnos que quedan sin asignar tras una baja están en la base de datos y en los
  diagramas, pero no en el código.
- **Las medidas de calidad no se midieron.** Los objetivos de rendimiento y disponibilidad de la sección
  3 son de diseño; no hicimos pruebas de carga.

## 12.4 Uso de herramientas de IA

Cada integrante usó un agente de IA (Claude Code) sobre su propio caso de uso, como permiten los acuerdos
(§6.2), con la misma documentación de partida: el enunciado, los acuerdos y una guía técnica por etapas.

**Cómo se usó**

- El agente trabajó **una etapa a la vez** y se detenía al final de cada una con un informe: archivos
  modificados, decisiones tomadas, pruebas ejecutadas y riesgos. No avanzaba a la siguiente etapa sin
  autorización explícita.
- Las funciones de aptitud se hicieron primero, de modo que el código generado por el agente quedaba
  vigilado desde el inicio por la regla de dependencia y el aislamiento del dominio.
- El agente no hizo commits: cada integrante revisó lo generado y lo subió por Pull Request, con revisión
  cruzada de otro integrante.

**Cómo se revisó**

- Cada poscondición y extensión de los contratos tiene su prueba, así que el revisor podía comprobar el
  comportamiento con la suite y no solo leyendo el código.
- Se verificaron a mano los cálculos sensibles: los montos del cierre con recargo y redondeo, y los
  instantes 14, 15 y 16 minutos del vencimiento de una reserva.
- Antes de entregar, se repitió la instalación siguiendo el README en una carpeta limpia y se validó el
  script de la base de datos en PostgreSQL 14.

**Qué se corrigió o rechazó**

- Cuando el enunciado no definía una regla, el agente se detenía y pedía una decisión en lugar de
  inventarla. Así surgieron las seis reglas que el equipo aprobó el 27/11 (acuerdos v1.4).
- Se rechazó la interpretación de «una reserva activa» solo cuando se solapan: se mantuvo la lectura
  literal del enunciado.
- Se ajustaron las métricas de los escenarios de calidad y los estados de la oferta de turno que propuso
  el agente.
- El agente detectó problemas que no habíamos visto: la base de zonas horarias que falta en Windows y que
  un bloque de disponibilidad no puede terminar a las 24:00.

**Aprendizaje:** el agente fue útil cuando tenía contratos claros y reglas explícitas. Donde el enunciado
era ambiguo, su valor estuvo en señalar la ambigüedad, no en resolverla.

## 12.5 Autoevaluación

| Criterio | Puntaje (1 a 5) | Justificación |
|---|---|---|
| Cumplimiento del enunciado | 5 | Los tres casos de uso funcionan de punta a punta con adaptadores en memoria y `demo.py`; sus poscondiciones y extensiones tienen pruebas. El dominio valida invariantes, las dependencias externas son `Protocol` inyectados, hay pantallas con datos simulados y el README se verificó en un entorno limpio. Las 15 secciones del documento están completas y los puntos no definidos se documentaron como supuestos y reglas aprobadas (acuerdos v1.4). |
| Calidad del diseño | 5 | La arquitectura hexagonal, los 14 ADR, los diagramas y el esquema PostgreSQL probado documentan las decisiones de diseño; las reglas variables tienen vigencia y el cierre conserva una copia de los parámetros. Los puntos que el alcance acordado deja solo en diseño, como el formato real del archivo para Becas (aislado por un puerto) y el turno sin asignar, están en la base de datos y los diagramas. |
| Calidad del código y las pruebas | 5 | Hay 303 pruebas con dobles que corren sin base de datos; los 42 códigos de poscondiciones y extensiones tienen pruebas, y las dos funciones de aptitud se ejecutan en pytest con pruebas que detectan violaciones. El dominio protege sus invariantes, y los cálculos de dinero usan `Decimal` con una sola regla de redondeo. |
| Colaboración y comunicación | 5 | Los acuerdos se versionaron de v1.0 a v1.5, con registro de cambios y confirmación de los tres integrantes. Las dudas del enunciado se resolvieron como supuestos documentados, las reglas pendientes se aprobaron entre los tres el 27/11 y el equipo mantuvo el repositorio, la documentación y las bitácoras al día hasta la entrega. |
| Gestión del tiempo | 5 | El núcleo ejecutable (dominio, tres casos de uso, demo y pantallas) quedó terminado el 26/11, antes de lo previsto, y las 15 secciones del documento estaban completas el 29/11, antes de la entrega del 30/11. |
