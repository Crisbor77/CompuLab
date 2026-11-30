# CompuLab · Acuerdos y plan de trabajo

> **Documento de referencia del equipo.** Dice qué se va a hacer, qué se acordó y qué falta por decidir. Si algo cambia, se actualiza aquí (ver el registro de cambios al final) y se avisa al equipo.

| | |
|---|---|
| **Proyecto** | CompuLab · curso Diseño de Software |
| **Entrega** | Lunes 30 de noviembre de 2026 |
| **Versión** | 1.5 · 29 de noviembre de 2026 |
| **Origen** | Revisión de `problemas-base-compulab.md` entre Daniel y sus compañeros, y revisión posterior de `revision_compulab_y_propuesta_agente.md` |

**Confirmación del equipo:** ☑ Cristian Borbón · ☑ Mathias Viquez · ☑ Daniel Liao

**Leyenda de estado:** Acordado · Supuesto adoptado; se cambia si el profesor indica otra cosa

---

## 1. Alcance

El núcleo ejecutable cubre **tres casos de uso de punta a punta**: asignar un turno, reservar una máquina y cerrar el mes. El resto del sistema (reclutamiento, cambios de turno, marcaje, reportes, etc.) **se diseña pero no se programa**. El enunciado completo está en `docs/enunciado.md`.

## 2. Qué se programa y qué solo se diseña

| Elemento | ¿Se programa? | Notas |
|---|---|---|
| Clases de dominio con invariantes | Sí | Atributos privados, invariantes en el constructor |
| Los 3 casos de uso | Sí | Con adaptadores en memoria y `demo.py` |
| Pruebas con dobles | Sí | Sin base de datos |
| 2 funciones de aptitud | Sí | Corren dentro de `pytest` |
| Pantallas | Sí | HTML, CSS y JavaScript con datos simulados |
| README | Sí | Máximo 10 líneas |
| Base de datos PostgreSQL 14 | Solo diseño | Diagrama y script `.sql`; no se conecta al código |
| Despliegue en contenedores Linux | Solo diseño | Diagrama de despliegue y ADR. `Dockerfile` opcional (ver sección 8) |
| Alta disponibilidad y rendimiento | Solo diseño | ADR: varias copias del sistema, réplica de la BD, procesos pesados aparte |
| Concurrencia | Solo diseño | ADR y diseño de BD (ver sección 4.10) |
| API REST | No | Fuera del alcance |
| Procesos programados (liberar reservas, vencer ofertas, cierre el día 1) | Solo diseño | La **lógica** (por ejemplo, "reserva vencida a los 15 min") sí se programa y se prueba con reloj falso; el programador que la dispara no |
| Autenticación y roles | Solo diseño | Directorio institucional como sistema externo |

## 3. Arquitectura y tecnología

| # | Decisión | Estado |
|---|---|---|
| 3.1 | **Python 3.10+** y **pytest**. Todo software de código abierto | ✅ |
| 3.2 | **Arquitectura hexagonal** (puertos y adaptadores) como **monolito modular** | ✅ |
| 3.3 | Cuatro carpetas: `domain`, `application`, `infrastructure`, `presentation` | ✅ |
| 3.4 | **Regla de dependencia:** las capas externas pueden usar las internas, nunca al revés. `domain` no importa `application`, `infrastructure` ni `presentation` | ✅ |
| 3.5 | `domain` no usa directamente red, archivos ni el reloj del sistema. Todo eso entra por `Protocol` inyectados | ✅ |
| 3.6 | Repositorios iniciales **en memoria** | ✅ |
| 3.7 | Frontend desacoplado, con datos simulados y sin conexión a la BD | ✅ |
| 3.8 | PostgreSQL 14 y contenedores Linux como restricción de la Escuela (solo diseño) | ✅ |
| 3.9 | Los seis objetos de valor ya implementados se mantienen (`FranjaHoraria`, `Semana`, `Semestre`, `PeriodoMensual`, `BloqueDisponibilidad`, `TopeSemanalVigente`) | ✅ (supuesto 1, ver sección 8) |

## 4. Decisiones de diseño del dominio

