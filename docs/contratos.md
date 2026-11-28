# Contratos de los tres casos de uso

Parte del documento de diseño (acuerdos, §4.1 y §6.1). Cada prueba lleva en su nombre el
código que cubre (`test_asignar_turno_pc1_...`, `test_reservar_maquina_e3_...`,
`test_cerrar_mes_pc2_...`).

**Estado:** aprobado por el equipo el 27/11/2026. El enunciado no define seis reglas (reserva
activa a la vez, franja en el pasado, atribución al mes, tope semanal, recargo y redondeo); el
equipo las interpretó y las aprobó, y cada una se indica en su lugar. Si alguna cambia, se
actualiza este documento antes que el código.

Convenciones comunes:

- Todas las fechas y horas están en `America/Costa_Rica` (UTC-6), con precisión de minutos.
- La autenticación y la autorización por roles (directorio institucional) quedan fuera del núcleo
  ejecutable: se diseñan, pero no se programan. Por eso aparecen como precondición.
- Las extensiones lanzan una excepción con el motivo y **no persisten nada**: el estado de los
  repositorios queda igual que antes de ejecutar el caso de uso.
- Errores de aplicación: `application/errores.py`. Reglas de negocio: `domain/excepciones.py`.

---

## 1. Asignar turno

| | |
|---|---|
| **Actor** | Coordinador de laboratorio (solo su laboratorio) o coordinador de soporte (cualquiera) |
| **Caso de uso** | `application/casos_de_uso/asignar_turno.py` → `AsignarTurno.ejecutar(SolicitudAsignarTurno)` |
| **Entrada** | `laboratorio_id`, `asistente_id`, `inicio`, `fin`, `aceptacion_expresa` (por defecto `False`) |
| **Salida** | `TurnoAsignado`: `turno_id`, `laboratorio_id`, `asistente_id`, `inicio`, `fin`, `aceptado_fuera_de_disponibilidad` |

**Precondiciones**

1. El actor está autenticado y autorizado para modificar el horario de ese laboratorio
   (verificado fuera del núcleo).
2. El asistente fue admitido: tiene categoría, semestre, disponibilidad declarada y al menos un
   tope semanal registrado.

**Flujo principal**

1. El actor indica laboratorio, asistente, inicio y fin; y, si el bloque no estaba en la
   disponibilidad declarada, si el asistente lo aceptó expresamente.
2. El sistema construye la franja `[inicio, fin)`.
3. El sistema obtiene el laboratorio.
4. El sistema obtiene el asistente.
5. El sistema verifica que el asistente esté activo y que la franja esté dentro de su semestre.
6. El sistema verifica que cada tramo diario de la franja esté en la disponibilidad declarada. Un
   turno que cruza la medianoche se divide por día; un bloque que termina a las 23:59 cubre hasta
   la medianoche. Si algún tramo no está declarado, continúa solo si hay aceptación expresa.
7. El sistema carga los turnos del asistente, de cualquier laboratorio o campus, de todas las
   semanas que toca la franja.
8. El sistema crea el `Turno` con un identificador nuevo y exactamente un asistente responsable.
9. El sistema verifica que el turno no se traslape con ningún otro turno del asistente.
10. El sistema verifica, para cada semana que toca el turno (un turno que cruza de semana reparte
    sus minutos entre ambas), que los minutos asignados no superen el tope vigente de esa semana
    (`Asistente.tope_para`). Igualar el tope está permitido.
11. El sistema guarda el turno y devuelve `TurnoAsignado`.

No se persiste nada antes de completar todas las validaciones.

**Poscondiciones**

- **PC1.** Existe un `Turno` nuevo, con identificador propio, para el laboratorio, el asistente y la
  franja solicitados, con exactamente un asistente responsable.
- **PC2.** El turno quedó guardado en el repositorio de turnos y se devuelve su `TurnoAsignado`.
- **PC3.** El asistente no tiene turnos traslapados en ningún laboratorio ni campus.
- **PC4.** En cada semana que toca el turno, los minutos asignados al asistente son menores o iguales
  a su tope vigente para esa semana.
