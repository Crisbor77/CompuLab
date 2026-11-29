# 12. Evaluación grupal

> **Plantilla para completar por el equipo.** Esta sección refleja la experiencia del grupo y no se
> puede redactar por ustedes. Las preguntas guían la reflexión.

## 12.1 Integrantes y reparto

Las fases compartidas (acuerdos, contratos, entidades, puertos y adaptadores en memoria) se hicieron entre
los tres. Después, cada integrante tomó un caso de uso con sus pruebas y una parte del documento de
diseño, y todo se integró por Pull Request con revisión cruzada (acuerdos v1.2, §6 y §7).

| Integrante | Responsabilidades principales | Secciones del documento | Partes del código |
|---|---|---|---|
| Cristian Borbón | Responsable del caso de uso **Reservar máquina**, incluida la regla de vencimiento a los 15 minutos con reloj inyectado. Diseño e implementación de las pantallas y su justificación UX/UI. Revisión cruzada de los PR de cierre de mes. | 2 Casos de uso, 9 Comportamiento, 14 UX/UI | `domain/entidades/reserva.py`, `domain/servicios/reservas_maquinas.py`, `application/casos_de_uso/reservar_maquina.py`, adaptadores de máquinas, reservas, apertura y reloj, `presentation/`, `tests/application/test_reservar_maquina.py`, `tests/domain/test_reserva.py` |
| Mathias Viquez | Responsable del caso de uso **Asignar turno** y de las entidades compartidas (`Asistente`, `Turno`, `Laboratorio`, `Maquina`, `Marcaje`). Redacción de los contratos de los tres casos de uso. Integración final: `demo.py`, verificación en un entorno limpio y trazabilidad entre contratos y pruebas. | 1 Requerimientos, 3 Atributos de calidad, 4 Restricciones, 11 Trazabilidad | `domain/entidades/` (compartidas), `domain/servicios/asignacion_turnos.py`, `domain/puertos/comunes.py`, `application/casos_de_uso/asignar_turno.py`, `demo.py`, `docs/contratos.md`, `docs/modelo-de-dominio.md`, `tests/application/test_asignar_turno.py`, `tests/domain/` (entidades compartidas) |
| Daniel Liao | Funciones de aptitud, implementadas primero, en un PR aparte (acuerdos §4.11). Responsable del caso de uso **Cerrar mes**, con el cálculo en `Decimal`, la instantánea de tarifas y topes, y el archivo para Becas. Diseño de la base de datos en PostgreSQL 14 y su validación. | 5 Arquitectura, 6 ADR, 7 Componentes, 8 Clases, 10 Patrones, 15 Base de datos | `tests/arquitectura/`, `domain/entidades/cierre_mensual.py`, `domain/servicios/cierre_mensual.py`, `domain/objetos_de_valor/tarifas_vigentes.py`, `application/casos_de_uso/cerrar_mes.py`, adaptadores de marcajes, tarifas, cierres y notificador, `docs/puertos.md`, `docs/bd/`, `tests/application/test_cerrar_mes.py` |
| Los tres | Acuerdos y preguntas al profesor, revisión de contratos, entidades, puertos y adaptadores compartidos, revisión cruzada de cada PR. | 12 Evaluación grupal (cada uno, su bitácora en la 13) | Revisión de todo el repositorio |

## 12.2 Qué funcionó

- ¿Qué decisiones tempranas ahorraron trabajo? (Por ejemplo: contratos antes del código, funciones
  de aptitud primero, acuerdos escritos.)
- ¿Qué práctica de trabajo en equipo mantendrían? (Ramas y Pull Requests, revisión cruzada.)

## 12.3 Qué mejorar

- ¿Qué decisión costó rehacer trabajo?
- ¿Qué se entregó con menos calidad de la esperada y por qué?

## 12.4 Uso de herramientas de IA

Los acuerdos (§6.2) permiten el uso de agentes de IA con reglas explícitas. Describan cómo se usaron,
cómo se revisó lo generado y qué tuvieron que corregir o rechazar.

## 12.5 Autoevaluación

| Criterio | Puntaje (1 a 5) | Justificación |
|---|---|---|
| Cumplimiento del enunciado | 5 | Los tres casos de uso (asignar turno, reservar máquina y cerrar mes) funcionan de punta a punta con adaptadores en memoria y `demo.py`. Las clases de dominio validan sus invariantes en el constructor y usan atributos privados, las dependencias externas son `Protocol` inyectados, hay pantallas con datos simulados y el README tiene 10 líneas. Están las 15 secciones del documento de diseño. Los puntos que el enunciado no define se documentaron como supuestos y reglas aprobadas (acuerdos v1.4). |
| Calidad del diseño | 5 | Arquitectura hexagonal como monolito modular, con 14 ADR que explican contexto, decisión y alternativas descartadas. Hay diagramas de componentes, clases y comportamiento. La concurrencia, la alta disponibilidad y el despliegue se resolvieron en el diseño de la base de datos y los ADR, y el esquema PostgreSQL se probó con un script de restricciones. Las reglas que cambian (tarifas, recargo, topes) tienen vigencia y el cierre guarda una copia de los parámetros. |
| Calidad del código y las pruebas | 5 | 303 pruebas con dobles, sin base de datos. Los 42 códigos de poscondiciones y extensiones de los contratos tienen su prueba con el código en el nombre. Dos funciones de aptitud (regla de dependencia entre capas y aislamiento del dominio) corren dentro de pytest, y cada una tiene una prueba que le planta una violación. Los cálculos de dinero usan `Decimal` con una sola regla de redondeo. |
| Colaboración y comunicación | 5 | Los acuerdos del equipo se versionaron (v1.0 a v1.4) con registro de cambios y confirmación de los tres integrantes. El trabajo pasó por ramas y Pull Requests (#1 y #2), y los commits del 25 y 26/11 tienen tres coautores. Las dudas del enunciado se resolvieron como supuestos documentados, y no dependieron de un solo integrante. |
| Gestión del tiempo | 5 | El núcleo ejecutable (dominio, tres casos de uso, demo y pantallas) quedó terminado el 26/11. El plan lo preveía hasta el 28 y 29/11, así que se adelantó. El resto del tiempo se usó en revisión, trazabilidad, documentación y cierre de decisiones pendientes antes de la entrega del 30/11. |
