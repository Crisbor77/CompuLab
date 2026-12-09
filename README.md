<div align="center">

# 🖥️ CompuLab

**Sistema de administración de los laboratorios de cómputo de la Escuela de Computación**

Proyecto del curso **Diseño de Software** · Escuela de Computación · TEC

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-8.0%2B-0A9EDC?logo=pytest&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-336791?logo=postgresql&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Linux](https://img.shields.io/badge/Contenedores%20Linux-FCC624?logo=linux&logoColor=black)
![Pruebas](https://img.shields.io/badge/pruebas-303%20pasando-success)
![Arquitectura](https://img.shields.io/badge/arquitectura-hexagonal-4B8BBE)

</div>

---

## 📌 Descripción y objetivo

La Escuela de Computación mantiene **cuatro laboratorios** repartidos en **dos campus**, atendidos por
asistentes estudiantiles con beca que trabajan por turnos y cobran por hora.

Hoy todo se gestiona de forma manual (hojas de cálculo, correo y mensajería), lo que produce turnos sin
cubrir, horas mal reportadas, topes de beca excedidos y máquinas ocupadas por orden de llegada.
**CompuLab** busca ordenar los cuatro procesos que la Escuela necesita:

| | Proceso | Qué resuelve |
|---|---|---|
| 🧑‍🎓 | **Reclutamiento** de asistentes | Convocatoria, postulación, entrevista, admisión por categoría y tope de horas |
| 🗓️ | **Horarios** y cambios de turno | Turnos sin traslapes, sin exceder el tope semanal y solo en bloques declarados |
| 💻 | **Uso de máquinas** | Reservas dentro de franjas con turno activo y control de mantenimiento |
| 💰 | **Cálculo del pago mensual** | Consolidación de horas, recargos y archivo para la oficina de Becas |

> **Estado:** el **núcleo ejecutable** está implementado (tres casos de uso de punta a punta, dominio con
> invariantes, dependencias inyectadas, pruebas y pantallas). Los módulos restantes —reclutamiento, cambios
> de turno, marcaje, mantenimiento y reportes— están **diseñados y documentados**, pero no programados.
> PostgreSQL y el despliegue en contenedores son **restricciones de diseño**, no conexiones reales.

---

## ✨ Funcionalidades principales

**Núcleo implementado** (adaptadores en memoria, sin base de datos):

| Caso de uso | Qué hace | Reglas principales que aplica |
|---|---|---|
| **Asignar turno** | Asigna un turno a un asistente | Sin traslapes con sus otros turnos, sin exceder el tope semanal, solo en bloques declarados (salvo que el asistente acepte) |
| **Reservar máquina** | Registra la reserva de una máquina | Solo en franjas con turno activo, máximo 2 h, una reserva activa por estudiante, 6 h por semana y liberación automática a los 15 min |
| **Cerrar mes** | Calcula el pago de cada asistente y genera el archivo para Becas | Tarifa por categoría, recargo por turno desde las 6 p. m. y fin de semana (un solo recargo), horas sobre el tope quedan registradas sin pagar, mes cerrado no se recalcula |

**Módulos diseñados, pendientes de programar:** reclutamiento, renuncia y baja de asistentes, ofertas de
cambio de turno con aprobación del coordinador, marcaje de entrada y salida, mantenimiento de máquinas,
reportes por laboratorio y semana, autenticación con el directorio institucional y procesos programados.

---

## 🛠️ Tecnologías

| Área | Tecnología | Estado |
|---|---|---|
| Lenguaje | **Python 3.10+** | Implementado |
| Pruebas | **pytest** (con dobles de prueba, sin base de datos) | Implementado |
| Frontend | **HTML, CSS y JavaScript** sin framework, con datos simulados | Implementado |
| Base de datos | **PostgreSQL 14** (esquema y validaciones en `docs/bd/`) | Solo diseño |
| Despliegue | **Contenedores Linux** en la infraestructura del TEC | Solo diseño |
| Licencias | Solo software de código abierto | Restricción de la Escuela |

El dominio trabaja con `Decimal` y una sola regla de redondeo (`ROUND_HALF_UP`), y toda fecha se construye
en la zona `America/Costa_Rica`.

---

## 🏗️ Arquitectura

**Arquitectura hexagonal (puertos y adaptadores) como monolito modular** (`ADR-001`). El dominio está al
centro y no conoce bases de datos, red, archivos ni el reloj del sistema.

```mermaid
flowchart TB
    UI["presentation · Pantallas HTML/CSS/JS"] --> CU["application · Casos de uso"]
    CU --> DOM["domain · Entidades, objetos de valor y servicios"]
    CU --> PUE["domain · Puertos (Protocol)"]
    MEM["infrastructure · Adaptadores en memoria"] -. implementa .-> PUE
    REL["infrastructure · Reloj del sistema"] -. implementa .-> PUE
    ARC["infrastructure · Generador de archivo"] -. implementa .-> PUE
```

**Regla de dependencia:** las capas externas usan las internas, nunca al revés. Dos **funciones de aptitud**
la verifican y hacen fallar la suite si se viola (`tests/arquitectura/`).

| Capa | Contenido | Puede importar |
|---|---|---|
| `domain/` | Entidades, objetos de valor, servicios de dominio y puertos | Solo `domain` y la biblioteca estándar |
| `application/` | Los tres casos de uso (servicios de aplicación) | `domain` |
| `infrastructure/` | Adaptadores en memoria y reloj del sistema | `application` y `domain` |
| `presentation/` | Prototipo estático desacoplado | `application` y `domain` |

`demo.py` es la **raíz de composición**: el único lugar que crea los adaptadores y los entrega a los casos
de uso.

### Patrones de diseño utilizados

| Patrón | Dónde se usa |
|---|---|
| Puertos y adaptadores (hexagonal) | `domain/puertos/` y `infrastructure/adaptadores/` |
| Inyección de dependencias y raíz de composición | Constructores de los casos de uso; `demo.py` |
| Servicio de aplicación | `application/casos_de_uso/` |
| Entidad y objeto de valor | `Asistente`, `Turno`, `Reserva`, `CierreMensual`; `FranjaHoraria`, `Semana`, `PeriodoMensual`… |
| Servicio de dominio | `ServicioAsignacionTurnos`, `ServicioReservas`, `CalculadoraCierreMensual` |
| Repositorio | Colecciones de agregados con consultas por necesidad del caso de uso |
| Estrategia | `Reloj`, `Notificador`, `GeneradorArchivoBecas` (formato del archivo aislado) |
| Objeto de transferencia de datos | Entradas y salidas de los casos de uso |
| Instantánea y versionado con vigencia | `CierreMensual` conserva las tarifas y topes usados; `TopeSemanalVigente`, `TarifasVigentes` |
| Operación idempotente | `CerrarMes`: reintentar no duplica ni recalcula |
| Dobles de prueba (fake y espía) | Adaptadores en memoria, `RelojFalso`, espías de repositorios |
| Funciones de aptitud | Convierten las reglas de arquitectura en pruebas que fallan el build |

El detalle completo está en [`docs/diseno/10-patrones.md`](docs/diseno/10-patrones.md) y en los 14 ADR de
[`docs/diseno/06-adr.md`](docs/diseno/06-adr.md).

---

## ▶️ Instalación y ejecución

Requiere **Python 3.10 o superior**.

```bash
# 1. Crear el entorno virtual
python -m venv .venv

# 2. Activarlo
.venv\Scripts\activate          # Windows
source .venv/bin/activate        # Linux / Mac

# 3. Instalar las dependencias
pip install -r requirements.txt
```

**Correr las pruebas** (suite completa con dobles, sin base de datos ni red):

```bash
pytest
```

**Ejecutar la demostración** de los tres casos de uso sobre los mismos repositorios, con reloj falso para
que el resultado sea reproducible:

```bash
python demo.py
```

**Ver las pantallas** (prototipo con datos simulados, sin conexión a la base de datos):

```bash
python -m http.server 8765 --directory presentation
```

y abrir <http://localhost:8765>.

---

## 📚 Documentación

| Documento | Contenido |
|---|---|
| [`docs/descripcion-del-proyecto.md`](docs/descripcion-del-proyecto.md) | Descripción general del proyecto y estado de los entregables |
| [`docs/enunciado.md`](docs/enunciado.md) | Enunciado original del proyecto |
| [`docs/contratos.md`](docs/contratos.md) | Contratos de los tres casos de uso con poscondiciones (PC) y extensiones (E) numeradas |
| [`docs/modelo-de-dominio.md`](docs/modelo-de-dominio.md) | Entidades, invariantes, estados y decisiones del dominio |
| [`docs/puertos.md`](docs/puertos.md) | Firmas de los puertos y de los adaptadores en memoria |
| [`docs/diseno/`](docs/diseno/README.md) | Documento de diseño en 15 secciones (requerimientos, casos de uso, arquitectura, ADR, clases, patrones, trazabilidad, UX/UI, base de datos…) |
| [`docs/bd/compulab.sql`](docs/bd/compulab.sql) | Esquema de PostgreSQL 14 (solo diseño) y su script de validación |
| [`acuerdos-compulab.md`](acuerdos-compulab.md) | Acuerdos del equipo, alcance y supuestos adoptados |
| [`tests/README.md`](tests/README.md) | Cómo están organizadas las pruebas |

---

## 👥 Equipo

Cada integrante tomó un caso de uso de punta a punta con sus entidades, puertos, adaptadores en memoria y
pruebas, más una parte del documento de diseño. Todo se integró por Pull Request con revisión cruzada.

| Integrante | Contributions | Perfil |
|---|---|---|
| **Cristian Borbón** | Caso de uso *Reservar máquina* (incluida la liberación a los 15 min con reloj inyectado), pantallas y justificación UX/UI; revisión cruzada del cierre de mes | [@Crisbor77](https://github.com/Crisbor77) |
| **Mathias Viquez** | Caso de uso *Asignar turno*, entidades compartidas (`Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`), redacción de los tres contratos, `demo.py` y trazabilidad | [@mathivl06](https://github.com/mathivl06) |
| **Daniel Liao** | Funciones de aptitud (las primeras en escribirse), caso de uso *Cerrar mes* con cálculo en `Decimal` e instantánea de tarifas, y diseño de la base de datos en PostgreSQL 14 | [@DanielLH5](https://github.com/DanielLH5) |

Entre los tres: acuerdos, contratos, entidades y puertos compartidos, revisión cruzada de cada PR y
evaluación grupal. El detalle de cada contribución está en
[`docs/diseno/12-evaluacion-grupal.md`](docs/diseno/12-evaluacion-grupal.md) y en las bitácoras de
[`docs/diseno/13-bitacora-individual.md`](docs/diseno/13-bitacora-individual.md).

---

<div align="center">

Proyecto del curso **Diseño de Software** · Escuela de Computación · TEC

</div>
