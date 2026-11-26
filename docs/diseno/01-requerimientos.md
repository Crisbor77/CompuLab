# 1. Requerimientos, contexto y alcance

## 1.1 Contexto

La Escuela de Computación tiene **cuatro laboratorios en dos campus**. No los atiende personal
administrativo, sino **asistentes estudiantiles** becados que trabajan por turnos y cobran por hora.

| Actor | Qué hace en el sistema |
|---|---|
| **Coordinador de soporte** | Abre la convocatoria, entrevista, admite o rechaza y fija la categoría. Registra el tope semanal de cada asistente y las tarifas. Ve y modifica el horario de todos los laboratorios, resuelve lo que se sale de lo normal y cierra el mes. |
| **Coordinador de laboratorio** | Arma el horario de su laboratorio, aprueba o rechaza cambios de turno y consulta los turnos sin asignar o no cubiertos. Solo ve lo de su laboratorio. |
| **Asistente** | Ofrece y toma turnos, marca entrada y salida, y marca máquinas fuera de servicio. |
| **Estudiante de la Escuela** | Se postula como asistente y reserva máquinas. Es el usuario más numeroso. |
| **Directorio institucional** (externo, Centro de Cómputo) | Identifica a quien entra al sistema. |
| **Oficina de Becas** (externa) | Fija el tope de horas y recibe una vez al mes el archivo con lo que se debe pagar. |
| **Planilla** (externa) | Recibe el resultado del cierre. Está pendiente confirmar si es el mismo destino que Becas (pregunta 3 al profesor). |

```mermaid
flowchart LR
    CS([Coordinador de soporte])
    CL([Coordinador de laboratorio])
    AS([Asistente])
    ES([Estudiante])
    SIS[CompuLab]
    DIR[(Directorio institucional)]
    BEC[(Oficina de Becas / Planilla)]
    CS --> SIS
    CL --> SIS
    AS --> SIS
    ES --> SIS
    SIS -- "¿quién es?" --> DIR
    SIS -- "archivo mensual de pago" --> BEC
```

## 1.2 Problemas que resuelve

Hoy el horario vive en una hoja de cálculo, las postulaciones llegan por correo, los cambios de
turno se acuerdan por mensajería y las máquinas se ocupan por orden de llegada. Eso produce:

1. Turnos sin cubrir que nadie nota hasta que el laboratorio abre tarde.
2. Cambios de turno no registrados: las horas reportadas no son las trabajadas.
3. Asistentes que superan su tope y se enteran un mes después, cuando Becas rechaza el reporte.
4. Estudiantes que no encuentran máquina libre o encuentran el laboratorio cerrado.

## 1.3 Requerimientos funcionales

**Reclutamiento**

| Código | Requerimiento |
|---|---|
| RF-01 | El coordinador de soporte abre una convocatoria por semestre. |
| RF-02 | Un estudiante se postula indicando los bloques horarios en que podría trabajar y los laboratorios que le sirven. |
| RF-03 | El coordinador de soporte cita a entrevista; se registra quién la hizo, cuándo y con qué resultado. |
| RF-04 | El coordinador de soporte admite al estudiante con una de las dos categorías y su tope semanal, o lo rechaza. Un rechazado puede postularse el semestre siguiente. |

**Asistentes**

| Código | Requerimiento |
|---|---|
| RF-05 | Un asistente admitido queda activo mientras dure el semestre. |
| RF-06 | El asistente puede renunciar y el coordinador de soporte puede darlo de baja. Sus turnos futuros quedan sin cubrir y se avisa a tiempo para reasignarlos. |
| RF-07 | El coordinador de soporte registra el tope semanal que fija Becas y lo corrige si Becas lo cambia, sin perder las versiones anteriores. |

**Horario**

| Código | Requerimiento |
|---|---|
| RF-08 | Un turno es un laboratorio, un día, una hora de inicio, una de fin y exactamente un asistente responsable. |
| RF-09 | No se asigna un turno que se traslape con otro del mismo asistente, aunque sea de otro laboratorio o campus. |
| RF-10 | Nadie supera, en ninguna semana, su tope semanal. |
| RF-11 | No se asigna un bloque que el asistente no declaró como disponible, salvo que él lo acepte. |
| RF-12 | No se asigna ningún turno a un asistente que ya no está activo. |
| RF-13 | El coordinador de laboratorio solo modifica el horario de su laboratorio; el de soporte, el de todos. |

**Cambios de turno**

