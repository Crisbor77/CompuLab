# 14. Descripción y justificación del diseño UX/UI

Las pantallas están en `presentation/`. Para verlas:
`python -m http.server 8765 --directory presentation` y abrir `http://localhost:8765`.
Usan datos simulados, claramente identificados, y no se conectan a la base de datos (ADR-011).

## 14.1 Usuarios y tareas

| Pantalla | Usuario | Tarea principal | Contexto de uso |
|---|---|---|---|
| Asignar turno | Coordinador de laboratorio | Armar el horario semanal sin violar reglas | Escritorio, con tiempo, varias asignaciones seguidas |
| Reservar máquina | Estudiante | Conseguir una máquina en poco tiempo | Celular, muchas veces de camino al laboratorio |
| Cerrar mes | Coordinador de soporte | Cerrar el mes sin errores, una vez al mes | Escritorio; acción irreversible |

La navegación se organiza por **tarea**: cada pestaña dice qué se hace y, debajo, para quién (por
ejemplo, «Asignar turno» y debajo «Coordinación de laboratorio»). No se simula un inicio de sesión porque la autenticación real está
fuera del alcance.

## 14.2 Concepto visual

La idea del enunciado que une los tres casos es «el laboratorio está abierto mientras hay un turno».
Se convirtió en el elemento visual central: una **franja ámbar de apertura**, como un letrero de
«abierto». Aparece igual en los turnos de la grilla semanal y en la línea de tiempo de reservas, y el
ícono de la marca la repite debajo de la cuadrícula de máquinas.

El color se usa solo para comunicar estado, siempre con el mismo significado:

| Color | Significado |
|---|---|
| Ámbar | Laboratorio abierto o turno asignado |
| Azul | Acción del usuario o selección actual (borradores, botones, máquina elegida) |
| Verde | Regla que se cumple o máquina libre |
| Rojo | Regla incumplida, máquina ocupada o horas sin pagar |
| Gris tramado | Cerrado o fuera de servicio |

Ningún estado depende solo del color: cada uno lleva texto («Libre», «Reservada 09:00–11:00»,
«Fuera de servicio») e íconos (✓, ✕, !).

**Tipografía:** Atkinson Hyperlegible, diseñada para lectores con baja visión. Distingue caracteres
parecidos, como 0 y O o 1 e I, lo que importa en identificadores como PC-01 o T-0101. Las horas usan
cifras tabulares para que se alineen en tablas y grillas.

## 14.3 Principios aplicados (heurísticas de Nielsen)

| Heurística | Cómo se aplica |
|---|---|
| Visibilidad del estado del sistema | Lista de reglas que se actualiza al escribir; medidores de horas contra el tope y contra las 6 h; aviso flotante al completar cada acción. |
| Relación con el mundo real | Plano del laboratorio con la puerta; grilla semanal como la hoja de cálculo que ya usan; horas y fechas en español y en la hora de Costa Rica. |
| Control y libertad del usuario | El cierre pide confirmación y permite «Volver»; el borrador del turno se ve antes de asignarlo. |
| Consistencia | El mismo color y vocabulario en las tres pantallas; el botón dice exactamente lo que hace («Reservar PC-03», «Cerrar noviembre de 2026»). |
| Prevención de errores | Las reglas se muestran antes de enviar; las máquinas fuera de servicio no se pueden elegir; la aceptación fuera de lo declarado solo aparece cuando hace falta. |
| Reconocer antes que recordar | La disponibilidad declarada del asistente se dibuja en la grilla; las máquinas muestran su estado para el horario elegido. |
| Diseño minimalista | Una tarea por pantalla; sin decoración que no informe. |
| Ayuda para reconocer y corregir errores | Cada error dice qué pasó y cómo corregirlo, por ejemplo: «Le quedan 1 h esta semana; acorte el turno». El resumen de errores enlaza a cada campo. |

## 14.4 Estados de cada pantalla

| Estado | Ejemplo |
|---|---|
| Éxito | «Reservó PC-01 de 09:00 a 11:00. Preséntese antes de las 09:15.» |
| Error | Resumen «No se hizo la reserva» con cada motivo y su enlace al campo. |
| Vacío | «Noviembre de 2026 todavía no está cerrado»; un día sin turnos: «el laboratorio permanece cerrado». |
| Bloqueado | El cierre muestra la entrada sin salida de una asistente y el botón para corregirla. |
| Recuperado | Octubre aparece como cerrado y muestra el resultado guardado, sin recalcular. |

## 14.5 Accesibilidad (WCAG 2.1 AA como objetivo)

- Pestañas con el patrón WAI-ARIA: flechas para moverse, `aria-selected`, `aria-controls`.
- Cada campo tiene su etiqueta. Los errores marcan `aria-invalid` y el resumen recibe el foco.
- Los anuncios de éxito usan `aria-live` para lectores de pantalla.
- Foco visible de 3 px, enlace «Ir al contenido» y diálogo nativo `<dialog>` con el foco atrapado.
- Contraste de texto según AA, en tema claro y oscuro (`prefers-color-scheme`).
- Se respeta `prefers-reduced-motion`; la única animación es la aparición del aviso flotante.
- Las máquinas son botones con `aria-pressed` y una etiqueta que incluye su estado.

## 14.6 Diseño adaptable

- Desde 56 rem de ancho, formulario y visualización van en dos columnas; por debajo, se apilan.
- En el celular, el plano usa 3 columnas y la grilla semanal se desplaza dentro de su recuadro, sin
  desplazar la página.
- Los controles miden al menos 44 px de alto, el tamaño recomendado para tocar con el dedo.

Se verificó en el navegador a 1360 px y a 375 px, en tema claro y oscuro, sin errores de consola y
sin desplazamiento horizontal de la página.