### 4.1 Contratos antes del código ✅
Antes de programar, se escriben los 3 contratos en `docs/contratos.md`: actor, precondiciones, flujo principal, **poscondiciones numeradas (PC1, PC2…)** y **extensiones numeradas (E1, E2…)**. Cada prueba lleva en su nombre el código que cubre (por ejemplo `test_asignar_turno_pc2_...`).

### 4.2 Entidades ✅
- **Compartidas (se definen entre los tres):** `Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`, reutilizando los objetos de valor existentes.
- **Por caso de uso:** `Reserva` (reservar máquina) y `CierreMensual` (cerrar mes) las define quien haga ese caso, siguiendo las mismas convenciones.
- **Convenciones para todas:** atributos privados (`_nombre`), invariantes en el constructor, comportamiento dentro de la entidad (no modelo anémico).
- **Reparto de las reglas** (cada entidad valida lo que conoce; el servicio valida lo que exige consultar otras entidades):

  | Quién | Qué valida |
  |---|---|
  | `Asistente` | Que esté activo, que el bloque estuviera en su disponibilidad declarada y cuál es su tope de la semana (`tope_para(semana)`) |
  | `Turno` | Sus propios invariantes (inicio antes del fin, una sola persona responsable) y si se traslapa con otro turno |
  | **Servicio de dominio** (`domain/servicios/`) | Las reglas que requieren consultar otros turnos: traslapes con los turnos ya asignados al asistente (aunque sean de otro laboratorio o campus) y horas acumuladas en la semana. Recibe los turnos ya cargados por el caso de uso |

  Con este reparto las entidades siguen teniendo comportamiento y no quedan como simples contenedores de datos (modelo anémico).

### 4.3 Puertos y adaptadores ✅
- Interfaces (`Protocol`) **pequeñas, según lo que necesita cada caso de uso**, definidas **entre los tres en la Fase 1**. Un adaptador en memoria por agregado puede implementar varias.
- Puertos previstos: `Reloj`, `Notificador`, `GeneradorArchivoBecas`, `ConfiguracionTarifas` y los repositorios (asistentes, turnos, reservas, marcajes, cierres).
- **Consulta compartida de apertura** (por ejemplo `laboratorio_abierto_en(laboratorio, franja)`), con versión en memoria, para que "reservar máquina" se pruebe sin esperar a "asignar turno".

### 4.4 Zona horaria ✅
Una sola zona para todo el sistema: `America/Costa_Rica` (UTC-6, sin horario de verano). El puerto `Reloj` devuelve siempre fechas en esa zona y todas las franjas se construyen en ella. Se anota en un ADR.

### 4.5 Turnos que cruzan la medianoche ✅
- **Se permiten** (el enunciado no los prohíbe). Se agrega una función que divide una franja por día (parecida a `dividir_por_semana`) y la verificación de disponibilidad revisa cada tramo.
- Supuesto 4 (sección 8): el enunciado no fija un horario de cierre de los laboratorios, así que los turnos nocturnos se permiten. Si el profesor indica que cierran antes de la medianoche, esta parte se elimina.

### 4.6 Dinero, tarifas y recargo ✅
- Se usa `Decimal` y **una sola regla de redondeo**, documentada.
- Las tarifas por categoría y el porcentaje de recargo **no son constantes**: entran por `ConfiguracionTarifas`, con vigencia.
- Al cerrar el mes, el `CierreMensual` **guarda una copia** de la tarifa, el recargo y los topes que usó.
- **Decisión (contrato 3):** el enunciado habla de un solo porcentaje de recargo, así que una hora que cumpla las dos condiciones (turno que empieza desde las 6 p. m. y fin de semana) se paga con **un solo recargo**, no acumulado. Aprobado por el equipo el 27/11/2026 y fijado en `docs/contratos.md`.

### 4.7 Tope semanal ✅
- `TopeSemanalVigente` guarda versiones. Para una semana aplica la versión con mayor `aplica_desde_semana` menor o igual a esa semana; si hay empate, la de `registrado_en` más reciente. Se implementa dentro de `Asistente` (por ejemplo `asistente.tope_para(semana)`) y se prueba el caso de corrección.
- El detalle exacto quedó fijado en `docs/contratos.md`.
- **Horas trabajadas por encima del tope:** el enunciado dice que no se pagan, pero quedan registradas. Interpretación aprobada por el equipo el 27/11/2026 para saber cuáles son las no pagables: se pagan las primeras horas de la semana en orden cronológico hasta alcanzar el tope, y las restantes quedan registradas sin pagar y se informan al coordinador de soporte.

