# 11. Trazabilidad

## 11.1 Requerimientos → casos de uso → implementación

| Requerimiento | Caso de uso | Contrato | Código | Pruebas |
|---|---|---|---|---|
| RF-08 Turno con un solo responsable | CU-05 | PC1, E1 | `Turno.__init__` | `test_asignar_turno_pc1_*`, `test_asignar_turno_e1_*`, `tests/domain/test_turno.py` |
| RF-09 Sin traslapes en ningún laboratorio | CU-05 | PC3, E7 | `ServicioAsignacionTurnos.verificar_sin_traslapes` | `test_asignar_turno_pc3_*`, `test_asignar_turno_e7_*` |
| RF-10 Tope semanal | CU-05 | PC4, E8, E9 | `ServicioAsignacionTurnos.verificar_tope_semanal`, `Asistente.tope_para` | `test_asignar_turno_pc4_*`, `test_asignar_turno_e8_*`, `test_asignar_turno_e9_*` |
| RF-11 Disponibilidad o aceptación | CU-05 | PC5, E6 | `Asistente.tiene_disponible`, `verificar_puede_recibir` | `test_asignar_turno_pc5_*`, `test_asignar_turno_e6_*` |
| RF-12 Solo asistentes activos | CU-05 | E4, E5 | `Asistente.verificar_puede_recibir` | `test_asignar_turno_e4_*`, `test_asignar_turno_e5_*` |
| RF-07 Tope versionado | CU-05 (uso), CU-07 (diseño) | — | `Asistente.tope_para`, `corregir_tope` | `tests/domain/test_asistente.py` (tope) |
| RF-21 Abierto si hay turno | CU-12 | E6 | `Laboratorio.esta_abierto_en`, `ConsultaAperturaEnMemoria` | `test_reservar_maquina_e6_*`, `tests/domain/test_laboratorio_maquina_marcaje.py` |
| RF-23 Reservar dentro de la franja abierta | CU-12 | PC1, PC2, E1, E2 | `ReservarMaquina`, `Reserva.verificar_que_no_empezo` | `test_reservar_maquina_pc1_*`, `pc2_*`, `e1_*`, `e2_*` |
| RF-24 Máximo 2 h | CU-12 | E3 | `Reserva.verificar_duracion` | `test_reservar_maquina_e3_*`, `tests/domain/test_reserva.py` |
| RF-25 Una reserva activa y 6 h por semana | CU-12 | PC4, PC5, E7, E8 | `ServicioReservas` | `test_reservar_maquina_pc4_*`, `pc5_*`, `e7_*`, `e8_*` |
| RF-26 Liberación a los 15 min | CU-12, CU-21 | PC6 | `Reserva.vencio_por_inasistencia_en`, `vencer_si_corresponde` | `test_reservar_maquina_pc6_*`, `tests/domain/test_reserva.py` (14, 15 y 16 min) |
| RF-22, RF-28 Máquinas y servicio | CU-12, CU-13 | PC3, E4, E5, E9 | `Maquina`, `ServicioReservas.verificar_maquina_libre` | `test_reservar_maquina_pc3_*`, `e4_*`, `e5_*`, `e9_*` |
| RF-30 Cierre con marcajes reales | CU-16 | PC1, E1, E3, E4 | `CerrarMes`, `CalculadoraCierreMensual`, `Marcaje` | `test_cerrar_mes_pc1_*`, `e1_*`, `e3_*`, `e4_*` |
| RF-31 Tarifa por categoría y recargo | CU-16 | PC2, E5 | `CalculadoraCierreMensual`, `TarifasVigentes` | `test_cerrar_mes_pc2_*`, `e5_*` |
| RF-32 Horas sobre el tope no se pagan y se avisan | CU-16 | PC3, PC7 | `CalculadoraCierreMensual._linea`, `CerrarMes` | `test_cerrar_mes_pc3_*`, `pc7_*` |
| RF-33 Tarifas configurables | CU-16, CU-17 | PC4 | `ConfiguracionTarifas`, `CierreMensual.tarifas_usadas` | `test_cerrar_mes_pc4_*`, `tests/domain/test_tarifas_vigentes.py` |
| RF-34 Archivo para Becas; mes cerrado no cambia | CU-16 | PC5, PC6, E2, E6 | `RepositorioCierres`, `GeneradorArchivoBecas` | `test_cerrar_mes_pc5_*`, `pc6_*`, `e2_*`, `e6_*` |
| RF-01 a RF-06, RF-13 a RF-20, RF-27, RF-29, RF-35 | CU-01 a CU-04, CU-06 a CU-11, CU-13 a CU-15, CU-18 a CU-23 | — | Solo diseño (secciones 2, 7, 9 y 15) | — |

## 11.2 Atributos de calidad → decisiones → verificación

| Atributo | Decisión | Verificación |
|---|---|---|
| Rendimiento | ADR-007, índices GiST (sección 15) | Diseño; se mide con pruebas de carga en el despliegue |
| Disponibilidad | ADR-007, ADR-008, ADR-009 | `test_cerrar_mes_e2_*` y `e6_*` (idempotencia); el resto, diseño |
| Integridad | ADR-006, reglas en el dominio | Pruebas E7 y E8 de los contratos 1 y 2; restricciones `EXCLUDE` en el script SQL |
| Modificabilidad | ADR-005 | `test_cerrar_mes_pc2_usa_la_tarifa_vigente_de_cada_fecha`, `test_cerrar_mes_pc4_*` |
| Exactitud | ADR-004, ADR-013 | `test_cerrar_mes_pc2_redondeo_*`, `test_cerrar_mes_e3_*` |
| Capacidad de prueba | ADR-001, ADR-012 | `tests/arquitectura/` (28 pruebas) y suite sin base de datos |

## 11.3 Verificación automática

Un script revisó en la Etapa 8 que los **42 códigos** de `docs/contratos.md` (14 de asignar turno, 15
de reservar máquina y 13 de cerrar mes) tienen al menos una prueba cuyo nombre empieza con
`test_<caso>_<código>_`. No quedó ninguno sin prueba ni ninguna prueba de caso de uso sin código.
