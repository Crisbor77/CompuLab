# 6. Decisiones de arquitectura (ADR)

Cada decisión tiene estado, contexto, decisión, consecuencias y alternativas descartadas.
**Aceptada** significa acordada por el equipo (acuerdos del repositorio); **Propuesta**, pendiente de
confirmar. Hoy todas las decisiones están aceptadas.

---

## ADR-001 · Arquitectura hexagonal como monolito modular
**Estado:** aceptada.
**Contexto:** el enunciado exige dependencias externas como interfaces inyectadas y un dominio sin
red, archivos ni reloj. El equipo es de tres personas y la entrega es en una semana.
**Decisión:** puertos y adaptadores, con cuatro capas (`domain`, `application`, `infrastructure`,
`presentation`) en un solo desplegable dividido en módulos.
**Consecuencias:**
- (+) El dominio se prueba sin base de datos.
- (+) Cambiar PostgreSQL o el formato del archivo no toca las reglas.
- (+) Un solo despliegue.
- (−) Hay que vigilar que los módulos no se acoplen: lo hacen las funciones de aptitud.
**Alternativas:**
- Microservicios: demasiada operación para el equipo y la infraestructura.
- Capas clásicas con el dominio dependiendo de la base de datos: no cumple el enunciado.

## ADR-002 · Python 3.10 o superior con pytest
**Estado:** aceptada.
**Contexto:** todo debe ser de código abierto; el equipo domina Python.
**Decisión:** Python 3.10 o superior, `typing.Protocol` para los puertos, `dataclass` para los
objetos de valor y pytest para pruebas y funciones de aptitud.
**Consecuencias:**
- (+) Sin dependencias de ejecución salvo `tzdata`.
- (−) El tipado no se verifica en ejecución, así que los constructores validan tipos explícitamente.

## ADR-003 · Zona horaria única America/Costa_Rica
**Estado:** aceptada.
**Contexto:** las reglas dependen de la hora local: recargo desde las 18:00, fines de semana, días y
semanas del tope.
**Decisión:** todo el sistema trabaja en `America/Costa_Rica` (UTC-6, sin horario de verano). El
dominio solo exige el desfase UTC-6 (`domain/zona_horaria.py`) y no carga la base de zonas, porque eso
es leer archivos. El `Reloj` y los adaptadores usan `ZoneInfo`.
**Consecuencias:** (+) Sin ambigüedad en los cálculos. (−) Requiere `tzdata` en Windows.

## ADR-004 · Dinero con Decimal y una sola regla de redondeo
**Estado:** aceptada, incluida la regla de redondeo (aprobada por el equipo el 27/11/2026).
**Decisión:** tarifas, porcentajes y montos en `Decimal`. Se acumula `minutos × tarifa × factor` sin
redondeos intermedios, se divide entre 60 una sola vez y se redondea el total de cada asistente a
céntimos con `ROUND_HALF_UP` (`redondear_monto`).
**Consecuencias:** (+) Resultados exactos y reproducibles. (−) Hay que mantener el redondeo en un único lugar.
**Alternativa:** `float`, descartada por errores de representación.

## ADR-005 · Tarifas, recargo y topes con vigencia; instantánea en el cierre
**Estado:** aceptada.
**Contexto:** las tarifas cambian casi cada semestre y sin aviso. Un mes cerrado no se recalcula.
**Decisión:**
- `TarifasVigentes` y `TopeSemanalVigente` son versiones con fecha de vigencia y de registro; aplica la
  vigente más reciente y, en empate, la registrada después.
- `CierreMensual` guarda una copia de las tarifas, el recargo y los topes que usó.
**Consecuencias:** (+) Corregir datos no altera el pasado. (−) Más filas en la base de datos.

## ADR-006 · Concurrencia en la base de datos, no en memoria
**Estado:** aceptada (solo diseño).
**Contexto:** con varias copias del servicio, un candado en memoria (`RLock`) no protege.
**Decisión:**
- Traslapes de turnos de un asistente y de reservas de una máquina: restricciones `EXCLUDE` de
  PostgreSQL sobre rangos `tstzrange`.
- Tope semanal, una reserva activa y 6 h por semana: dependen de varias filas, así que se bloquea la
  fila del asistente o del estudiante con `SELECT … FOR UPDATE` dentro de la transacción del caso de uso.
**Consecuencias:** (+) Correcto con N copias. (−) La lógica de las reglas también existe como restricción
en la base de datos; el dominio sigue siendo la fuente de los mensajes al usuario.
**Alternativa:** transacciones `SERIALIZABLE` con reintento; válida, pero con más reintentos en picos.

