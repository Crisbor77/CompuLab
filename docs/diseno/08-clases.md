# 8. Clases

Los atributos, invariantes y estados de cada entidad están detallados en
[`docs/modelo-de-dominio.md`](../modelo-de-dominio.md). Los diagramas muestran los atributos
privados (`-`) y las operaciones públicas (`+`) principales. Las entidades exponen propiedades de
solo lectura y validan sus invariantes en el constructor.

## 8.1 Horario y asistentes

```mermaid
classDiagram
    class Asistente {
        -str _id
        -str _nombre
        -Categoria _categoria
        -EstadoAsistente _estado
        -Semestre _semestre
        +esta_activo() bool
        +esta_activo_durante(franja) bool
        +tiene_disponible(franja) bool
        +verificar_puede_recibir(franja, aceptacion_expresa)
        +tope_para(semana) TopeSemanalVigente
        +corregir_tope(tope)
    }
    class Turno {
        -str _id
        -str _laboratorio_id
        -str _asistente_id
        -FranjaHoraria _franja
        -bool _aceptado_fuera_de_disponibilidad
        +traslapa_con(otro) bool
        +tramos_por_dia() tuple
        +minutos_por_semana() dict
    }
    class Laboratorio {
        -str _id
        -str _nombre
        -str _campus
        +esta_abierto_en(franja, turnos) bool
    }
    class ServicioAsignacionTurnos {
        +validar(asistente, turno_nuevo, turnos_existentes)
        +verificar_sin_traslapes(...)
        +verificar_tope_semanal(...)
    }
    class Categoria {
        <<enumeration>>
        A
        B
    }
    class EstadoAsistente {
        <<enumeration>>
        ACTIVO
        RENUNCIO
        DADO_DE_BAJA
    }
    class FranjaHoraria {
        <<value object>>
        +inicio
        +fin
        +traslapa_con(otra) bool
        +dividir_por_semana() tuple
    }
    class BloqueDisponibilidad {
        <<value object>>
        +contiene(franja) bool
    }
    class TopeSemanalVigente {
        <<value object>>
        +minutos
        +aplica_desde_semana
        +registrado_en
    }
    class Semestre {
        <<value object>>
    }
    Asistente --> Categoria
    Asistente --> EstadoAsistente
    Asistente --> Semestre
    Asistente "1" o-- "*" BloqueDisponibilidad : disponibilidad
    Asistente "1" o-- "1..*" TopeSemanalVigente : topes
    Turno --> FranjaHoraria
    Turno "*" --> "1" Asistente : responsable
    Turno "*" --> "1" Laboratorio
    ServicioAsignacionTurnos ..> Asistente
    ServicioAsignacionTurnos ..> Turno
```

## 8.2 Máquinas y reservas

```mermaid
classDiagram
    class Maquina {
        -str _id
        -str _laboratorio_id
        -EstadoMaquina _estado
        +esta_en_servicio() bool
        +verificar_reservable()
        +marcar_fuera_de_servicio()
        +marcar_reparada()
    }
    class Reserva {
        -str _id
        -str _estudiante_id
        -str _maquina_id
        -str _laboratorio_id
        -FranjaHoraria _franja
        -EstadoReserva _estado
        -datetime _presentada_en
        +limite_presentacion datetime
        +esta_vigente_en(instante) bool
        +vencio_por_inasistencia_en(instante) bool
        +cuenta_para_horas_semanales_en(instante) bool
        +registrar_presentacion(instante)
        +vencer_si_corresponde(instante) bool
        +cancelar()
        +verificar_duracion(franja)$
        +verificar_que_no_empezo(franja, ahora)$
    }
    class ServicioReservas {
        +verificar_sin_otra_vigente(nueva, reservas, ahora)
        +verificar_horas_semanales(nueva, reservas, ahora)
        +verificar_maquina_libre(nueva, reservas, ahora)
    }
    class EstadoMaquina {
        <<enumeration>>
        EN_SERVICIO
        FUERA_DE_SERVICIO
    }
    class EstadoReserva {
        <<enumeration>>
        ACTIVA
        VENCIDA
        CANCELADA
    }
    class Laboratorio
    Maquina --> EstadoMaquina
    Maquina "*" --> "1" Laboratorio
    Reserva --> EstadoReserva
    Reserva "*" --> "1" Maquina
    ServicioReservas ..> Reserva
```