- **PC5.** Cada tramo diario del turno está en la disponibilidad declarada del asistente; si no lo
  está, el turno queda registrado con `aceptado_fuera_de_disponibilidad = True`.

**Extensiones**

| Código | Condición (paso) | Resultado |
|---|---|---|
| **E1** | La franja es inválida: fin no posterior al inicio, valores que no son fecha y hora, sin zona horaria o en otra zona, o con segundos (2) | `FranjaInvalida` |
| **E2** | El laboratorio no existe (3) | `LaboratorioNoEncontrado` |
| **E3** | El asistente no existe (4) | `AsistenteNoEncontrado` |
| **E4** | El asistente renunció o fue dado de baja (5) | `AsistenteInactivo` |
| **E5** | La franja está fuera del semestre del asistente (5) | `AsistenteInactivo` |
| **E6** | Algún tramo no está en la disponibilidad declarada y no hay aceptación expresa (6) | `BloqueNoDeclarado` |
| **E7** | El turno se traslapa con otro turno del asistente, del mismo o de otro laboratorio o campus (9) | `TraslapeDeTurnos`, con los turnos en conflicto |
| **E8** | En alguna semana que toca el turno se superaría el tope vigente (10) | `TopeSemanalExcedido`, con la semana, el total y el tope |
| **E9** | Alguna semana que toca el turno no tiene un tope vigente registrado (10) | `SinTopeVigente` |

**Notas**

- Los turnos que cruzan la medianoche se permiten según el supuesto 4 de los acuerdos (§4.5 y §8):
  el enunciado no fija un horario de cierre de los laboratorios.
- La concurrencia (dos coordinadores asignando a la vez) se resuelve en la base de datos con
  restricciones de exclusión y bloqueo de la fila del asistente (§4.10); no se programa.

---

## 2. Reservar máquina

| | |
|---|---|
| **Actor** | Estudiante de la Escuela |
| **Caso de uso** | `application/casos_de_uso/reservar_maquina.py` → `ReservarMaquina.ejecutar(SolicitudReservarMaquina)` |
| **Entrada** | `estudiante_id`, `maquina_id`, `inicio`, `fin` |
| **Salida** | `ReservaRegistrada`: `reserva_id`, `estudiante_id`, `maquina_id`, `laboratorio_id`, `inicio`, `fin`, `presentarse_antes_de` |

**Definiciones**

- **Estados de `Reserva`:** `ACTIVA`, `VENCIDA` (no se presentó a tiempo) y `CANCELADA` (máquina
  fuera de servicio o turno caído; ese flujo se diseña, pero no se programa).
- **Reserva vigente en un instante `t`:** está `ACTIVA`, `t < fin` y no venció por inasistencia
  en `t`.
- **Vencimiento por inasistencia:** el estudiante puede presentarse mientras `t < inicio + 15 min`.
  Si en `t >= inicio + 15 min` no se presentó, la reserva está vencida: al cumplirse exactamente
  los 15 minutos ya no es vigente y la máquina queda disponible. La lógica se evalúa con el `Reloj`
  inyectado; el proceso programado que la dispara no se implementa.
- **Una reserva activa a la vez:** literal del enunciado. El estudiante no puede tener otra reserva
  vigente en el momento de reservar, aunque sea en otra franja. La guía de
  implementación mencionaba «otra activa que se solape temporalmente»; el equipo aprobó la
  lectura literal del enunciado.
- **Horas de la semana:** suma de la duración de las reservas del estudiante que no están vencidas
  ni canceladas, repartida por semana calendario (lunes a domingo).

**Precondiciones**

1. El estudiante está autenticado como estudiante de la Escuela (directorio institucional, fuera
   del núcleo).

**Flujo principal**

1. El estudiante indica la máquina y la franja.
2. El sistema construye la franja `[inicio, fin)`.
3. El sistema verifica que la franja no haya empezado según el `Reloj`.
4. El sistema verifica que la franja no dure más de dos horas.
5. El sistema obtiene la máquina y verifica que esté en servicio.
6. El sistema verifica, con la consulta compartida de apertura, que el laboratorio de la máquina
   esté abierto durante toda la franja (turnos que la cubren sin huecos).
