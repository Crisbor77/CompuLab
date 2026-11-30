<div align="center">

# 🖥️ CompuLab

**Sistema de administración de los laboratorios de cómputo de la Escuela de Computación**

![Estado](https://img.shields.io/badge/estado-en%20dise%C3%B1o-orange)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-336791?logo=postgresql&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-contenedores-FCC624?logo=linux&logoColor=black)
![Entrega](https://img.shields.io/badge/entrega-30%20nov%202026-blue)

</div>

---

## 📌 Descripción

La Escuela de Computación mantiene **cuatro laboratorios** repartidos en **dos campus**, atendidos por asistentes estudiantiles con beca que trabajan por turnos y cobran por hora.

Hoy todo se gestiona de forma manual (hojas de cálculo, correo y mensajería), lo que causa turnos sin cubrir, horas mal reportadas, topes de beca excedidos y máquinas ocupadas por orden de llegada. **CompuLab** busca ordenar cuatro procesos:

- 🧑‍🎓 **Reclutamiento** de asistentes
- 🗓️ **Horarios** y cambios de turno
- 💻 **Uso de máquinas** (reservas y mantenimiento)
- 💰 **Cálculo del pago** mensual

## 🚦 Estado del proyecto

> **Fase actual: lista para la entrega.** Los tres casos de uso exigidos (asignar turno, reservar máquina y cerrar mes) están implementados con adaptadores en memoria y el documento de diseño está completo; el resto del sistema se diseña, pero no se programa.

| Elemento | Estado |
|---|---|
| Enunciado y alcance definidos | ✅ Completado |
| Repositorio y README | ✅ Creado |
| Contratos, modelo de dominio y puertos (`docs/`) | ✅ Aprobados por el equipo (27/11/2026) |
| Núcleo ejecutable, pruebas y funciones de aptitud | ✅ Implementado |
| Pantallas con datos simulados (`presentation/`) | ✅ Implementado |
| Documento de diseño (`docs/diseno/`) y base de datos (`docs/bd/`) | ✅ Completo |

## ✨ Funcionalidades previstas

| Módulo | Funcionalidad | Estado |
|---|---|---|
| Reclutamiento | Convocatoria semestral, postulación por bloques horarios, entrevistas, admisión con categoría y tope de horas, rechazo | 📐 Solo diseño |
| Asistentes | Renuncia y baja; los turnos futuros quedan sin cubrir y se avisa para reasignarlos | 📐 Solo diseño |
| Horarios | Un turno = un laboratorio, un día y un asistente; sin traslapes, sin exceder el tope semanal y solo en bloques declarados (salvo aceptación del asistente) | ✅ Asignar turno implementado |
| Cambios de turno | Oferta entre asistentes del mismo laboratorio, aprobación del coordinador y revalidación de reglas | 📐 Solo diseño |
| Marcaje | Registro de entrada y salida; turnos sin entrada quedan como no cubiertos | 🟡 Modelo implementado; flujo solo diseñado |
| Máquinas | Reserva solo dentro de franjas con turno activo (máx. 2 h, 1 activa por estudiante, 6 h por semana, liberación automática si no se llega en 15 min) | ✅ Reservar máquina implementado |
| Mantenimiento | Marcar máquinas fuera de servicio, cancelar sus reservas futuras y avisar a los afectados | 📐 Solo diseño |
| Cierre mensual | Cálculo de pago con recargo por turnos desde las 6 p. m. y fines de semana, y archivo para la oficina de Becas | ✅ Implementado; formato del archivo provisional |
| Reportes | Turnos sin cubrir y uso o fuera de servicio de máquinas por laboratorio y semana | 📐 Solo diseño |

## 🛠️ Tecnologías

**Restricciones confirmadas** por la Escuela:

| Área | Tecnología / Condición |
|---|---|
| Infraestructura | Contenedores Linux en la infraestructura del TEC |
| Base de datos | PostgreSQL 14 |
| Licencias | Solo software de código abierto |

**Decididas por el equipo** (acuerdos v1.2): Python 3.10 o superior, pytest para pruebas y funciones de aptitud, arquitectura hexagonal como monolito modular, y pantallas en HTML, CSS y JavaScript sin framework.

## 🗂️ Estructura del proyecto

```text
CompuLab/
├── domain/          # Entidades, objetos de valor, puertos y servicios de dominio
├── application/     # Los tres casos de uso
├── infrastructure/  # Adaptadores en memoria y reloj del sistema
├── presentation/    # Pantallas con datos simulados
├── tests/           # Pruebas por capa y funciones de aptitud
├── docs/            # Enunciado, contratos, modelo de dominio y puertos
├── demo.py          # Demostración de los tres casos integrados
└── README.md        # Instalación y pruebas
```

## 📋 Entregables

| # | Entregable | Estado |
|---|---|---|
| A | **Documento de diseño**: requerimientos, casos de uso, atributos de calidad, arquitectura, ADR, componentes, clases, comportamiento, patrones, trazabilidad, evaluación grupal, bitácora, UX/UI y diseño de BD | ✅ Completo en `docs/diseno/` |
| B | **Núcleo ejecutable**: pantallas, 3 casos de uso de punta a punta, clases de dominio, dependencias inyectadas, pruebas y funciones de aptitud | ✅ Implementado |

<details>
<summary>Casos de uso obligatorios del núcleo</summary>

1. Asignar un turno a un asistente, respetando todas sus reglas.
2. Reservar una máquina, respetando sus reglas.
3. Cerrar el mes: calcular el pago de cada asistente y generar el archivo que acepta Becas.

</details>

## 👥 Equipo

| Integrante | Rol | Contacto |
|---|---|---|
| Cristian Borbón | Reservar máquina, pantallas y UX/UI | [@Crisbor77](https://github.com/Crisbor77) |
| Mathias Viquez | Asignar turno, entidades compartidas, contratos e integración | — |
| Daniel Liao | Cerrar mes, funciones de aptitud y base de datos | — |

---

<div align="center">

Proyecto del curso **Diseño de Software** · Escuela de Computación

</div>
