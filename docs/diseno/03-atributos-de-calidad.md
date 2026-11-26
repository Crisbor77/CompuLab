# 3. Atributos de calidad

Cada atributo se expresa como un escenario: fuente, estímulo, entorno, artefacto, respuesta y
medida. Las tácticas remiten a las decisiones de la [sección 6](06-adr.md). Las medidas son
objetivos de diseño que el equipo propone: el enunciado pide «rápido» y «alta disponibilidad» sin
fijar números.

## 3.1 Rendimiento (RNF-01)

| Elemento | Escenario |
|---|---|
| Fuente | 300 estudiantes durante la primera semana de clases |
| Estímulo | Consultan el plano de máquinas y reservan al mismo tiempo |
| Entorno | Carga pico de matrícula; el Centro de Cómputo tiene la red cargada |
| Artefacto | Servicio de reservas y base de datos |
| Respuesta | Cada reserva se valida y se confirma o rechaza con su motivo |
| Medida | 95 % de las solicitudes en menos de 500 ms; ninguna en más de 2 s |

**Tácticas:**
- Varias copias del servicio sin estado detrás de un balanceador (ADR-007).
- Las consultas de cada caso de uso traen solo la ventana necesaria; por ejemplo, las semanas que toca el turno.
- Índices GiST sobre los rangos de tiempo (sección 15).
- Los reportes leen de la réplica.

## 3.2 Disponibilidad (RNF-02)

| Elemento | Escenario |
|---|---|
| Fuente | El cierre de mes, un reporte pesado o la caída de un contenedor |
| Estímulo | Consume CPU y conexiones, o deja de responder |
| Entorno | Día 1 del mes en horario lectivo |
| Artefacto | Sistema completo |
| Respuesta | Reservas, marcajes y horarios siguen funcionando; el contenedor caído se reemplaza solo |
| Medida | Disponibilidad mensual de 99,5 % en horario de laboratorio; el cierre no aumenta en más de 20 % el tiempo de respuesta de las reservas |

**Tácticas:**
- Los procesos pesados (cierre, reportes, procesos programados) corren en un contenedor trabajador aparte (ADR-008).
- Réplica de PostgreSQL en espera activa (*hot standby*).
- Comprobaciones de salud y reinicio automático de contenedores.
- El cierre es idempotente: se puede repetir sin efectos dobles (ADR-009).

## 3.3 Integridad de las reglas (RNF-04)

| Elemento | Escenario |
|---|---|
| Fuente | Dos coordinadores, o dos estudiantes |
| Estímulo | Asignan turnos al mismo asistente, o reservan la misma máquina, al mismo tiempo |
| Entorno | Operación normal con varias copias del servicio |
| Artefacto | Casos de uso CU-05 y CU-12, y base de datos |
| Respuesta | Solo una operación se confirma; la otra recibe el motivo del rechazo |
| Medida | Cero traslapes, cero topes superados y cero reservas dobles en la base de datos |

**Tácticas:**
- Restricciones de exclusión de PostgreSQL para los traslapes.
- Bloqueo de la fila del asistente o del estudiante (`SELECT … FOR UPDATE`) mientras se valida el tope (ADR-006).
- Las reglas viven en el dominio y se validan antes de persistir.

## 3.4 Modificabilidad (RNF-03)

| Elemento | Escenario |
|---|---|
| Fuente | La Coordinación de Soporte |
| Estímulo | Cambia las tarifas o el porcentaje de recargo a mitad de semestre, sin aviso |
| Entorno | Sistema en producción |
| Artefacto | Configuración de tarifas |
| Respuesta | Se registra una nueva versión con fecha de vigencia, sin cambiar código ni redesplegar; los cierres anteriores no cambian |
| Medida | El cambio se hace en menos de 5 minutos desde la pantalla de configuración |

**Tácticas:** `TarifasVigentes` con vigencia y el puerto `ConfiguracionTarifas`; el cierre guarda una
instantánea de las tarifas que usó (ADR-005).

**Otro escenario de modificabilidad:** cambiar el formato del archivo para Becas solo exige un
adaptador nuevo de `GeneradorArchivoBecas`, sin tocar el dominio.

## 3.5 Exactitud y auditabilidad (RNF-05)

| Elemento | Escenario |
|---|---|
| Fuente | Becas o un asistente |
| Estímulo | Cuestionan el pago de un mes ya cerrado |
| Artefacto | `CierreMensual` guardado |
| Respuesta | Se muestra el cierre con sus minutos, tarifas, recargo y topes usados, idéntico al original |
| Medida | Volver a pedir el cierre devuelve el mismo resultado (E2 del contrato 3); montos exactos al céntimo |

**Tácticas:** `Decimal` con una sola regla de redondeo (ADR-004), cierre inmutable con instantánea, marcajes
como única fuente de horas y bloqueo del cierre si hay entradas sin salida (ADR-013).

## 3.6 Usabilidad (RNF-06)

| Elemento | Escenario |
|---|---|
| Fuente | Un estudiante desde el celular |
| Estímulo | Intenta reservar en una franja en que el laboratorio estará cerrado |
| Respuesta | Ve antes de enviar qué regla no se cumple y cómo corregirla |
| Medida | Puede completar una reserva válida en menos de 1 minuto sin ayuda |

**Tácticas:** reglas visibles en vivo, mensajes que explican cómo corregir, diseño adaptable y accesible
(ver la [sección 14](14-ux-ui.md)).

## 3.7 Capacidad de prueba (RNF-07)

| Elemento | Escenario |
|---|---|
| Fuente | Un integrante del equipo |
| Estímulo | Cambia una regla de negocio |
| Respuesta | Las pruebas del contrato detectan cualquier poscondición o extensión rota |
| Medida | La suite completa corre en menos de 5 segundos, sin base de datos ni red (hoy: 303 pruebas en menos de 1 s) |

**Tácticas:**
- Puertos `Protocol` inyectados y adaptadores en memoria.
- Reloj falso para las reglas que dependen del tiempo.
- Funciones de aptitud que vigilan la arquitectura (ADR-012).

## 3.8 Seguridad

| Elemento | Escenario |
|---|---|
| Fuente | Un coordinador de laboratorio |
| Estímulo | Intenta modificar el horario de otro laboratorio |
| Respuesta | El sistema rechaza la operación; solo el coordinador de soporte ve y modifica todos |
| Medida | 100 % de las operaciones de horario pasan por la autorización por rol y laboratorio |

**Tácticas:** autenticación delegada al directorio institucional (CU-23) y autorización por rol y laboratorio
en la capa de aplicación. Se diseña, pero no se programa.
