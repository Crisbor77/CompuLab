# 5. Arquitectura

## 5.1 Estilo

**Arquitectura hexagonal (puertos y adaptadores) organizada como monolito modular** (ADR-001).
El dominio está en el centro y no conoce bases de datos, red ni interfaz. Los casos de uso lo
coordinan mediante puertos (`Protocol`) que implementan los adaptadores.

```mermaid
flowchart TB
    subgraph pres [presentation]
        UI[Pantallas HTML, CSS y JS]
    end
    subgraph infra [infrastructure]
        MEM[Adaptadores en memoria]
        PG[Adaptadores PostgreSQL, solo diseño]
        REL[Reloj del sistema]
        ARC[Generador de archivo para Becas]
    end
    subgraph app [application]
        CU[Casos de uso: AsignarTurno, ReservarMaquina, CerrarMes]
    end
    subgraph dom [domain]
        ENT[Entidades y objetos de valor]
        SRV[Servicios de dominio]
        PUE[Puertos Protocol]
    end
    UI --> CU
    CU --> ENT
    CU --> SRV
    CU --> PUE
    SRV --> ENT
    MEM -. implementa .-> PUE
    PG -. implementa .-> PUE
    REL -. implementa .-> PUE
    ARC -. implementa .-> PUE
```

**Regla de dependencia:** las capas externas usan las internas, nunca al revés.

| Capa | Puede importar |
|---|---|
| `domain` | Solo `domain` y la biblioteca estándar (sin red, archivos ni reloj real) |
| `application` | `domain` |
| `infrastructure`, `presentation` | `application` y `domain` |

Las dos funciones de aptitud de `tests/arquitectura/` hacen fallar la suite si se viola esta
regla (ADR-012). `demo.py` es la **raíz de composición**: el único lugar que crea los adaptadores y
los entrega a los casos de uso.

## 5.2 Módulos

El monolito se divide en módulos verticales que comparten el dominio común.

| Módulo | Contenido | Estado |
|---|---|---|
| Dominio compartido | `Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`, objetos de valor y zona horaria | Programado |
| Horario | `AsignarTurno`, `ServicioAsignacionTurnos`, puertos de turnos | Programado |
| Reservas | `ReservarMaquina`, `Reserva`, `ServicioReservas`, consulta de apertura | Programado |
| Pago | `CerrarMes`, `CierreMensual`, `CalculadoraCierreMensual`, tarifas, generador de archivo | Programado |
| Reclutamiento | Convocatoria, postulación, entrevista, decisión | Diseño |
| Cambios de turno | Oferta, toma, aprobación, vencimiento | Diseño |
| Marcaje | Entrada y salida desde el celular, corrección | Diseño (el modelo `Marcaje` sí está programado) |
| Mantenimiento y reportes | Máquinas fuera de servicio, uso por semana | Diseño |
| Acceso | Autenticación con el directorio y autorización por rol | Diseño |
| Procesos programados | Vencer ofertas y reservas, detectar turnos no cubiertos, cierre del día 1 | Diseño (la lógica de vencimiento de reservas sí está programada) |

Los módulos se comunican por los casos de uso y por el dominio compartido, nunca por las tablas de
otro módulo. Así, separar uno en un servicio propio en el futuro no exige reescribir el dominio.

## 5.3 Vista de ejecución de una solicitud

```mermaid
sequenceDiagram
    participant U as Navegador o celular
    participant P as Proxy (nginx)
    participant S as Servicio CompuLab
    participant D as PostgreSQL primaria
    U->>P: Solicitud HTTPS
    P->>S: Reenvía a una copia sana
    S->>S: Autoriza el rol y construye el caso de uso
    S->>D: Transacción: carga, bloquea y valida
    D-->>S: Datos
    S->>D: Guarda si todas las reglas se cumplen
    S-->>U: Resultado o motivo del rechazo
```

## 5.4 Despliegue (diseño)

```mermaid
flowchart LR
    USR([Usuarios]) --> NGX
    subgraph tec [Infraestructura del TEC: contenedores Linux]
        NGX[Proxy inverso nginx]
        subgraph svc [Servicio CompuLab]
            S1[Copia 1]
            S2[Copia 2]
            S3[Copia N]
        end
        WRK[Trabajador de procesos programados y cierre]
        subgraph bd [PostgreSQL 14]
            PRI[(Primaria)]
            REP[(Réplica en espera activa)]
        end
    end
    NGX --> S1 & S2 & S3
    S1 & S2 & S3 --> PRI
    WRK --> PRI
    WRK -. reportes .-> REP
    PRI -- replicación por streaming --> REP
    S1 & S2 & S3 -. autenticación .-> DIR[(Directorio institucional)]
    WRK -. archivo mensual .-> BEC[(Becas / Planilla)]
```

| Nodo | Responsabilidad | Disponibilidad |
|---|---|---|
| Proxy nginx | Terminación TLS, balanceo y comprobaciones de salud | Dos instancias con IP flotante, si la infraestructura lo permite |
| Servicio CompuLab | Atiende pantallas y casos de uso; no guarda estado en memoria | N copias; se agregan más en matrícula |
| Trabajador | Procesos programados (CU-20 a CU-22), cierre del día 1 y reportes | Una instancia activa. Los procesos son idempotentes; si cae, se reintenta |
| PostgreSQL primaria | Escrituras y lecturas transaccionales | Respaldo diario y archivo de WAL |
| PostgreSQL réplica | Lecturas de reportes; toma el lugar de la primaria si falla | Promoción manual o con una herramienta de código abierto (por ejemplo Patroni) |

Esta separación responde al requisito de que matrícula, cierres y finales no afecten el servicio:
el trabajo pesado no corre en las copias que atienden a los usuarios (ADR-007 y ADR-008).

## 5.5 Correspondencia con el código

| Elemento | Carpeta |
|---|---|
| Dominio | `domain/entidades`, `domain/objetos_de_valor`, `domain/servicios`, `domain/puertos` |
| Casos de uso | `application/casos_de_uso` |
| Adaptadores | `infrastructure/adaptadores` (`en_memoria/` y `reloj_sistema.py`) |
| Presentación | `presentation/` |
| Raíz de composición | `demo.py` |
| Funciones de aptitud | `tests/arquitectura` |
