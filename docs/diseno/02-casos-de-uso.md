# 2. Casos de uso

Los tres casos que se programan (★) tienen contrato completo, con precondiciones, flujo,
poscondiciones y extensiones, en [`docs/contratos.md`](../contratos.md). Los demás se describen
aquí a nivel de diseño.

## 2.1 Diagrama

```mermaid
flowchart LR
    CS([Coordinador de soporte])
    CL([Coordinador de laboratorio])
    AS([Asistente])
    ES([Estudiante])
    PR([Programador de procesos])

    subgraph reclutamiento [Reclutamiento]
        CU01[CU-01 Abrir convocatoria]
        CU02[CU-02 Postularse]
        CU03[CU-03 Registrar entrevista]
        CU04[CU-04 Decidir postulación]
    end
    subgraph horario [Horario]
        CU05[["CU-05 Asignar turno ★"]]
        CU06[CU-06 Modificar o quitar turno]
        CU07[CU-07 Corregir tope semanal]
        CU08[CU-08 Renunciar o dar de baja]
        CU15[CU-15 Consultar turnos sin asignar y no cubiertos]
    end
    subgraph cambios [Cambios de turno]
        CU09[CU-09 Ofrecer o retirar turno]
        CU10[CU-10 Tomar turno ofrecido]
        CU11[CU-11 Aprobar cambio de turno]
    end
    subgraph laboratorio [Laboratorio]
        CU12[["CU-12 Reservar máquina ★"]]
        CU13[CU-13 Marcar máquina fuera de servicio o reparada]
        CU14[CU-14 Marcar entrada y salida]
        CU18[CU-18 Consultar uso de máquinas]
    end
    subgraph pago [Pago]
        CU16[["CU-16 Cerrar mes ★"]]
        CU17[CU-17 Configurar tarifas y recargo]
        CU19[CU-19 Corregir marcaje]
    end
    subgraph procesos [Procesos automáticos]
        CU20[CU-20 Vencer ofertas de turno]
        CU21[CU-21 Liberar reservas sin presentación]
        CU22[CU-22 Detectar turnos no cubiertos]
    end

    CS --- CU01 & CU03 & CU04 & CU07 & CU08 & CU16 & CU17 & CU18
    CS --- CU05
    CL --- CU05 & CU06 & CU11 & CU15 & CU19
    AS --- CU08 & CU09 & CU10 & CU13 & CU14
    ES --- CU02 & CU12
    PR --- CU16 & CU20 & CU21 & CU22
```

Todos los actores humanos inician sesión con el directorio institucional (CU-23). Ese paso es una
precondición común y no se dibuja en cada caso.

## 2.2 Catálogo

