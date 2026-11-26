# 15. Diseño de base de datos

**Motor:** PostgreSQL 14 (restricción de la Escuela). **Script:** [`docs/bd/compulab.sql`](../bd/compulab.sql).
Es solo diseño: el núcleo ejecutable usa adaptadores en memoria y no se conecta a la base de datos.

**Validación (25/11/2026):**
- El script se ejecutó sin errores en PostgreSQL 14.25 (contenedor oficial `postgres:14`) y creó 24 tablas.
- Con datos de prueba, las 18 restricciones de la sección 15.3 rechazaron los datos inválidos con el
  error esperado: exclusión, `CHECK`, unicidad y disparador.
- Los casos válidos se aceptaron: turno contiguo, turno sin asignar, bloque hasta las 23:59,
  presentación al minuto 14 y reserva cancelada que libera la máquina.
- Las pruebas están en [`docs/bd/pruebas_restricciones.sql`](../bd/pruebas_restricciones.sql); su
  encabezado explica cómo repetirlas en un contenedor desechable.

## 15.1 Modelo entidad-relación

```mermaid
erDiagram
    USUARIO ||--o{ ROL_USUARIO : tiene
    LABORATORIO ||--o{ ROL_USUARIO : coordina
    LABORATORIO ||--o{ MAQUINA : contiene
    MAQUINA ||--o{ MAQUINA_FUERA_DE_SERVICIO : registra
    SEMESTRE ||--|| CONVOCATORIA : abre
    CONVOCATORIA ||--o{ POSTULACION : recibe
    USUARIO ||--o{ POSTULACION : presenta
    POSTULACION ||--o{ BLOQUE_DISPONIBILIDAD : declara
    POSTULACION ||--o{ POSTULACION_LABORATORIO : prefiere
    POSTULACION ||--o{ ENTREVISTA : tiene
    POSTULACION ||--o| ASISTENTE : admite
    ASISTENTE ||--|{ TOPE_SEMANAL : versiona
    LABORATORIO ||--o{ TURNO : programa
    ASISTENTE |o--o{ TURNO : responsable
    TURNO ||--o{ OFERTA_TURNO : ofrece
    TURNO ||--o{ MARCAJE : registra
    ASISTENTE ||--o{ MARCAJE : marca
    USUARIO ||--o{ RESERVA : reserva
    MAQUINA ||--o{ RESERVA : ocupa
    TARIFAS_VERSION ||--|{ TARIFA_CATEGORIA : define
    CIERRE_MENSUAL ||--o{ LINEA_CIERRE : contiene
    LINEA_CIERRE ||--|{ LINEA_CIERRE_TARIFA : aplica
    CIERRE_MENSUAL ||--o{ CIERRE_TOPE_USADO : guarda
    USUARIO ||--o{ NOTIFICACION : recibe

    TURNO {
        text id PK
        text laboratorio_id FK
        text asistente_id FK
        tstzrange franja
        text estado
        text cobertura
        boolean aceptado_fuera_de_disponibilidad
    }
    RESERVA {
        text id PK
        text estudiante_id FK
        text maquina_id FK
        tstzrange franja
        text estado
        timestamptz presentada_en
    }
    MARCAJE {
        text id PK
        text asistente_id FK
        text turno_id FK
        timestamptz entrada
        timestamptz salida
    }
    TOPE_SEMANAL {
        text asistente_id PK
        date aplica_desde_semana PK
        timestamptz registrado_en PK
        integer minutos
    }
    CIERRE_MENSUAL {
        date periodo PK
        timestamptz cerrado_en
        numeric total
    }
    LINEA_CIERRE {
        date periodo PK
        text asistente_id PK
        integer minutos_trabajados
        integer minutos_pagables
        integer minutos_no_pagables
        numeric monto
    }
```

## 15.2 Correspondencia con el dominio

