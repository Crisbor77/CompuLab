# Proyecto Diseño · Administración de Laboratorios CompuLab

Proyecto para hacer en grupos de 3

Entrega 30 Noviembre

La Escuela de Computación mantiene abiertos cuatro laboratorios de cómputo repartidos en dos campus. No los atiende personal administrativo: los cubren asistentes estudiantiles, estudiantes con beca de asistencia que trabajan por turnos y a quienes se les paga por hora.

De los laboratorios responde la Coordinación de Soporte. Quien la dirige, el coordinador de soporte, es además el coordinador de asistentes: es quien abre la convocatoria cada semestre, recibe las postulaciones, hace las entrevistas y decide quién queda como asistente y en qué categoría. Esa decisión no es menor, porque la categoría es la que determina cuánto se le paga la hora.

Cada laboratorio tiene, además, un coordinador de laboratorio. Es quien arma el horario de su laboratorio al inicio del semestre y quien aprueba o rechaza los cambios de turno del día a día. Los coordinadores de laboratorio le responden al coordinador de soporte: él ve lo de todos los laboratorios, ellos solo lo del suyo, y es él quien resuelve cuando algo se sale de lo normal.

Al laboratorio entran, por último, los estudiantes de la Escuela que vienen a trabajar. No son asistentes ni coordinan nada: reservan una máquina y la usan. Son los más numerosos y los que más se quejan cuando algo no funciona.

Fuera de la Escuela hay dos sistemas con los que hay que entenderse. El directorio institucional, que lo opera el Centro de Cómputo, es el que dice quién es quién cuando alguien entra. Y la oficina de Becas, que una vez al mes recibe lo que hay que pagarle a cada asistente.

Actualmente  el horario vive en una hoja de cálculo compartida, las postulaciones llegan por correo, los cambios de turno se acuerdan por mensajería y las máquinas se ocupan por orden de llegada. De ahí salen los mismos problemas todos los semestres: turnos que quedan sin cubrir y que nadie nota hasta que el laboratorio abre tarde; cambios que el coordinador nunca registra, así que a fin de mes las horas que se reportan no son las que alguien trabajó de verdad; asistentes que pasan el tope de horas que su beca permite y se enteran un mes después, cuando Becas rechaza el reporte; y estudiantes que llegan al laboratorio y se encuentran con que no hay máquina libre, o peor, con que el laboratorio está cerrado porque el asistente no llegó.

La Escuela quiere un sistema que ordene las cuatro cosas: el reclutamiento, el horario, el uso de las máquinas y el pago.

Para el proceso de selección de asistentes, se tiene que cada semestre la Coordinación de Soporte abre una convocatoria. Un estudiante se postula indicando en qué bloques horarios podría trabajar y en cuáles laboratorios le serviría. El coordinador de soporte revisa las postulaciones y cita a entrevista a las que le interesan; de la entrevista queda registrado quién la hizo, cuándo y con qué resultado. Después decide: puede admitir al estudiante, y entonces le asigna una categoría —hay dos, y cada una tiene su tarifa por hora—, o puede rechazarlo. Un rechazado se puede volver a postular el semestre siguiente sin ningún impedimento.

Un asistente admitido queda activo mientras dure el semestre. Puede renunciar antes, o el coordinador de soporte puede darlo de baja; en cualquiera de los dos casos sus turnos que todavía no han ocurrido quedan sin cubrir, y alguien tiene que enterarse de eso a tiempo para reasignarlos. A un asistente que ya no está activo no se le puede asignar ningún turno nuevo.

La Oficina de Becas, que no usa el sistema, le fija a cada asistente un tope de horas por semana. El coordinador de soporte lo registra cuando admite al estudiante y puede corregirlo después si Becas se lo cambia.

Con los asistentes ya admitidos, cada coordinador de laboratorio arma el horario del suyo. Un turno es un laboratorio, un día, una hora de inicio, una hora de fin y exactamente una persona responsable: no existen turnos sin asistente ni turnos compartidos entre dos. Al armarlo hay tres cosas que el sistema no puede dejar pasar. La primera es que a nadie se le asigne un turno que se traslape con otro que ya tenga, aunque sean de laboratorios distintos y aunque queden en campus distintos. La segunda es que nadie supere, en ninguna semana, el tope de horas que Becas le fijó. Y la tercera es que no se le asigne a alguien un bloque que no había declarado como disponible en su postulación, salvo que el propio asistente lo acepte.

El coordinador de laboratorio solo arma y modifica el horario de su laboratorio. El coordinador de soporte puede ver y modificar el de todos.

Un asistente que no puede cubrir un turno suyo lo ofrece a otros estudiantes para que lo cubran. La oferta queda visible para los demás asistentes del mismo laboratorio, y el primero que la tome se queda con el turno, sujeto a que el coordinador de laboratorio lo apruebe. El coordinador puede rechazarlo sin dar razón. Al aprobar, el sistema tiene que verificar otra vez lo mismo que verificó al armar el horario: que a quien lo toma no le quede un traslape y que no se pase de su tope semanal. Si alguna de las dos cosas falla, el cambio no se puede aprobar, por más que los dos asistentes estén de acuerdo.

Una oferta que nadie tomó vence veinticuatro horas antes de que empiece el turno, y el turno vuelve a ser responsabilidad de quien lo ofreció. Quien ofreció también puede retirar su oferta mientras nadie la haya tomado.

