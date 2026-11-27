# Puertos y adaptadores (núcleo ejecutable)

Parte del documento de diseño (acuerdos v1.2, §6.1). Los puertos son `Protocol` pequeños
(`@runtime_checkable`) en `domain/puertos/`; los adaptadores en memoria viven en
`infrastructure/adaptadores/en_memoria/`. Ningún puerto depende de un adaptador y no hay
conexión a PostgreSQL. Los casos de uso reciben los puertos por inyección.

## Puertos

| Archivo | Puerto | Métodos | Lo usa |
|---|---|---|---|
| `comunes.py` | `Reloj` | `ahora() -> datetime` (America/Costa_Rica) | reservar, cerrar |
| `comunes.py` | `Notificador` | `notificar(destinatario_id: str, mensaje: str) -> None` | reservar, cerrar |
| `comunes.py` | `RepositorioAsistentes` | `obtener(asistente_id) -> Asistente \| None` | asignar, cerrar |
| `comunes.py` | `RepositorioLaboratorios` | `obtener(laboratorio_id) -> Laboratorio \| None` | asignar, reservar |
| `asignacion_turnos.py` | `RepositorioTurnos` | `siguiente_identificador() -> str`; `turnos_de_asistente_en(asistente_id, franja) -> tuple[Turno, ...]`; `guardar(turno) -> None` | asignar |
| `reservas_maquinas.py` | `RepositorioMaquinas` | `obtener(maquina_id) -> Maquina \| None` | reservar |
| `reservas_maquinas.py` | `ConsultaAperturaLaboratorio` | `laboratorio_abierto_en(laboratorio_id, franja) -> bool` | reservar |
| `reservas_maquinas.py` | `RepositorioReservas` | `siguiente_identificador() -> str`; `reservas_activas_de_estudiante(estudiante_id)`; `reservas_de_estudiante_en(estudiante_id, franja)`; `reservas_de_maquina_en(maquina_id, franja)` (todas `-> tuple[Reserva, ...]`); `guardar(reserva) -> None` | reservar |
| `cierre_mensual.py` | `RepositorioMarcajes` | `marcajes_en(franja) -> tuple[Marcaje, ...]` | cerrar |
| `cierre_mensual.py` | `ConsultaTurnos` | `obtener(turno_id) -> Turno \| None` | cerrar |
| `cierre_mensual.py` | `ConfiguracionTarifas` | `vigentes_en(fecha) -> TarifasVigentes \| None` | cerrar |
| `cierre_mensual.py` | `RepositorioCierres` | `obtener(periodo) -> CierreMensual \| None`; `guardar(cierre) -> None` (un periodo cerrado no se reemplaza) | cerrar |
| `cierre_mensual.py` | `GeneradorArchivoBecas` | `generar(cierre) -> ArchivoBecas` (`nombre`, `contenido`) | cerrar |

Semántica:

- `obtener` devuelve `None` si no existe; el caso de uso decide la extensión del contrato.
- `turnos_de_asistente_en` incluye turnos de **cualquier laboratorio o campus** que se traslapan
  con la franja, ordenados por inicio. El caso de uso pide las semanas completas que toca el turno
  nuevo, con lo que obtiene lo necesario para traslapes y tope.
- `laboratorio_abierto_en` es `True` si los turnos del laboratorio cubren toda la franja sin huecos
  (regla en `Laboratorio.esta_abierto_en`); `False` si no o si el laboratorio no existe.
- `marcajes_en` devuelve los completos que se traslapan con la franja y los incompletos cuya
  entrada es anterior al fin de la franja (para poder bloquear el cierre), ordenados por entrada.
- `vigentes_en` aplica la versión con mayor `vigente_desde` ≤ fecha; en empate, la registrada más
  recientemente (`seleccionar_tarifas_vigentes`, en el dominio).

- `reservas_activas_de_estudiante` devuelve las reservas en estado `ACTIVA` de cualquier fecha; la
  vigencia en el instante actual la decide `Reserva.esta_vigente_en(ahora)`. Las consultas por franja
  devuelven reservas en cualquier estado que se traslapan con ella, ordenadas por inicio.

- `GeneradorArchivoBecas` recibe siempre un cierre ya guardado y aísla el formato del archivo. El
  formato institucional no está definido (supuesto 3 de los acuerdos: Becas y Planilla son el mismo destino).

## `TarifasVigentes`

Objeto de valor nuevo (`domain/objetos_de_valor/tarifas_vigentes.py`), inmutable y con atributos
privados: `vigente_desde`, `registrado_en`, una tarifa `Decimal` positiva por cada `Categoria` y
`porcentaje_recargo` (`Decimal` ≥ 0, expresado como fracción: `0.25` = 25 %). Cómo se aplica el
recargo y el redondeo se fijan en el contrato de «Cerrar mes».

## Adaptadores

| Adaptador | Implementa | Notas |
|---|---|---|
| `RepositorioAsistentesEnMemoria` | `RepositorioAsistentes` | `guardar` para preparar datos |
| `RepositorioLaboratoriosEnMemoria` | `RepositorioLaboratorios` | |
| `RepositorioTurnosEnMemoria` | `RepositorioTurnos`, `ConsultaTurnos` | identificadores `T-0001`…; `turnos_de_laboratorio_en` para la apertura |
| `RepositorioMaquinasEnMemoria` | `RepositorioMaquinas` | `de_laboratorio` como ayuda para demos |
| `RepositorioMarcajesEnMemoria` | `RepositorioMarcajes` | |
| `RepositorioReservasEnMemoria` | `RepositorioReservas` | identificadores `R-0001`…; `obtener` como ayuda |
| `RepositorioCierresEnMemoria` | `RepositorioCierres` | rechaza un segundo cierre del mismo periodo, como una restricción única |
| `GeneradorArchivoBecasEnMemoria` | `GeneradorArchivoBecas` | CSV **provisional** en memoria (`becas_AAAA-MM_PROVISIONAL.csv`); no escribe en disco |
| `ConfiguracionTarifasEnMemoria` | `ConfiguracionTarifas` | delega la selección al dominio |
| `ConsultaAperturaEnMemoria` | `ConsultaAperturaLaboratorio` | carga laboratorio y turnos; la regla es del dominio |
| `RelojFalso` | `Reloj` | hora fija; `fijar`, `avanzar` |
| `RelojSistema` (`infrastructure/adaptadores/`) | `Reloj` | reloj real con `ZoneInfo` |
| `NotificadorEnMemoria` | `Notificador` | registra las notificaciones en `enviadas` |

Los repositorios en memoria devuelven los mismos objetos que guardan y ordenan sus resultados de
forma determinista.