| Código | Requerimiento |
|---|---|
| RF-14 | Un asistente ofrece un turno suyo; la oferta es visible para los demás asistentes del mismo laboratorio. |
| RF-15 | El primero que la toma se queda con el turno, sujeto a la aprobación del coordinador de laboratorio, que puede rechazarlo sin dar razón. |
| RF-16 | Al aprobar se verifica de nuevo el traslape y el tope de quien toma el turno; si falla, no se puede aprobar. |
| RF-17 | Una oferta que nadie tomó vence 24 horas antes del turno y el turno vuelve a quien lo ofreció. Quien ofrece puede retirarla mientras nadie la haya tomado. |

**Marcaje y apertura**

| Código | Requerimiento |
|---|---|
| RF-18 | El asistente marca entrada y salida con el celular en la puerta del laboratorio. Para el pago cuenta lo que estuvo de verdad. |
| RF-19 | Un turno que termina sin entrada queda como no cubierto y se avisa al coordinador de laboratorio. |
| RF-20 | El coordinador consulta, para cualquier semana, los turnos sin asignar y los que terminaron sin cubrirse. |
| RF-21 | El laboratorio está abierto mientras hay un turno en curso y cerrado cuando no lo hay. |

**Máquinas**

| Código | Requerimiento |
|---|---|
| RF-22 | Cada laboratorio tiene un número fijo de máquinas, cada una con su identificador. |
| RF-23 | Cualquier estudiante reserva una máquina solo dentro de una franja en que el laboratorio esté abierto. |
| RF-24 | Una reserva dura como máximo dos horas. |
| RF-25 | Un estudiante tiene como máximo una reserva activa y seis horas reservadas por semana. |
| RF-26 | Si no se presenta en los primeros quince minutos, la reserva se libera sola. |
| RF-27 | Si un turno se cae porque nadie lo cubrió, se avisa a quienes reservaron en esa franja. |
| RF-28 | El asistente marca una máquina fuera de servicio; sus reservas futuras se cancelan y se avisa a los afectados. Vuelve a estar disponible cuando se registra que se arregló. |
| RF-29 | El coordinador de soporte ve, por laboratorio y semana, cuántas máquinas estuvieron fuera de servicio y cuánto se usaron las demás. |

**Pago**

| Código | Requerimiento |
|---|---|
| RF-30 | El primer día de cada mes se cierra el mes anterior con las horas efectivamente trabajadas según los marcajes. |
| RF-31 | La tarifa base es la de la categoría; las horas de turnos que empiezan desde las 18:00 y las de sábado y domingo llevan recargo. |
| RF-32 | Las horas sobre el tope semanal no se pagan, quedan registradas y se avisa al coordinador de soporte. |
| RF-33 | Las tarifas y el porcentaje de recargo los fija la Coordinación de Soporte y cambian casi cada semestre. |
| RF-34 | El resultado se entrega en un archivo para Becas. Un mes cerrado no se recalcula ni se corrige. |
| RF-35 | El sistema identifica a los usuarios con el directorio institucional. |

## 1.4 Requerimientos no funcionales

| Código | Requerimiento | Atributo |
|---|---|---|
| RNF-01 | Responder siempre rápido, también en matrícula y fin de semestre. | Rendimiento |
| RNF-02 | Alta disponibilidad: los procesos pesados no deben afectar el servicio. | Disponibilidad |
| RNF-03 | Cambiar tarifas, recargo y topes sin tocar código. | Modificabilidad |
| RNF-04 | Ninguna regla de traslape, tope o reserva se viola, aunque dos personas operen a la vez. | Integridad |
| RNF-05 | El cálculo del pago es exacto y reproducible: un mes cerrado no cambia. | Exactitud y auditabilidad |
| RNF-06 | Marcar entrada y salida y reservar desde el celular. | Usabilidad |
| RNF-07 | Las reglas se prueban sin base de datos ni red. | Capacidad de prueba |

El detalle de cada atributo está en la [sección 3](03-atributos-de-calidad.md).

## 1.5 Alcance

**Se programa (núcleo ejecutable):** los casos de uso CU-05 Asignar turno, CU-12 Reservar máquina y
CU-16 Cerrar mes, de punta a punta. Incluye las clases de dominio, los adaptadores en memoria, las
pruebas, las funciones de aptitud, `demo.py` y las pantallas con datos simulados.

**Se diseña, pero no se programa:** el resto de los requerimientos, la base de datos en PostgreSQL 14,
el despliegue en contenedores, la alta disponibilidad, la concurrencia, los procesos programados y
la integración con el directorio institucional.

**Fuera del alcance** (enunciado):
- La asignación de las becas y sus requisitos: el sistema recibe la categoría y el tope, no los calcula.
- El pago propiamente dicho: solo se calcula.
- El inventario de hardware más allá de qué máquinas hay y si están en servicio.