| Tabla | Clase del dominio | Notas |
|---|---|---|
| `asistente`, `tope_semanal`, `bloque_disponibilidad` | `Asistente`, `TopeSemanalVigente`, `BloqueDisponibilidad` | La disponibilidad sale de la postulación con la que fue admitido. |
| `turno` | `Turno` | `estado = 'SIN_ASIGNAR'` representa los turnos que quedan sin responsable tras una baja (RF-06). El núcleo solo modela turnos asignados. |
| `laboratorio`, `maquina` | `Laboratorio`, `Maquina` | |
| `reserva` | `Reserva` | `presentada_en` y `estado` siguen los estados de la sección 9. |
| `marcaje` | `Marcaje` | Precisión de minutos, igual que el dominio. |
| `tarifas_version`, `tarifa_categoria` | `TarifasVigentes` | Una fila por versión; nunca se actualizan. |
| `cierre_mensual`, `linea_cierre`, `linea_cierre_tarifa`, `cierre_tope_usado` | `CierreMensual`, `LineaCierre`, `TarifaAplicada`, `TopeAplicado` | Instantánea con valores copiados; disparadores impiden modificarlas. |
| `notificacion` | `Notificador` | Bandeja de salida que envía el trabajador. |

## 15.3 Cómo se protegen las reglas

| Regla | Mecanismo en la base de datos |
|---|---|
| Un turno asignado tiene exactamente un responsable (RF-08) | `CHECK ((estado = 'ASIGNADO') = (asistente_id IS NOT NULL))` |
| Sin traslapes del asistente en ningún laboratorio (RF-09) | `EXCLUDE USING gist (asistente_id WITH =, franja WITH &&)` |
| Máquina sin dos reservas activas traslapadas | `EXCLUDE USING gist (maquina_id WITH =, franja WITH &&) WHERE (estado = 'ACTIVA')` |
| Reserva de hasta 2 h (RF-24) | `CHECK (upper(franja) - lower(franja) <= interval '2 hours')` |
| Presentarse en los primeros 15 min (RF-26) | `CHECK` sobre `presentada_en` |
| Tope semanal (RF-10), una reserva activa y 6 h por semana (RF-25) | Dependen de varias filas: el caso de uso bloquea la fila del asistente o del estudiante con `SELECT … FOR UPDATE` antes de validar (ADR-006) |
| Una oferta en curso por turno | Índice único parcial `WHERE estado IN ('ABIERTA', 'TOMADA')` |
| Una entrada abierta por asistente | Índice único parcial `WHERE salida IS NULL` |
| Un cierre por mes y sin cambios (RF-34) | Clave primaria `periodo` y disparadores que rechazan `UPDATE` y `DELETE` |
| Instantánea de tarifas y topes (ADR-005) | Valores copiados en `linea_cierre_tarifa` y `cierre_tope_usado` |

**Reservas vencidas sin marcar.** Una reserva sin presentación sigue en `ACTIVA` hasta que el proceso
CU-21 la marca `VENCIDA`, y la restricción de exclusión la seguiría contando. Por eso el adaptador de
reservas, dentro de la transacción y antes de insertar, aplica `Reserva.vencer_si_corresponde(ahora)` a
las reservas activas traslapadas. Así la base de datos coincide con la regla del dominio: a los 15
minutos la máquina queda libre aunque el proceso se atrase.

## 15.4 Índices y rendimiento

- `turno_laboratorio_franja` (GiST): consulta de apertura del laboratorio para una franja.
- Restricción de exclusión de `turno`: además sirve como índice para `turnos_de_asistente_en`.
- `reserva_estudiante_franja` (GiST): horas semanales del estudiante.
- `marcaje_por_entrada`: carga de la ventana de cálculo del cierre.
- `notificacion_pendiente`: el trabajador lee solo lo pendiente.

Los reportes (CU-15 y CU-18) leen de la réplica para no cargar la primaria (ADR-007).

## 15.5 Operación

- **Zona horaria de la base:** `America/Costa_Rica`. Todas las columnas de tiempo son `timestamptz`.
- **Extensión:** `btree_gist`, incluida en PostgreSQL 14, para combinar igualdad y traslape en `EXCLUDE`.
- **Respaldos:** respaldo diario completo y archivo continuo de WAL; la réplica se alimenta por *streaming*.
- **Migraciones:** el script es la versión inicial. Los cambios posteriores irían en migraciones numeradas.