7. El sistema verifica que el estudiante no tenga otra reserva vigente.
8. El sistema verifica que, con la nueva, el estudiante no supere seis horas reservadas en ninguna
   semana que toca la franja.
9. El sistema verifica que la máquina no tenga otra reserva vigente que se traslape con la franja.
10. El sistema crea la `Reserva` en estado `ACTIVA`, la guarda y devuelve `ReservaRegistrada`.

**Poscondiciones**

- **PC1.** Existe una `Reserva` nueva en estado `ACTIVA` para el estudiante, la máquina y la franja
  solicitados.
- **PC2.** La reserva quedó guardada en el repositorio de reservas.
- **PC3.** La máquina queda ocupada durante la franja: otra reserva traslapada sobre ella se rechaza.
- **PC4.** El estudiante queda con exactamente una reserva vigente.
- **PC5.** Las horas reservadas del estudiante no superan seis en ninguna semana.
- **PC6.** La reserva indica el límite para presentarse (`inicio + 15 min`); si no se presenta antes,
  deja de ser vigente y la máquina vuelve a estar disponible.

**Extensiones**

| Código | Condición (paso) | Resultado |
|---|---|---|
| **E1** | La franja es inválida (2) | `FranjaInvalida` |
| **E2** | La franja ya empezó o está en el pasado (3) | `FranjaEnElPasado` |
| **E3** | La franja dura más de dos horas (4) | `DuracionMaximaExcedida` |
| **E4** | La máquina no existe (5) | `MaquinaNoEncontrada` |
| **E5** | La máquina está fuera de servicio (5) | `MaquinaFueraDeServicio` |
| **E6** | El laboratorio no está abierto durante toda la franja (6) | `LaboratorioCerrado` |
| **E7** | El estudiante ya tiene otra reserva vigente (7) | `ReservaActivaExistente` |
| **E8** | Con la nueva reserva superaría seis horas en alguna semana (8) | `HorasSemanalesExcedidas` |
| **E9** | La máquina ya tiene otra reserva vigente traslapada (9) | `MaquinaOcupada` |

**Operación asociada: presentarse o vencer (lógica temporal, sin programador)**

- `Reserva.registrar_presentacion(t)`: válida si la reserva está `ACTIVA` y `inicio <= t < inicio +
  15 min`.
- `Reserva.vencer_si_corresponde(t)`: si está `ACTIVA`, no se presentó y `t >= inicio + 15 min`,
  pasa a `VENCIDA`.
- Se prueban los instantes `inicio + 14 min`, `inicio + 15 min` e `inicio + 16 min`.

---

## 3. Cerrar mes

| | |
|---|---|
| **Actor** | Proceso del día 1 de cada mes (programador fuera del núcleo) o el coordinador de soporte, que lo dispara |
| **Caso de uso** | `application/casos_de_uso/cerrar_mes.py` → `CerrarMes.ejecutar(PeriodoMensual)` |
| **Entrada** | El `PeriodoMensual` que se cierra |
| **Salida** | `ResultadoCierre`: el `CierreMensual` guardado, el archivo generado e indicación de si fue recalculado o recuperado |

**Reglas de cálculo**

- **Fuente:** solo las marcas reales de entrada y salida (`Marcaje`), no el horario planificado.
- **Atribución al mes (acuerdos §4.9):** un marcaje que cruza el fin de mes se divide
  por calendario; cada mes paga los minutos que caen dentro de él.
- **Tope semanal (acuerdos §4.7):** por semana calendario, los minutos trabajados se
  ordenan cronológicamente. Se pagan los primeros hasta el tope vigente de esa semana
  (`Asistente.tope_para`); los restantes quedan registrados como **no pagables**. Las semanas que
  empiezan en el mes anterior consideran los minutos ya trabajados en ese mes. El orden
  cronológico garantiza que cerrar un mes nunca depende del mes siguiente.
- **Tarifa:** la de la categoría del asistente, tomada de `ConfiguracionTarifas.vigentes_en(fecha)`
  para la fecha de cada minuto trabajado.
