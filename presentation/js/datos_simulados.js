"use strict";

// Datos exclusivamente demostrativos: no provienen de una API ni de PostgreSQL.
window.CompuLabMockData = Object.freeze({
  asignacionesTurnos: [
    {
      turnoId: "T-001",
      laboratorio: "Laboratorio 1",
      asistente: "Ana Rodríguez",
      fecha: "2026-11-23",
      horaInicio: "08:00",
      horaFin: "10:00"
    }
  ],
  reservasMaquinas: [
    {
      reservaId: "R-001",
      laboratorio: "Laboratorio 1",
      maquina: "PC-01",
      estudiante: "Luis Solís",
      fecha: "2026-11-23",
      horaInicio: "09:00",
      horaFin: "10:00"
    }
  ],
  cierreMensual: {
    periodo: "2026-10",
    estado: "simulado",
    pagos: [
      { asistente: "Ana Rodríguez", horas: 8, monto: 24000 }
    ]
  }
});
