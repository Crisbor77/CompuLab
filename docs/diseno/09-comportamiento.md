# 9. Comportamiento

## 9.1 Secuencia · CU-05 Asignar turno

```mermaid
sequenceDiagram
    actor C as Coordinador
    participant UC as AsignarTurno
    participant RL as RepositorioLaboratorios
    participant RA as RepositorioAsistentes
    participant A as Asistente
    participant RT as RepositorioTurnos
    participant S as ServicioAsignacionTurnos
    C->>UC: ejecutar(SolicitudAsignarTurno)
    UC->>UC: construir_franja (E1)
    UC->>RL: obtener(laboratorio_id)
    RL-->>UC: Laboratorio o None (E2)
    UC->>RA: obtener(asistente_id)
    RA-->>UC: Asistente o None (E3)
    UC->>A: verificar_puede_recibir(franja, aceptación)
    Note right of A: activo (E4), dentro del semestre (E5),<br/>disponibilidad por tramo diario (E6)
    UC->>RT: turnos_de_asistente_en(asistente, semanas completas)
    RT-->>UC: turnos de cualquier laboratorio
    UC->>RT: siguiente_identificador()
    UC->>UC: crear Turno
    UC->>S: validar(asistente, turno, existentes)
    Note right of S: traslapes (E7), tope de cada semana (E8, E9)
    UC->>RT: guardar(turno)
    UC-->>C: TurnoAsignado
```

## 9.2 Secuencia · CU-12 Reservar máquina

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant UC as ReservarMaquina
    participant R as Reloj
    participant RM as RepositorioMaquinas
    participant AP as ConsultaAperturaLaboratorio
    participant RR as RepositorioReservas
    participant S as ServicioReservas
    E->>UC: ejecutar(SolicitudReservarMaquina)
    UC->>R: ahora()
    UC->>UC: construir_franja (E1), no empezó (E2), máximo 2 h (E3)
    UC->>RM: obtener(maquina_id)
    RM-->>UC: Maquina o None (E4)
    UC->>UC: maquina.verificar_reservable() (E5)
    UC->>AP: laboratorio_abierto_en(laboratorio, franja)
    AP-->>UC: false (E6)
    UC->>RR: reservas_activas_de_estudiante
    UC->>S: verificar_sin_otra_vigente (E7)
    UC->>RR: reservas_de_estudiante_en(semanas completas)
    UC->>S: verificar_horas_semanales (E8)
    UC->>RR: reservas_de_maquina_en(franja)
    UC->>S: verificar_maquina_libre (E9)
    UC->>RR: guardar(reserva)
    UC-->>E: ReservaRegistrada con límite de presentación
```

## 9.3 Secuencia · CU-16 Cerrar mes

```mermaid
sequenceDiagram
    actor P as Programador o coordinador
    participant UC as CerrarMes
    participant RC as RepositorioCierres
    participant RMa as RepositorioMarcajes
    participant CAL as CalculadoraCierreMensual
    participant N as Notificador
    participant G as GeneradorArchivoBecas
    P->>UC: ejecutar(periodo)
    UC->>UC: verificar_periodo_terminado (E1)
    UC->>RC: obtener(periodo)
    alt el mes ya está cerrado (E2)
        RC-->>UC: CierreMensual guardado
        UC->>G: generar(cierre guardado)
        UC-->>P: ResultadoCierre recuperado
    else no está cerrado
        UC->>RMa: marcajes_en(ventana de cálculo)
        UC->>UC: sin entradas sin salida (E3)
        UC->>UC: cargar asistentes, turnos (E4) y tarifas (E5)
        UC->>CAL: calcular(...)
        CAL-->>UC: CierreMensual
        UC->>RC: guardar(cierre)
        UC->>N: avisar horas no pagables
        UC->>G: generar(cierre guardado)
        Note right of G: si falla (E6) el cierre queda guardado
        UC-->>P: ResultadoCierre
    end
```

## 9.4 Estados

**Reserva** (programado):

```mermaid
stateDiagram-v2
    [*] --> Activa: reservar (CU-12)
    Activa --> Activa: presentarse antes de inicio + 15 min
    Activa --> Vencida: sin presentarse a inicio + 15 min (CU-21)
    Activa --> Cancelada: máquina fuera de servicio (CU-13) o turno no cubierto (CU-22)
    Activa --> [*]: termina la franja
    Vencida --> [*]
    Cancelada --> [*]
```

**Asistente** (el estado se programa; las transiciones se diseñan):

```mermaid
stateDiagram-v2
    [*] --> Activo: admitido (CU-04)
    Activo --> Renuncio: renuncia (CU-08)
    Activo --> DadoDeBaja: baja (CU-08)
    Activo --> [*]: termina el semestre
    Renuncio --> [*]
    DadoDeBaja --> [*]
```

**Turno** (diseño; el núcleo programa la asignación):

```mermaid
stateDiagram-v2
    [*] --> SinAsignar: el asistente renunció o fue dado de baja
    [*] --> Asignado: asignar (CU-05)
    SinAsignar --> Asignado: reasignar (CU-05)
    Asignado --> Ofrecido: ofrecer (CU-09)
    Ofrecido --> Asignado: retirar, rechazar o vencer la oferta
    Ofrecido --> Asignado: aprobar cambio (nuevo responsable)
    Asignado --> Cubierto: marca de entrada (CU-14)
    Asignado --> NoCubierto: termina sin entrada (CU-22)
    Cubierto --> [*]
    NoCubierto --> [*]
```

**Oferta de turno** (diseño):

```mermaid
stateDiagram-v2
    [*] --> Abierta: ofrecer (CU-09)
    Abierta --> Retirada: retirar antes de que la tomen
    Abierta --> Tomada: el primero la toma (CU-10)
    Abierta --> Vencida: 24 h antes del turno (CU-20)
    Tomada --> Aprobada: coordinador aprueba y revalida traslape y tope (CU-11)
    Tomada --> Rechazada: coordinador rechaza o falla la revalidación
    Retirada --> [*]
    Vencida --> [*]
    Aprobada --> [*]
    Rechazada --> [*]
```

**Máquina** (programado):

```mermaid
stateDiagram-v2
    [*] --> EnServicio
    EnServicio --> FueraDeServicio: marcar daño (cancela reservas futuras)
    FueraDeServicio --> EnServicio: registrar reparación
```

**Cierre mensual** (programado):

```mermaid
stateDiagram-v2
    [*] --> Abierto
    Abierto --> Abierto: hay entradas sin salida (bloqueado)
    Abierto --> Cerrado: cerrar (guardado e inmutable)
    Cerrado --> Cerrado: volver a pedir el cierre (no recalcula, regenera el archivo)
```