- **Recargo (acuerdos §4.6):** un minuto lleva recargo si su marcaje pertenece a un turno
  que empieza a las 18:00 o después, **o** si el minuto cae en sábado o domingo. Si cumple ambas
  condiciones, se aplica **un solo** recargo, sin acumular. Granularidad: minuto.
- **Monto:** `Σ minutos pagables × tarifa_por_hora / 60 × (1 + porcentaje_recargo si aplica)`,
  calculado con `Decimal` sin redondeos intermedios.
- **Redondeo:** solo al final, por asistente, a 2 decimales con `ROUND_HALF_UP`.
- **Instantánea:** el cierre guarda las tarifas, el recargo y los topes que usó.

**Precondiciones**

1. El periodo ya terminó: `Reloj.ahora()` es posterior o igual al primer día del mes siguiente a
   las 00:00.

**Flujo principal**

1. Se solicita el cierre del periodo.
2. El sistema verifica que el periodo haya terminado.
3. El sistema verifica que el periodo no esté cerrado.
4. El sistema carga los marcajes desde el lunes de la semana que contiene el día 1 hasta el fin del
   mes.
5. El sistema verifica que no haya marcajes incompletos (entrada sin salida).
6. Para cada asistente con minutos en el mes, obtiene el asistente, los turnos de sus marcajes y
   las tarifas vigentes, y calcula minutos trabajados, pagables, no pagables, con recargo y monto.
7. El sistema crea el `CierreMensual` con las líneas por asistente, la instantánea de parámetros y
   la fecha de cierre (`Reloj`).
8. El sistema guarda el cierre.
9. El sistema avisa al coordinador de soporte, por el `Notificador`, de los asistentes con minutos
   no pagables.
10. El sistema genera el archivo para Becas desde el cierre guardado (`GeneradorArchivoBecas`) y
    devuelve el resultado.

**Poscondiciones**

- **PC1.** Existe un `CierreMensual` del periodo, con una línea por asistente con minutos en el mes:
  minutos trabajados según sus marcajes, pagables, no pagables, con recargo, categoría, tarifa y
  monto.
- **PC2.** El monto de cada línea aplica la tarifa vigente de su categoría y un único recargo a los
  minutos nocturnos o de fin de semana, con `Decimal` y la regla de redondeo única.
- **PC3.** Los minutos por encima del tope semanal quedan registrados como no pagables y no se pagan.
- **PC4.** El cierre guarda la instantánea de tarifas, recargo y topes usados; cambiarlos después no
  lo altera.
- **PC5.** El cierre quedó guardado **antes** de generar el archivo.
- **PC6.** El archivo para Becas se generó a partir del cierre guardado.
- **PC7.** El coordinador de soporte fue notificado de cada asistente con minutos no pagables.

**Extensiones**

| Código | Condición (paso) | Resultado |
|---|---|---|
| **E1** | El periodo no ha terminado (2) | `PeriodoNoTerminado`; no se guarda nada |
| **E2** | El periodo ya está cerrado (3) | No se recalcula: se recupera el cierre guardado, se genera de nuevo el archivo desde él y se devuelve con indicación de «recuperado» |
| **E3** | Hay marcajes con entrada sin salida (5) | `MarcajesIncompletos`, con la lista de asistentes afectados; no se guarda ningún cierre |
| **E4** | Un marcaje referencia un asistente o un turno inexistente, o el asistente no tiene tope vigente para una semana con minutos trabajados (6) | `DatosInconsistentes`; no se guarda nada |
| **E5** | No hay tarifas vigentes para alguna fecha con minutos trabajados (6) | `SinTarifaVigente`; no se guarda nada |
| **E6** | Falla la generación del archivo (10) | El cierre sigue guardado; se informa `FalloGeneracionArchivo`. Al volver a solicitar el cierre se aplica E2: se genera el archivo sin recalcular |

**Pendientes**

- **Formato del archivo:** depende del supuesto 3 de los acuerdos (Becas y Planilla son el mismo
  destino). `GeneradorArchivoBecas` aísla el formato; el adaptador del núcleo genera un archivo
  provisional en memoria y **no** se declara como formato institucional.
- Un mes cerrado no se corrige: los errores se arreglan fuera del sistema y se deja constancia (se
  diseña).