El asistente marca entrada cuando llega y salida cuando se va; lo hace de pie en la puerta del laboratorio, con el celular. Lo que se registra para efectos de pago es lo que estuvo de verdad, no lo que decía el horario. Si un turno termina sin que nadie haya marcado entrada, queda como no cubierto y el coordinador de laboratorio tiene que enterarse, porque esa es justamente la hora en que el laboratorio estuvo cerrado. El coordinador puede consultar, para cualquier semana, cuáles turnos están sin asignar y cuáles terminaron sin cubrirse.

Mientras hay un turno en curso, el laboratorio está abierto. Cuando no lo hay, está cerrado. Esto importa más de lo que parece, porque de ahí cuelga todo lo de las máquinas.

Cada laboratorio tiene un número fijo de máquinas, cada una con su identificador. Cualquier estudiante de la Escuela puede reservar una, y las reglas que la Coordinación de Soporte quiere que se respeten son estas. Solo se puede reservar dentro de una franja en que el laboratorio vaya a estar abierto, es decir, en que haya un turno de asistente cubriéndola; si el turno se cae porque nadie lo cubrió, las reservas de esa franja no tienen sentido y hay que avisarle a quien reservó. Una reserva no puede pasar de dos horas. Un estudiante no puede tener más de una reserva activa a la vez ni acumular más de seis horas reservadas en una misma semana. Y si no se presenta dentro de los primeros quince minutos, la reserva se libera sola y la máquina vuelve a estar disponible para quien llegue.

El asistente de turno puede marcar una máquina como fuera de servicio cuando se daña, y entonces las reservas futuras que haya sobre esa máquina se cancelan y hay que avisarles a los estudiantes afectados. Una máquina fuera de servicio vuelve a estar disponible cuando el asistente o el coordinador registra que ya se arregló. Al coordinador de soporte le interesa poder ver, por laboratorio y por semana, cuántas máquinas estuvieron fuera de servicio y cuánto se usaron las demás, porque con eso justifica el presupuesto del año siguiente.

El primer día de cada mes se cierra el mes anterior. El sistema consolida, por asistente, las horas que efectivamente trabajó según sus marcas de entrada y salida, y calcula cuánto hay que pagarle. La tarifa base es la de su categoría, la que le asignó el coordinador de soporte en la entrevista. Las horas de turnos que empiezan a las seis de la tarde o después, y las de sábado y domingo, se pagan con un recargo. Las horas trabajadas por encima del tope semanal no se pagan —el sistema debió impedir que se asignaran, pero si de todos modos se trabajaron quedan registradas y sin pagar, y el coordinador de soporte tiene que saberlo—.

Las tarifas de cada categoría y el porcentaje del recargo los fija la Coordinación de Soporte y, según ellos mismos advierten, se los cambian casi cada semestre y casi nunca con tiempo.

El resultado del cierre se le entrega a Planilla. Un mes cerrado no se vuelve a calcular ni se corrige: si hubo un error, se arregla por fuera del sistema y se deja constancia.

El sistema debe de responder siempre de manera rápida, y debe de contar con alta disponibilidad, overhead como procesos de matrícula, finales de semestre etc, no deben de afectar el funcionamiento de este nuevo sistema.

La Escuela no eligió la tecnología, pero sí puso condiciones, y ninguna es negociable por el equipo. El sistema se despliega en la infraestructura del TEC, que son contenedores Linux y PostgreSQL en su versión 14; no hay presupuesto para una nube externa y tampoco para licencias, así que todo lo que se use tiene que ser de código abierto.

En esta primera parte, no se van a incluir:

- La asignación de las becas y sus requisitos. El sistema recibe la categoría y el tope de horas que decide la Coordinación de Soporte; no los calcula ni los discute.

- El pago propiamente dicho. Solamente se realiza el cálculo.

- El inventario de hardware más allá de saber qué máquinas hay en cada laboratorio y si están o no en servicio.

## Entregables

### A · Documento de diseño

1. Requerimientos, contexto y alcance

2. Casos de uso

3. Atributos de Calidad

4. Restricciones tecnológicas

5. Arquitectura

6. Decisiones ADR

7. Componentes

8. Clases

9. Comportamiento

10. Patrones

11. Trazabilidad

12. Evaluación grupal

13. Bitácora individual

14. Descripción y Justificación de diseño UX UI

15. Diseño de BD

### B · Núcleo ejecutable

| Qué | Mínimo exigido |
| --- | --- |
| Pantallas | Front End, no hace falta que se pegue a la base de datos, deben de tomar en cuenta aspectos de diseño estudiados para la UX/UI |
| Casos de uso implementados | Tres, de punta a punta: asignar un turno a un asistente, con todas las reglas que eso tiene que respetar; reservar una máquina, con las suyas; y cerrar el mes, calculando el pago de cada asistente y generando el archivo que Becas acepta. El resto del sistema se diseña, pero no hace falta programarlo. |
| Clases de dominio | Con sus invariantes verificadas en el constructor y atributos privados. Nada de modelo anémico en las clases que tienen reglas. |
| Dependencias externas | Declaradas como interfaces (Protocol o clase abstracta) e inyectadas. Ningún acceso real a red, archivos o reloj dentro del dominio. |
| Pruebas | Al menos una por cada poscondición de los tres contratos entregados, y una por cada extensión documentada. Con dobles de prueba, no con base de datos. |
| Funciones de aptitud | Al menos dos que verifiquen una propiedad del diseño —por ejemplo la regla de dependencia entre capas— y que fallen el build. Cada una con su prueba que le planta una violación a propósito y exige que la encuentre. |
| README | Cómo instalar y cómo correr las pruebas, en no más de diez líneas. Si no corre siguiendo el README, no corre. |