## ADR-007 · Alta disponibilidad con copias sin estado y réplica de la base de datos
**Estado:** aceptada (solo diseño).
**Decisión:** N copias del servicio detrás de nginx, sin sesión en memoria. PostgreSQL primaria con
réplica en espera activa por *streaming*; los reportes leen de la réplica.
**Consecuencias:** (+) Tolera la caída de una copia y escala en matrícula. (−) Requiere monitoreo y un
procedimiento para promover la réplica.

## ADR-008 · Procesos pesados y programados en un trabajador aparte
**Estado:** aceptada (solo diseño).
**Contexto:** el cierre, los reportes y los procesos de vencimiento no deben afectar a las reservas.
**Decisión:** un contenedor trabajador ejecuta CU-16 (día 1), CU-20, CU-21 y CU-22 con un programador
(cron dentro del contenedor). La lógica está en el dominio y se prueba con reloj falso; el programador
solo la dispara.
**Consecuencias:**
- (+) El trabajo pesado no compite con las copias que atienden usuarios.
- (−) Los procesos deben ser idempotentes. Además, el dominio evalúa la vigencia con el `Reloj`, de modo
  que, aunque el proceso se atrase, una reserva vencida ya no bloquea la máquina.

## ADR-009 · Cierre idempotente: guardar antes de generar el archivo
**Estado:** aceptada.
**Decisión:**
- Si el mes ya está cerrado, no se recalcula: se recupera el cierre guardado.
- El cierre se guarda antes de generar el archivo y el archivo se genera siempre desde el cierre guardado.
- Si la generación falla, volver a pedir el cierre regenera el archivo sin recalcular (E2 y E6 del contrato 3).
**Consecuencias:** (+) Reintentos seguros. (−) No hay un sistema de entregas ni de acuses (fuera del alcance).

## ADR-010 · Turnos que cruzan la medianoche
**Estado:** aceptada, con el supuesto 4 de los acuerdos (el enunciado no fija un horario de cierre).
**Decisión:**
- Se permiten.
- La disponibilidad se valida por tramo diario (`dividir_por_dia`). Como `BloqueDisponibilidad` no puede
  terminar a las 24:00, un bloque que termina a las 23:59 cubre hasta la medianoche.
- El tope se reparte por semana (`dividir_por_semana`).
**Consecuencias:** si el profesor indica que los laboratorios cierran antes de la medianoche, se retira
esa convención sin afectar el resto.

## ADR-011 · Frontend desacoplado sin framework
**Estado:** aceptada.
**Decisión:** HTML, CSS y JavaScript sin dependencias, con datos simulados claramente identificados, sin
API REST ni conexión a la base de datos.
**Consecuencias:** (+) Se abre con cualquier servidor estático. (−) Las reglas se simulan en JavaScript y
deben mantenerse alineadas con los contratos.

## ADR-012 · Funciones de aptitud con análisis sintáctico dentro de pytest
**Estado:** aceptada.
**Decisión:** dos verificadores basados en `ast`. El primero comprueba la regla de dependencia entre capas;
el segundo, que `domain` no use red, archivos ni reloj real. Corren con la suite y cada uno tiene su
prueba de violación plantada.
**Consecuencias:** (+) Sin falsos positivos por comentarios o docstrings. (−) No detectan importaciones
dinámicas construidas con cadenas.
**Alternativa:** `import-linter`, descartada para no agregar dependencias.

## ADR-013 · Los marcajes incompletos bloquean el cierre
**Estado:** aceptada.
**Contexto:** un mes cerrado no se corrige; una entrada sin salida no permite saber las horas reales.
**Decisión:** el cierre se rechaza con la lista de asistentes afectados y no guarda nada. El coordinador
corrige el marcaje (CU-19, solo diseño) y vuelve a cerrar.

## ADR-014 · Reglas de pago que el enunciado no define
**Estado:** aceptada (aprobada por el equipo el 27/11/2026).
**Decisión:**
- Las horas sobre el tope se determinan en orden cronológico dentro de cada semana.
- Un marcaje que cruza el fin de mes se divide por calendario.
- Si una hora es nocturna y de fin de semana, recibe un solo recargo. El recargo se evalúa por minuto.
**Consecuencias:** cada regla está aislada en `CalculadoraCierreMensual`; cambiarla afecta un solo módulo
y sus pruebas PC2 y PC3.