| Caso | Actor | Descripción | Requerimientos |
|---|---|---|---|
| CU-01 Abrir convocatoria | Coordinador de soporte | Abre la convocatoria del semestre con su periodo de postulación. | RF-01 |
| CU-02 Postularse | Estudiante | Indica sus bloques disponibles (día, inicio y fin) y los laboratorios que le sirven. Puede postularse aunque lo hayan rechazado antes. | RF-02 |
| CU-03 Registrar entrevista | Coordinador de soporte | Cita a entrevista y registra quién la hizo, cuándo y el resultado. | RF-03 |
| CU-04 Decidir postulación | Coordinador de soporte | Admite con categoría y tope semanal (el asistente queda activo durante el semestre) o rechaza. | RF-04, RF-05 |
| **CU-05 Asignar turno ★** | Coordinador de laboratorio o de soporte | Asigna un turno validando estado, disponibilidad o aceptación, traslapes globales y tope de cada semana. | RF-08 a RF-13 |
| CU-06 Modificar o quitar turno | Coordinador de laboratorio | Cambia o elimina un turno futuro de su laboratorio; las modificaciones revalidan las reglas de CU-05. | RF-13 |
| CU-07 Corregir tope semanal | Coordinador de soporte | Registra una nueva versión del tope desde una semana; las anteriores se conservan. | RF-07 |
| CU-08 Renunciar o dar de baja | Asistente o coordinador de soporte | El asistente deja de estar activo; sus turnos futuros quedan sin asignar y se avisa al coordinador de cada laboratorio. | RF-06 |
| CU-09 Ofrecer o retirar turno | Asistente | Publica un turno suyo para los asistentes del mismo laboratorio, o retira la oferta si nadie la tomó. | RF-14, RF-17 |
| CU-10 Tomar turno ofrecido | Asistente | El primero que la toma queda como candidato; se pide aprobación al coordinador. | RF-15 |
| CU-11 Aprobar cambio de turno | Coordinador de laboratorio | Aprueba (revalida traslape y tope de quien lo toma) o rechaza sin dar razón. | RF-15, RF-16 |
| **CU-12 Reservar máquina ★** | Estudiante | Reserva dentro de una franja abierta, de hasta 2 h, con una reserva activa y 6 h por semana como máximo. | RF-21 a RF-26 |
| CU-13 Marcar máquina fuera de servicio o reparada | Asistente o coordinador | Cancela las reservas futuras de la máquina y avisa a los estudiantes; al repararla vuelve a estar disponible. | RF-28 |
| CU-14 Marcar entrada y salida | Asistente | Marca desde el celular en la puerta; se registra la hora real. | RF-18 |
| CU-15 Consultar turnos sin asignar y no cubiertos | Coordinador de laboratorio | Lista, para una semana, los turnos sin asignar y los que terminaron sin entrada. | RF-20 |
| **CU-16 Cerrar mes ★** | Programador o coordinador de soporte | Consolida las horas de los marcajes, calcula el pago, guarda el cierre y genera el archivo para Becas. | RF-30 a RF-34 |
| CU-17 Configurar tarifas y recargo | Coordinador de soporte | Registra una nueva versión de las tarifas por categoría y del recargo, con fecha de vigencia. | RF-33 |
| CU-18 Consultar uso de máquinas | Coordinador de soporte | Por laboratorio y semana: máquinas fuera de servicio y uso de las demás. | RF-29 |
| CU-19 Corregir marcaje | Coordinador de laboratorio | Registra la salida de un marcaje incompleto antes del cierre, con constancia de quién lo corrigió (acuerdos §4.9). | RF-30 |
| CU-20 Vencer ofertas de turno | Programador | 24 h antes del turno, las ofertas no tomadas vencen y el turno vuelve a quien lo ofreció. | RF-17 |
| CU-21 Liberar reservas sin presentación | Programador | A los 15 minutos del inicio sin presentación, la reserva pasa a vencida. | RF-26 |
| CU-22 Detectar turnos no cubiertos | Programador | Al terminar un turno sin entrada, lo marca como no cubierto, avisa al coordinador y a quienes reservaron en esa franja. | RF-19, RF-27 |
| CU-23 Iniciar sesión | Todos | El directorio institucional identifica al usuario y su rol. | RF-35 |

## 2.3 Descripción breve de los casos solo diseñados

**CU-04 Decidir postulación.** Precondición: hay una entrevista registrada. El coordinador de soporte elige
admitir o rechazar. Si admite, indica la categoría (A o B) y el tope semanal; se crea el asistente con estado
`ACTIVO` para el semestre de la convocatoria y con su disponibilidad declarada. Si rechaza, la postulación
queda cerrada sin impedir postulaciones futuras.

**CU-08 Renunciar o dar de baja.** El asistente pasa a `RENUNCIO` o `DADO_DE_BAJA`. Cada turno futuro suyo queda
sin asignar, con el laboratorio y la franja intactos, y se notifica al coordinador de cada laboratorio afectado
para que lo reasigne con CU-05. Desde ese momento CU-05 rechaza al asistente (extensión E4).

**CU-09 a CU-11 Cambio de turno.** La oferta pasa por los estados `ABIERTA → TOMADA → APROBADA` (o
`RECHAZADA`, `RETIRADA`, `VENCIDA`; ver la [sección 9](09-comportamiento.md)). Al aprobar se reutiliza el servicio
de dominio de asignación (`ServicioAsignacionTurnos.validar`) con quien toma el turno. Si hay traslape o se
supera el tope, la aprobación se rechaza aunque ambos asistentes estén de acuerdo.

**CU-13 Marcar máquina fuera de servicio.** Usa `Maquina.marcar_fuera_de_servicio()` y `Reserva.cancelar()`
(ya programados) sobre las reservas futuras de la máquina, y notifica a cada estudiante con el `Notificador`.

**CU-14 Marcar entrada y salida.** El celular envía la marca al sistema; el servidor la registra con su propio
`Reloj`, para que el dispositivo no pueda alterarla, y la asocia al turno en curso del asistente en ese
laboratorio. Crea o completa un `Marcaje`.

**CU-22 Detectar turnos no cubiertos.** Al terminar cada turno, si no tiene marcaje de entrada, el turno se marca
como no cubierto (RF-19), se avisa al coordinador del laboratorio y se cancelan con aviso las reservas de esa
franja que ya no tienen laboratorio abierto (RF-27).
