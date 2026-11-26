# 10. Patrones

| Patrón | Dónde se usa | Por qué |
|---|---|---|
| **Puertos y adaptadores** (arquitectura hexagonal) | `domain/puertos/` (puertos) e `infrastructure/adaptadores/` (adaptadores) | Aísla el dominio de la base de datos, el reloj, las notificaciones y el formato del archivo (ADR-001). |
| **Inyección de dependencias** y **raíz de composición** | Constructores de `AsignarTurno`, `ReservarMaquina` y `CerrarMes`; `demo.py` | Los casos de uso no crean sus dependencias; las pruebas les pasan dobles. |
| **Servicio de aplicación** | `application/casos_de_uso/*.py` | Coordina un caso de uso sin contener reglas: carga, delega en el dominio y persiste. |
| **Entidad** | `Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`, `Reserva`, `CierreMensual` | Identidad propia (`__eq__` por `id`), invariantes en el constructor y comportamiento: no son modelos anémicos. |
| **Objeto de valor** | `FranjaHoraria`, `Semana`, `PeriodoMensual`, `BloqueDisponibilidad`, `TopeSemanalVigente`, `TarifasVigentes`, `LineaCierre` | Inmutables y comparados por valor; concentran operaciones de tiempo y dinero. |
| **Servicio de dominio** | `ServicioAsignacionTurnos`, `ServicioReservas`, `CalculadoraCierreMensual` | Reglas que comparan varias entidades y no pertenecen a una sola. Reciben los datos ya cargados. |
| **Repositorio** | `RepositorioTurnos`, `RepositorioReservas`, `RepositorioCierres` y los demás | Colección de agregados con consultas por necesidad del caso de uso, no un CRUD genérico. |
| **Estrategia** | `GeneradorArchivoBecas`, `Reloj`, `Notificador` | Permite cambiar el formato del archivo, el reloj (real o falso) o el canal de avisos sin tocar el caso de uso. |
| **Objeto de transferencia de datos** | `SolicitudAsignarTurno`, `TurnoAsignado`, `SolicitudReservarMaquina`, `ReservaRegistrada`, `ResultadoCierre`, `ArchivoBecas` | Entradas y salidas de los casos de uso, sin exponer las entidades a la presentación. |
| **Instantánea** | `CierreMensual` con `tarifas_usadas` y `topes_usados` | El cierre conserva los parámetros con que se calculó; un cambio posterior no lo altera (ADR-005). |
| **Versionado con vigencia** | `TopeSemanalVigente`, `TarifasVigentes`, `Asistente.tope_para`, `seleccionar_tarifas_vigentes` | Las correcciones agregan versiones en lugar de sobrescribir. |
| **Operación idempotente** | `CerrarMes` (E2 y E6) | Reintentar el cierre no duplica ni recalcula (ADR-009). |
| **Generación de identidad en el repositorio** | `siguiente_identificador()` | El repositorio entrega identificadores únicos, como lo haría una secuencia de la base de datos. |
| **Dobles de prueba** (fake y espía) | Adaptadores en memoria, `RelojFalso`, `RepositorioTurnosEspia`, `GeneradorEspia` | Pruebas rápidas, deterministas y sin base de datos; los espías verifican que nada se persiste en las extensiones. |
| **Funciones de aptitud** | `tests/arquitectura/funciones_aptitud.py` | Convierten la regla de dependencia y el aislamiento del dominio en pruebas que fallan el build (ADR-012). |

**Patrones descartados:**
- *Active Record:* mezclaría reglas y persistencia y obligaría a usar la base de datos en las pruebas.
- *Unidad de trabajo* explícita: en el núcleo en memoria no hace falta. En producción, cada caso de uso
  corre en una transacción de PostgreSQL (ADR-006).
