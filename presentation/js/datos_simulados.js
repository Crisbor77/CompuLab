"use strict";

// Datos exclusivamente demostrativos: no provienen de una API ni de PostgreSQL.
// Las horas se expresan en hora local de Costa Rica (UTC-6). Los montos de noviembre
// coinciden con los que calcula `python demo.py` para Ana y Bruno.
window.CompuLabMockData = Object.freeze({
  semanaHorario: {
    inicio: "2026-11-16",
    dias: ["2026-11-16", "2026-11-17", "2026-11-18", "2026-11-19", "2026-11-20", "2026-11-21", "2026-11-22"]
  },
  ahoraReservas: { fecha: "2026-11-18", hora: "07:00" },
  ahoraCierre: { fecha: "2026-12-01", hora: "08:00" },

  laboratorios: [
    { id: "LAB-1", nombre: "Laboratorio 1", campus: "Cartago" },
    { id: "LAB-2", nombre: "Laboratorio 2", campus: "Cartago" },
    { id: "LAB-SJ1", nombre: "Laboratorio San José 1", campus: "San José" },
    { id: "LAB-SJ2", nombre: "Laboratorio San José 2", campus: "San José" }
  ],

  // dia: 0 = lunes … 6 = domingo. Topes semanales en minutos.
  asistentes: [
    {
      id: "A-1", nombre: "Ana Rodríguez", categoria: "A", estado: "activo", topeMin: 900,
      disponibilidad: [
        { dia: 0, inicio: "07:00", fin: "13:00" },
        { dia: 2, inicio: "07:00", fin: "13:00" },
        { dia: 5, inicio: "07:00", fin: "13:00" }
      ]
    },
    {
      id: "A-2", nombre: "Bruno Mora", categoria: "B", estado: "activo", topeMin: 900,
      disponibilidad: [
        { dia: 0, inicio: "12:00", fin: "23:59" },
        { dia: 1, inicio: "12:00", fin: "23:59" },
        { dia: 3, inicio: "12:00", fin: "23:59" }
      ]
    },
    {
      id: "A-3", nombre: "Carla Jiménez", categoria: "A", estado: "activo", topeMin: 840,
      disponibilidad: [
        { dia: 2, inicio: "12:00", fin: "22:00" },
        { dia: 4, inicio: "08:00", fin: "18:00" }
      ]
    },
    {
      id: "A-4", nombre: "Diego Vargas", categoria: "B", estado: "dado de baja", topeMin: 600,
      disponibilidad: [{ dia: 1, inicio: "08:00", fin: "14:00" }]
    }
  ],

  turnos: [
    { id: "T-0101", laboratorio: "LAB-1", asistente: "A-1", fecha: "2026-11-16", inicio: "08:00", fin: "12:00" },
    { id: "T-0102", laboratorio: "LAB-1", asistente: "A-2", fecha: "2026-11-16", inicio: "12:00", fin: "16:00" },
    { id: "T-0103", laboratorio: "LAB-1", asistente: "A-2", fecha: "2026-11-17", inicio: "18:00", fin: "22:00" },
    { id: "T-0104", laboratorio: "LAB-1", asistente: "A-1", fecha: "2026-11-18", inicio: "08:00", fin: "12:00" },
    { id: "T-0105", laboratorio: "LAB-1", asistente: "A-3", fecha: "2026-11-18", inicio: "12:00", fin: "16:00" },
    { id: "T-0106", laboratorio: "LAB-1", asistente: "A-3", fecha: "2026-11-18", inicio: "17:00", fin: "21:00" },
    { id: "T-0107", laboratorio: "LAB-1", asistente: "A-2", fecha: "2026-11-19", inicio: "12:00", fin: "18:00" },
    { id: "T-0108", laboratorio: "LAB-1", asistente: "A-1", fecha: "2026-11-21", inicio: "08:00", fin: "12:00" },
    { id: "T-0201", laboratorio: "LAB-SJ1", asistente: "A-3", fecha: "2026-11-20", inicio: "08:00", fin: "12:00" }
  ],

  maquinas: [
    "PC-01", "PC-02", "PC-03", "PC-04", "PC-05", "PC-06",
    "PC-07", "PC-08", "PC-09", "PC-10", "PC-11", "PC-12"
  ].map(function (id) {
    return { id: id, laboratorio: "LAB-1", enServicio: id !== "PC-07" };
  }),

  reservas: [
    { id: "R-0301", estudiante: "E-210", maquina: "PC-02", fecha: "2026-11-18", inicio: "09:00", fin: "11:00" },
    { id: "R-0302", estudiante: "E-233", maquina: "PC-05", fecha: "2026-11-18", inicio: "10:00", fin: "12:00" },
    { id: "R-0303", estudiante: "E-118", maquina: "PC-01", fecha: "2026-11-18", inicio: "13:00", fin: "14:30" }
  ],

  estudiante: {
    id: "E-100", nombre: "Luis Solís",
    // Reservas ya usadas esta semana (lunes 16 y martes 17): 4 h de las 6 permitidas.
    minutosSemana: 240,
    reservaVigente: null
  },

  tarifas: { vigenteDesde: "2026-07-01", A: 1500, B: 1800, recargo: 0.25 },

  cierres: {
    "2026-10": {
      estado: "cerrado",
      cerradoEn: "2026-11-01 08:00",
      lineas: [
        { asistente: "A-1", categoria: "A", trabajados: 2400, pagables: 2400, noPagables: 0, recargo: 720, monto: 64500.00 },
        { asistente: "A-2", categoria: "B", trabajados: 1800, pagables: 1800, noPagables: 0, recargo: 900, monto: 60750.00 }
      ]
    },
    "2026-11": {
      estado: "abierto",
      marcajesIncompletos: [
        { id: "M-0917", asistente: "A-3", turno: "T-0198", entrada: "2026-11-27 16:58", salidaSugerida: "21:00" }
      ],
      // Resultado que calcularía el núcleo una vez corregido el marcaje.
      lineas: [
        { asistente: "A-1", categoria: "A", trabajados: 2868, pagables: 2868, noPagables: 0, recargo: 955, monto: 77668.75 },
        { asistente: "A-2", categoria: "B", trabajados: 1973, pagables: 1915, noPagables: 58, recargo: 958, monto: 64635.00 },
        { asistente: "A-3", categoria: "A", trabajados: 1500, pagables: 1500, noPagables: 0, recargo: 240, monto: 39000.00 }
      ]
    }
  }
});