### 4.8 Cierre mensual ✅
- **Si el mes ya está cerrado:** no se recalcula; se usa el resultado guardado.
- El cierre se **guarda antes** de generar el archivo.
- El archivo se genera **siempre desde el resultado guardado**. Así, si falla la generación, se puede repetir sin recalcular.
- Cada una se documenta como extensión del contrato y tiene su prueba.
- **No se implementa** un sistema de entregas, recibos ni reintentos externos (el pago y la entrega están fuera de alcance).

### 4.9 Marcajes incompletos al cerrar el mes ✅
El enunciado no dice qué pasa si al cerrar el mes existe una **entrada sin salida**. Como un mes cerrado no se recalcula ni se corrige, se decide:
- **El cierre se bloquea** y se devuelve la lista de asistentes con marcajes incompletos. No se guarda nada del cierre.
- Se documenta como una **extensión del contrato** de "cerrar mes", con su prueba.
- La corrección de esos marcajes (por parte del coordinador) se **diseña**, pero no se programa.
- **Decisión (contrato 3):** un turno o marcaje que cruza el fin de mes (por ejemplo, del 31 al 1) se divide por calendario: cada mes paga los minutos que caen dentro de él. Aprobado por el equipo el 27/11/2026.

### 4.10 Concurrencia ✅
No se programa un gestor de bloqueos (un `RLock` solo protege dentro de un proceso y no sirve con varias copias del sistema). Se documenta en el **ADR** y en el **diseño de BD**:
- Reservas de una misma máquina y turnos de un mismo asistente que se traslapen: **restricciones de exclusión** de PostgreSQL.
- **Tope semanal** y reglas que dependen de varios registros: las restricciones de exclusión no bastan; se protege bloqueando la fila del asistente durante la validación (`SELECT ... FOR UPDATE`) o con transacciones serializables.
- Opcional, si sobra tiempo: un candado simple en el adaptador en memoria, explicado como simulación de la transacción de la BD.

### 4.11 Funciones de aptitud ✅
Dos verificaciones dentro de `pytest` que **fallan el build**, hechas **desde el inicio, en paralelo** con contratos y entidades:
1. Las capas respetan la regla de dependencia.
2. `domain` no usa red, archivos ni reloj real (`requests`, `open`, `datetime.now`, `date.today`).

Cada verificador recibe una carpeta, y su prueba crea una carpeta temporal con una violación a propósito y exige que sea detectada. **Responsable:** Daniel, en un PR aparte. Son lo primero que queda funcionando, antes de que cualquier integrante o agente de IA escriba código de dominio (ver sección 6.2).

## 5. Pruebas

- pytest con dobles de prueba; **sin PostgreSQL**.
- Una prueba por cada poscondición de los tres contratos y una por cada extensión documentada.
- La lógica con tiempo (15 minutos de la reserva, recargo desde las 6 p. m. y fines de semana, mes cerrado que no se recalcula) se prueba con un reloj falso.

## 6. Forma de trabajo