## 8.3 Marcajes y cierre mensual

```mermaid
classDiagram
    class Marcaje {
        -str _id
        -str _asistente_id
        -str _turno_id
        -datetime _entrada
        -datetime _salida
        +esta_completo() bool
        +registrar_salida(salida)
        +franja_trabajada() FranjaHoraria
        +minutos_trabajados() int
    }
    class CierreMensual {
        -PeriodoMensual _periodo
        -datetime _cerrado_en
        -tuple _lineas
        -tuple _tarifas_usadas
        -tuple _topes_usados
        +linea_de(asistente_id) LineaCierre
        +total_a_pagar() Decimal
        +lineas_con_minutos_no_pagables() tuple
        +verificar_periodo_terminado(periodo, ahora)$
    }
    class LineaCierre {
        -str _asistente_id
        -Categoria _categoria
        -int _minutos_trabajados
        -int _minutos_pagables
        -int _minutos_no_pagables
        -int _minutos_con_recargo
        -Decimal _monto
        +tiene_minutos_no_pagables() bool
    }
    class TarifaAplicada {
        <<value object>>
    }
    class TopeAplicado {
        <<value object>>
    }
    class TarifasVigentes {
        <<value object>>
        -date _vigente_desde
        -datetime _registrado_en
        -Decimal _porcentaje_recargo
        +tarifa_para(categoria) Decimal
        +aplica_a(fecha) bool
    }
    class CalculadoraCierreMensual {
        +calcular(periodo, marcajes, asistentes, turnos, tarifas_por_fecha, cerrado_en) CierreMensual
    }
    class Turno
    CierreMensual "1" *-- "*" LineaCierre
    CierreMensual "1" *-- "*" TopeAplicado
    CierreMensual "1" o-- "*" TarifasVigentes : instantánea
    LineaCierre "1" *-- "1..*" TarifaAplicada
    Marcaje "*" --> "1" Turno
    CalculadoraCierreMensual ..> Marcaje
    CalculadoraCierreMensual ..> CierreMensual : crea
```

## 8.4 Puertos

```mermaid
classDiagram
    class Reloj {
        <<interface>>
        +ahora() datetime
    }
    class Notificador {
        <<interface>>
        +notificar(destinatario_id, mensaje)
    }
    class RepositorioTurnos {
        <<interface>>
        +siguiente_identificador() str
        +turnos_de_asistente_en(asistente_id, franja) tuple
        +guardar(turno)
    }
    class RepositorioReservas {
        <<interface>>
        +siguiente_identificador() str
        +reservas_activas_de_estudiante(estudiante_id) tuple
        +reservas_de_estudiante_en(estudiante_id, franja) tuple
        +reservas_de_maquina_en(maquina_id, franja) tuple
        +guardar(reserva)
    }
    class GeneradorArchivoBecas {
        <<interface>>
        +generar(cierre) ArchivoBecas
    }
    class RelojFalso
    class RelojSistema
    class RepositorioTurnosEnMemoria
    class RepositorioReservasEnMemoria
    class GeneradorArchivoBecasEnMemoria
    class NotificadorEnMemoria
    Reloj <|.. RelojFalso
    Reloj <|.. RelojSistema
    Notificador <|.. NotificadorEnMemoria
    RepositorioTurnos <|.. RepositorioTurnosEnMemoria
    RepositorioReservas <|.. RepositorioReservasEnMemoria
    GeneradorArchivoBecas <|.. GeneradorArchivoBecasEnMemoria
```

El resto de los puertos (`RepositorioAsistentes`, `RepositorioLaboratorios`, `RepositorioMaquinas`,
`ConsultaAperturaLaboratorio`, `RepositorioMarcajes`, `ConsultaTurnos`, `ConfiguracionTarifas` y
`RepositorioCierres`) siguen el mismo patrón; sus firmas están en `docs/puertos.md`.
