# Modelo de dominio (núcleo ejecutable)

Parte del documento de diseño (acuerdos v1.2, §6.1). Describe las entidades compartidas
implementadas en `domain/entidades/`, sus invariantes y estados. `Reserva` y `CierreMensual` se
agregaron con sus casos de uso.

## Convenciones

- Atributos privados (`__slots__` con prefijo `_`) expuestos con propiedades de solo lectura.
- Invariantes en el constructor: datos mal formados → `ValueError`.
- Reglas de negocio incumplidas → excepciones de `domain/excepciones.py` (base `ErrorDeDominio`).
- Identidad por identificador (`__eq__`/`__hash__` sobre `id`). Ninguna entidad consulta repositorios.

## Zona horaria y tiempo

- Zona única `America/Costa_Rica` (UTC-6, sin horario de verano), en `domain/zona_horaria.py`.
- El dominio **no** carga la base de zonas (sería acceso a archivos): solo exige que las fechas
  tengan desfase UTC-6. Adaptadores y pruebas construyen las fechas con
  `ZoneInfo("America/Costa_Rica")`; la dependencia `tzdata` provee esa base en Windows.
- `dividir_por_dia(franja)` (`domain/objetos_de_valor/division_por_dia.py`) complementa
  `FranjaHoraria.dividir_por_semana` sin modificar el objeto de valor.

## Entidades

| Entidad | Atributos | Invariantes | Comportamiento |
|---|---|---|---|
| `Asistente` | `id`, `nombre`, `categoria` (`Categoria.A`/`B`), `semestre`, `disponibilidad` (bloques), `topes` (versiones), `estado` | id y nombre no vacíos; tipos correctos; al menos un tope registrado | `esta_activo()`, `esta_activo_durante(franja)`, `tiene_disponible(franja)`, `verificar_puede_recibir(franja, aceptacion_expresa)`, `tope_para(semana)`, `corregir_tope(tope)` |
| `Turno` | `id`, `laboratorio_id`, `asistente_id`, `franja`, `aceptado_fuera_de_disponibilidad` (contrato 1, PC5) | un único asistente obligatorio; laboratorio obligatorio; inicio < fin (lo da `FranjaHoraria`); franja en UTC-6 | `traslapa_con(otro)`, `tramos_por_dia()`, `minutos_por_semana()`, `es_responsable()`, `es_del_laboratorio()` |
| `Laboratorio` | `id`, `nombre`, `campus` | textos no vacíos | `esta_abierto_en(franja, turnos)` |
| `Maquina` | `id`, `laboratorio_id`, `estado` | textos no vacíos; estado válido | `esta_en_servicio()`, `pertenece_a()`, `verificar_reservable()`, `marcar_fuera_de_servicio()`, `marcar_reparada()` |
| `Reserva` | `id`, `estudiante_id`, `maquina_id`, `laboratorio_id`, `franja`, `estado`, `presentada_en` (opcional) | UTC-6; duración ≤ 2 h; presentación solo en `[inicio, inicio + 15 min)` y nunca en una vencida | `verificar_que_no_empezo()`, `verificar_duracion()`, `limite_presentacion`, `esta_vigente_en(t)`, `vencio_por_inasistencia_en(t)`, `cuenta_para_horas_semanales_en(t)`, `registrar_presentacion(t)`, `vencer_si_corresponde(t)`, `cancelar()` |
| `CierreMensual` | `periodo`, `cerrado_en`, `lineas` (`LineaCierre`), `tarifas_usadas`, `topes_usados` (`TopeAplicado`) | inmutable; se cierra desde el día 1 del mes siguiente; una línea por asistente; si hay líneas, guarda las tarifas usadas | `verificar_periodo_terminado()`, `linea_de()`, `total_a_pagar()`, `lineas_con_minutos_no_pagables()` |
| `LineaCierre` | `asistente_id`, `categoria`, minutos trabajados / pagables / no pagables / con recargo, `monto`, `tarifas_aplicadas` | inmutable; pagables + no pagables = trabajados; recargo ≤ pagables; monto redondeado a céntimos | `tiene_minutos_no_pagables()` |
| `Marcaje` | `id`, `asistente_id`, `turno_id`, `entrada`, `salida` (opcional) | UTC-6; precisión de minutos; salida > entrada | `esta_completo()`, `registrar_salida()`, `franja_trabajada()`, `minutos_trabajados()` |

## Estados

- `EstadoAsistente`: `ACTIVO`, `RENUNCIO`, `DADO_DE_BAJA`. Solo `ACTIVO`, y con la franja dentro de
  su `Semestre`, puede recibir turnos. Las transiciones (renuncia, baja) están fuera del alcance
  ejecutable; el estado se recibe en el constructor.
- `EstadoMaquina`: `EN_SERVICIO`, `FUERA_DE_SERVICIO`. Solo una máquina en servicio es reservable.
- `Marcaje`: incompleto (entrada sin salida) o completo.
- `EstadoReserva`: `ACTIVA`, `VENCIDA` (no se presentó dentro de los 15 minutos), `CANCELADA`
  (máquina fuera de servicio o turno caído; flujo solo diseñado). La vigencia se evalúa con el
  instante del `Reloj`, así que una reserva vencida libera la máquina aunque ningún proceso la haya
  marcado todavía como `VENCIDA`.

## Decisiones

1. **Tope semanal (§4.7):** `tope_para(semana)` toma la versión con mayor `aplica_desde_semana` ≤
   semana; en empate, la de `registrado_en` más reciente. Sin versión aplicable → `SinTopeVigente`.
2. **Turnos que cruzan la medianoche (§4.5):** la disponibilidad se verifica por tramo diario. Como
   `BloqueDisponibilidad` no puede terminar a las 24:00, **un bloque que termina a las 23:59 significa
   «hasta el fin del día»** y cubre un tramo que termina exactamente a la medianoche siguiente.
   La regla vive en `Asistente`; el objeto de valor no cambia.
3. **Apertura del laboratorio:** abierto en una franja si sus turnos la cubren sin huecos; varios
   turnos contiguos mantienen la apertura continua.
4. **Marcajes:** un registro por par entrada/salida, ligado al turno (necesario para el recargo por
   turnos que empiezan desde las 18:00). Precisión de minutos: el adaptador que captura la marca
   descarta los segundos.
5. **Servicio de asignación** (`domain/servicios/asignacion_turnos.py`): recibe los turnos ya
   cargados; valida traslapes con cualquier turno del asistente (cualquier laboratorio o campus) y,
   en cada semana que toca el turno nuevo, que el total no supere el tope (igualar el tope se permite).
6. **Servicio de reservas** (`domain/servicios/reservas_maquinas.py`): recibe las reservas ya
   cargadas y el instante actual; valida una sola reserva vigente por estudiante, un máximo de seis
   horas por semana (sin contar vencidas ni canceladas) y que la máquina no tenga otra reserva
   vigente traslapada.
7. **Calculadora del cierre** (`domain/servicios/cierre_mensual.py`): aplica las reglas de cálculo
   del contrato 3. Trabaja por tramos diarios de cada marcaje, desde el lunes de la semana del día
   1 hasta el fin del mes. Paga en orden cronológico hasta el tope semanal, aplica un único recargo
   (turno desde las 18:00 o fin de semana), acumula `minutos × tarifa × factor` con `Decimal` y
   divide entre 60 y redondea (`ROUND_HALF_UP`, céntimos) una sola vez por asistente.