| Regla | Estado |
|---|---|
| Cada cambio va en una **rama** y se integra con **Pull Request**; no se hace merge sin que lo revise al menos otra persona | ✅ |
| Commits pequeños, uno por tema | ✅ |
| README principal de **10 líneas en total** (descripción breve, instalar y correr pruebas), verificado en un entorno limpio. El README anterior quedó completo en `docs/descripcion-del-proyecto.md`. El enunciado se puede leer como que el límite aplica solo a las instrucciones de instalación y pruebas, pero se mantiene el README corto porque cumple con ambas lecturas | ✅ (PR #1 de "ordenar base" integrado) |
| Los saltos de línea (Windows/Linux) no se arreglan por ahora: es un detalle menor | ✅ |

### 6.1 Documentación: un solo conjunto ✅
No se crea una especificación técnica aparte. El material técnico (contratos, modelo de dominio, firmas de los puertos, manejo de errores) forma parte del **documento de diseño** que se entrega, y se escribe **una sola vez**.

**Mínimo para empezar a delegar trabajo** (a una persona o a un agente de IA):
1. `docs/contratos.md`: los tres contratos completos (precondiciones, flujo, poscondiciones PC y extensiones E).
2. Modelo de dominio: entidades, atributos, invariantes y estados.
3. Firmas de los puertos: métodos, parámetros, retornos y excepciones.

Lo demás (diagramas, ADR, UX/UI, diseño de BD, trazabilidad) se completa en paralelo.

### 6.2 Uso de agentes de IA ✅
El curso **permite** el uso de IA. Se acuerda lo siguiente:

- **La estructura real del repositorio es la referencia:** `domain/entidades/`, `domain/objetos_de_valor/`, `domain/puertos/`, `domain/servicios/`, `application/casos_de_uso/`, `infrastructure/adaptadores/en_memoria/` y `tests/` por capa. Los agentes **no renombran ni reorganizan carpetas** (las pruebas existentes dependen de esas rutas). No se crean carpetas `integration` ni `cli`.
- **Las funciones de aptitud van primero**, para que vigilen el código desde el inicio (ver 4.11).
- **Reparto del trabajo:** las fases compartidas (entidades, puertos y adaptadores en memoria) se hacen entre los tres. Después, **cada integrante usa el agente sobre su propio caso de uso**, con la misma documentación, y se integra por Pull Request con revisión cruzada.
- **Quien pide el código lo revisa antes del PR** y debe poder explicarlo y defenderlo (evaluación grupal y bitácora individual). Se recomienda dejar constancia del uso de IA en la bitácora.

**Reglas para el agente:**
- No modificar decisiones arquitectónicas sin autorización.
- No inventar reglas de negocio: si hay ambigüedad, la señala y pide una decisión.
- No modificar los seis objetos de valor existentes sin autorización.
- No introducir dependencias innecesarias ni funcionalidades fuera del alcance.
- No dejar pruebas fallidas para resolverlas después.
- No usar PostgreSQL en las pruebas de los casos de uso.
- Mantener trazabilidad entre contratos, código y pruebas.
- Inspeccionar el repositorio antes de modificar archivos.
- Informar qué archivos modificó, qué pruebas ejecutó y cuáles fueron los resultados.

## 7. Plan de trabajo (orientativo)

| Cuándo | Qué | Quién |
|---|---|---|
| **Lun 23** | Acuerdos, supuestos (sección 8), PR de ordenar base | Todos |
| **Mar 24** | Contratos, entidades compartidas, puertos y adaptadores en memoria | Los tres juntos |
| **Mar 24 →** | Funciones de aptitud, en paralelo | Daniel |
| **Mié 25 – Vie 27** | Un caso de uso por persona, con sus pruebas y adaptadores (con apoyo de agente según 6.2). Secciones del documento de diseño en paralelo | Cada uno, según el reparto de abajo |
| **Sáb 28 – Dom 29** | `demo.py`, pantallas, trazabilidad, integración | Todos |
| **Lun 30** | README final verificado, revisión cruzada y entrega | Todos |

**Reparto de casos de uso:**

| Caso de uso | Responsable |
|---|---|
| Asignar turno | Mathias Viquez |
| Reservar máquina | Cristian Borbón (también las pantallas) |
| Cerrar mes | Daniel Liao (también el diseño de la base de datos) |

**Reparto del documento de diseño** (detalle en `docs/diseno/12-evaluacion-grupal.md`):

| Integrante | Secciones |
|---|---|
| Mathias Viquez | 1 Requerimientos, 3 Atributos de calidad, 4 Restricciones, 11 Trazabilidad |
| Cristian Borbón | 2 Casos de uso, 9 Comportamiento, 14 UX/UI |
| Daniel Liao | 5 Arquitectura, 6 ADR, 7 Componentes, 8 Clases, 10 Patrones, 15 Base de datos |
| Los tres | 12 Evaluación grupal; cada uno, su bitácora en la 13 |

## 8. Supuestos adoptados

El enunciado deja cuatro puntos sin definir. El equipo decidió no depender de una respuesta del profesor: adopta el supuesto indicado, lo documenta y, si el profesor indica otra cosa, aplica el cambio de la última columna.

| # | Duda del enunciado | Supuesto adoptado | Si el profesor indica lo contrario |
|---|---|---|---|
| 1 | ¿Los objetos de valor inmutables con campos públicos cumplen "atributos privados"? | Sí cumplen: se mantienen como están (las entidades sí tienen atributos privados) | Se pasan a atributos privados con propiedades de solo lectura |
| 2 | ¿Basta con diseñar el despliegue en contenedores, o se espera un `Dockerfile`? | Basta el diseño: solo diagrama de despliegue y ADR | Se agrega un `Dockerfile` simple; el README sigue funcionando sin Docker |
| 3 | El enunciado dice que el archivo del cierre lo acepta **Becas**, pero que el resultado se entrega a **Planilla**. ¿Son lo mismo? | Sí: un solo archivo y formato (CSV provisional detrás del puerto `GeneradorArchivoBecas`) | Definir el formato para cada destino |
| 4 | ¿Los laboratorios tienen restricción de horario (cierran antes de la medianoche)? | No hay restricción: se mantiene el soporte de turnos nocturnos | Se elimina la división de turnos por día |

## 9. Mínimos exigidos (lista de verificación)

**A · Documento de diseño:** requerimientos, contexto y alcance · casos de uso · atributos de calidad · restricciones tecnológicas · arquitectura · decisiones ADR · componentes · clases · comportamiento · patrones · trazabilidad · evaluación grupal · bitácora individual · justificación de diseño UX/UI · diseño de BD.

**B · Núcleo ejecutable:**
- [x] Pantallas (front end con aspectos de UX/UI, sin conexión a la BD)
- [x] 3 casos de uso de punta a punta (asignar turno, reservar máquina, cerrar mes con archivo para Becas)
- [x] Clases de dominio con invariantes en el constructor y atributos privados, sin modelo anémico
- [x] Dependencias externas como `Protocol` inyectadas; sin red, archivos ni reloj reales en el dominio
- [x] Pruebas: una por poscondición de los 3 contratos y una por extensión, con dobles de prueba
- [x] 2 funciones de aptitud que fallen el build, cada una con su prueba de violación plantada
- [x] README de máximo 10 líneas que funcione

**Estado del entregable A:** las 15 secciones están completas en `docs/diseno/`, con el script de base de
datos en `docs/bd/`.

---

## Registro de cambios

| Fecha | Cambio |
|---|---|
| 2026-11-23 | v1.0: versión inicial a partir de la revisión de `problemas-base-compulab.md` |
| 2026-11-23 | v1.1: reparto de reglas entre entidades y servicio de dominio (4.2); nuevo punto de marcajes incompletos al cerrar el mes (4.9); nota sobre la interpretación del límite del README (6); se renumeraron los puntos 4.10 y 4.11 |
| 2026-11-25 | v1.2: nuevas secciones 6.1 (documentación en un solo conjunto, sin especificación técnica aparte) y 6.2 (uso de agentes de IA: estructura real del repositorio como referencia, un agente por caso de uso, reglas para el agente); funciones de aptitud primero (4.11); pendiente de definir las horas sobre el tope (4.7) |
| 2026-11-27 | v1.3: las cuatro preguntas pendientes para el profesor pasan a ser supuestos adoptados (sección 8) y ya no dependen de una respuesta; se actualizaron las referencias en `docs/` y en un comentario de `cierres.py` |
| 2026-11-27 | v1.4: el equipo aprobó las reglas que el enunciado no define (un solo recargo, tope semanal en orden cronológico, fin de mes por calendario, redondeo `ROUND_HALF_UP`, una reserva activa a la vez en lectura literal y rechazo de franjas en el pasado); `docs/contratos.md` y los ADR-004 y ADR-014 pasan a aceptados |
| 2026-11-29 | v1.5: se registra el reparto de casos de uso y del documento de diseño (sección 7), Daniel queda como responsable de las funciones de aptitud, el PR #1 figura como integrado y se marca completa la lista de verificación (sección 9) |