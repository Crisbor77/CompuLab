# 7. Componentes

Las firmas exactas de los puertos (métodos, parámetros, retornos) están en
[`docs/puertos.md`](../puertos.md). Aquí se muestra cómo se conectan los componentes.

## 7.1 Componentes programados

```mermaid
flowchart LR
    subgraph app [Casos de uso]
        AT[AsignarTurno]
        RM[ReservarMaquina]
        CM[CerrarMes]
    end
    subgraph dom [Dominio]
        SAT[ServicioAsignacionTurnos]
        SRV[ServicioReservas]
        CAL[CalculadoraCierreMensual]
        ENT[Entidades y objetos de valor]
    end
    subgraph pue [Puertos]
        P1[RepositorioAsistentes]
        P2[RepositorioLaboratorios]
        P3[RepositorioTurnos]
        P4[RepositorioMaquinas]
        P5[RepositorioReservas]
        P6[ConsultaAperturaLaboratorio]
        P7[RepositorioMarcajes]
        P8[ConsultaTurnos]
        P9[ConfiguracionTarifas]
        P10[RepositorioCierres]
        P11[GeneradorArchivoBecas]
        P12[Reloj]
        P13[Notificador]
    end
    AT --> SAT
    AT --> P1 & P2 & P3
    RM --> SRV
    RM --> P4 & P5 & P6 & P12
    CM --> CAL
    CM --> P1 & P7 & P8 & P9 & P10 & P11 & P12 & P13
    SAT & SRV & CAL --> ENT
```

| Componente | Responsabilidad | Interfaces que requiere |
|---|---|---|
| `AsignarTurno` | Coordina CU-05: carga, valida y persiste al final | `RepositorioAsistentes`, `RepositorioLaboratorios`, `RepositorioTurnos` |
| `ReservarMaquina` | Coordina CU-12 con el instante del reloj | `RepositorioMaquinas`, `RepositorioReservas`, `ConsultaAperturaLaboratorio`, `Reloj` |
| `CerrarMes` | Coordina CU-16: verifica, calcula, guarda, avisa y genera el archivo | `RepositorioMarcajes`, `RepositorioAsistentes`, `ConsultaTurnos`, `ConfiguracionTarifas`, `RepositorioCierres`, `GeneradorArchivoBecas`, `Notificador`, `Reloj` |
| `ServicioAsignacionTurnos` | Traslapes globales y tope por semana | Ninguna: recibe los turnos ya cargados |
| `ServicioReservas` | Una reserva vigente, 6 h por semana y máquina libre | Ninguna: recibe las reservas y el instante |
| `CalculadoraCierreMensual` | Minutos pagables y no pagables, recargo, monto e instantánea | Ninguna: recibe marcajes, asistentes, turnos y tarifas |

## 7.2 Adaptadores

| Adaptador (programado) | Implementa | Adaptador de producción (diseño) |
|---|---|---|
| `RepositorioAsistentesEnMemoria` | `RepositorioAsistentes` | Repositorio PostgreSQL |
| `RepositorioLaboratoriosEnMemoria` | `RepositorioLaboratorios` | Repositorio PostgreSQL |
| `RepositorioTurnosEnMemoria` | `RepositorioTurnos`, `ConsultaTurnos` | Repositorio PostgreSQL con `EXCLUDE` y `FOR UPDATE` |
| `RepositorioMaquinasEnMemoria` | `RepositorioMaquinas` | Repositorio PostgreSQL |
| `RepositorioReservasEnMemoria` | `RepositorioReservas` | Repositorio PostgreSQL con `EXCLUDE` |
| `ConsultaAperturaEnMemoria` | `ConsultaAperturaLaboratorio` | Consulta SQL sobre turnos |
| `RepositorioMarcajesEnMemoria` | `RepositorioMarcajes` | Repositorio PostgreSQL |
| `ConfiguracionTarifasEnMemoria` | `ConfiguracionTarifas` | Tabla de versiones de tarifas |
| `RepositorioCierresEnMemoria` | `RepositorioCierres` | Tablas de cierre con restricción única por periodo |
| `GeneradorArchivoBecasEnMemoria` | `GeneradorArchivoBecas` | Generador con el formato oficial de Becas, cuando se defina (supuesto 3) |
| `RelojFalso` / `RelojSistema` | `Reloj` | `RelojSistema` |
| `NotificadorEnMemoria` | `Notificador` | Correo institucional (SMTP del TEC) |

## 7.3 Componentes solo diseñados

| Componente | Responsabilidad | Interfaces nuevas que requeriría |
|---|---|---|
| Reclutamiento | CU-01 a CU-04 | `RepositorioConvocatorias`, `RepositorioPostulaciones` |
| Cambios de turno | CU-09 a CU-11 y CU-20; reutiliza `ServicioAsignacionTurnos` para revalidar | `RepositorioOfertas` |
| Marcaje | CU-14 y CU-19 | `RepositorioMarcajes` con escritura |
| Mantenimiento | CU-13; usa `Maquina` y `Reserva.cancelar()` | `RepositorioReservas` con consulta por máquina futura |
| Reportes | CU-15 y CU-18; lee de la réplica | `ConsultaReportes` |
| Acceso | CU-23 y autorización por rol y laboratorio | `DirectorioInstitucional` (LDAP, SAML u OIDC) |
| Programador | Dispara CU-16, CU-20, CU-21 y CU-22 en el trabajador | `Reloj` |
