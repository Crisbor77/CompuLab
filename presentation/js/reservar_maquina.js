"use strict";

// Vista «Reservar máquina» (contrato 2). Simula las reglas de ReservarMaquina:
// franja futura de hasta 2 h, laboratorio abierto (turnos que la cubren sin huecos),
// máquina en servicio y libre, una reserva vigente por estudiante y 6 h por semana.
(function () {
  const { util } = window.CompuLab;
  const estado = util.estado;
  const LABORATORIO = "LAB-1";
  const HORA_MIN = 7 * 60;
  const HORA_MAX = 23 * 60;
  const MAX_RESERVA = 120;
  const MAX_SEMANA = 360;
  const TOLERANCIA = 15;
  const DIAS = ["2026-11-18", "2026-11-19", "2026-11-20"];

  const $ = (id) => document.getElementById(id);
  const campos = { dia: $("reserva-dia"), inicio: $("reserva-inicio"), fin: $("reserva-fin"), maquina: $("reserva-maquina") };
  const estudiante = estado.estudiante;
  const ahora = { fecha: estado.ahoraReservas.fecha, minutos: util.aMinutos(estado.ahoraReservas.hora) };
  let consecutivo = 400;

  campos.dia.replaceChildren(...DIAS.map((d) => util.el("option", { value: d },
    d === ahora.fecha ? `Hoy, ${util.fechaLarga(d)}` : util.fechaLarga(d))));
  campos.maquina.replaceChildren(...estado.maquinas.map((m) => util.el("option", { value: m.id },
    m.enServicio ? m.id : `${m.id} (fuera de servicio)`)));
  campos.maquina.value = "PC-01";

  function solicitud() {
    return {
      fecha: campos.dia.value,
      inicio: util.aMinutos(campos.inicio.value),
      fin: util.aMinutos(campos.fin.value),
      maquina: estado.maquinas.find((m) => m.id === campos.maquina.value)
    };
  }

  function turnosDelDia(fecha) {
    return estado.turnos
      .filter((t) => t.laboratorio === LABORATORIO && t.fecha === fecha)
      .map((t) => ({ ...t, ini: util.aMinutos(t.inicio), f: util.aMinutos(t.fin) }))
      .sort((a, b) => a.ini - b.ini);
  }

  // Misma regla que Laboratorio.esta_abierto_en: turnos que cubren la franja sin huecos.
  function abiertoDurante(fecha, inicio, fin) {
    let cubierto = inicio;
    for (const t of turnosDelDia(fecha)) {
      if (t.ini > cubierto) break;
      cubierto = Math.max(cubierto, t.f);
      if (cubierto >= fin) return true;
    }
    return cubierto >= fin;
  }

  function reservasQueChocan(maquinaId, fecha, inicio, fin) {
    return estado.reservas.filter((r) => r.maquina === maquinaId && r.fecha === fecha &&
      util.traslapan(inicio, fin, util.aMinutos(r.inicio), util.aMinutos(r.fin)));
  }

  function evaluar(s) {
    const reglas = [];
    const valida = s.inicio !== null && s.fin !== null && s.fin > s.inicio;
    if (!valida) {
      return [{ estado: "falla", campo: "reserva-fin", titulo: "La hora de fin debe ser posterior a la de inicio" }];
    }
    const duracion = s.fin - s.inicio;
    const yaEmpezo = s.fecha === ahora.fecha && s.inicio <= ahora.minutos;
    reglas.push(yaEmpezo
      ? { estado: "falla", campo: "reserva-inicio", titulo: "Esa hora ya pasó",
          detalle: `Ahora son las ${util.aHora(ahora.minutos)}; elija una hora de inicio posterior.` }
      : { estado: "cumple", titulo: `Empieza ${s.fecha === ahora.fecha ? "hoy" : util.fechaLarga(s.fecha)} a las ${util.aHora(s.inicio)}` });

    reglas.push(duracion <= MAX_RESERVA
      ? { estado: "cumple", titulo: `Dura ${util.duracion(duracion)} (máximo 2 h)` }
      : { estado: "falla", campo: "reserva-fin", titulo: `Dura ${util.duracion(duracion)}: el máximo es 2 h`,
          detalle: `Termine a las ${util.aHora(s.inicio + MAX_RESERVA)} o antes.` });

    reglas.push(s.maquina.enServicio
      ? { estado: "cumple", titulo: `${s.maquina.id} está en servicio` }
      : { estado: "falla", campo: "reserva-maquina", titulo: `${s.maquina.id} está fuera de servicio`, detalle: "Elija otra máquina del plano." });

    reglas.push(abiertoDurante(s.fecha, s.inicio, s.fin)
      ? { estado: "cumple", titulo: "El laboratorio estará abierto todo ese tiempo" }
      : { estado: "falla", campo: "reserva-inicio", titulo: "El laboratorio estará cerrado en parte de ese horario",
          detalle: turnosDelDia(s.fecha).length
            ? "Elija un horario dentro de la franja ámbar, donde hay un asistente de turno."
            : "Ese día no hay asistentes de turno. Elija otro día." });

    reglas.push(estudiante.reservaVigente
      ? { estado: "falla", titulo: "Ya tiene una reserva activa",
          detalle: `Solo se permite una a la vez. Use o espere a que termine ${estudiante.reservaVigente.id}.` }
      : { estado: "cumple", titulo: "No tiene otra reserva activa" });

    const total = estudiante.minutosSemana + duracion;
    const restante = Math.max(MAX_SEMANA - estudiante.minutosSemana, 0);
    reglas.push(total <= MAX_SEMANA
      ? { estado: "cumple", titulo: `Esta semana sumaría ${util.duracion(total)} de 6 h` }
      : { estado: "falla", campo: "reserva-fin", titulo: `Esta semana sumaría ${util.duracion(total)}: el máximo es 6 h`,
          detalle: restante
            ? `Le quedan ${util.duracion(restante)} para reservar esta semana; acorte la reserva.`
            : "Ya usó sus 6 h de esta semana. Podrá reservar de nuevo desde el lunes." });

    const choques = reservasQueChocan(s.maquina.id, s.fecha, s.inicio, s.fin);
    reglas.push(choques.length
      ? { estado: "falla", campo: "reserva-maquina", titulo: `${s.maquina.id} ya está reservada en ese horario`,
          detalle: `Ocupada de ${choques[0].inicio} a ${choques[0].fin}. Elija una máquina con borde verde.` }
      : { estado: "cumple", titulo: `${s.maquina.id} está libre en ese horario` });
    return reglas;
  }

  function porcentaje(minutos) {
    return ((Math.min(Math.max(minutos, HORA_MIN), HORA_MAX) - HORA_MIN) / (HORA_MAX - HORA_MIN)) * 100;
  }

  function pintarApertura(s) {
    const turnos = turnosDelDia(s.fecha);
    const contenedor = $("linea-apertura");
    $("apertura-titulo").textContent = `Laboratorio 1 abierto ${s.fecha === ahora.fecha ? "hoy" : "el " + util.fechaLarga(s.fecha)}`;
    if (!turnos.length) {
      contenedor.replaceChildren(util.el("p", { class: "linea-vacia" },
        "Ese día no hay asistentes de turno: el laboratorio permanece cerrado y no se puede reservar."));
      return;
    }
    const valida = s.inicio !== null && s.fin !== null && s.fin > s.inicio;
    const dentro = valida && abiertoDurante(s.fecha, s.inicio, s.fin);
    const escala = [];
    for (let m = HORA_MIN; m <= HORA_MAX; m += 120) {
      escala.push(util.el("span", { style: `left:${porcentaje(m)}%` }, util.aHora(m)));
    }
    const resumen = turnos.map((t) => `${t.inicio} a ${t.fin}`).join(", ");
    contenedor.replaceChildren(
      util.el("div", { class: "linea-pista", role: "img", "aria-label": `Abierto de ${resumen}. Cerrado el resto del día.` },
        turnos.map((t) => util.el("div", { class: "linea-abierto", title: `${util.asistente(t.asistente).nombre}, ${t.inicio}–${t.fin}`,
          style: `left:${porcentaje(t.ini)}%;width:${porcentaje(t.f) - porcentaje(t.ini)}%` },
          `${t.inicio}–${t.fin}`)),
        valida ? util.el("div", { class: `linea-seleccion${dentro ? "" : " fuera"}`,
          style: `left:${porcentaje(s.inicio)}%;width:${porcentaje(s.fin) - porcentaje(s.inicio)}%` }) : null),
      util.el("div", { class: "linea-escala", "aria-hidden": "true" }, escala));
  }

  function pintarPlano(s) {
    const valida = s.inicio !== null && s.fin !== null && s.fin > s.inicio;
    $("plano").replaceChildren(...estado.maquinas.map((m) => {
      const choques = valida ? reservasQueChocan(m.id, s.fecha, s.inicio, s.fin) : [];
      const texto = !m.enServicio ? "Fuera de servicio"
        : choques.length ? `Reservada ${choques[0].inicio}–${choques[0].fin}` : "Libre";
      const clase = !m.enServicio ? "puesto puesto-fuera" : choques.length ? "puesto puesto-ocupado" : "puesto";
      return util.el("button", {
        type: "button", class: clase, disabled: !m.enServicio,
        "aria-pressed": String(m.id === s.maquina.id),
        "aria-label": `${m.id}, ${texto}`,
        onclick: () => { campos.maquina.value = m.id; actualizar(); }
      }, util.el("strong", {}, m.id), util.el("span", {}, texto));
    }));
  }

  function pintarEstudiante() {
    const usado = estudiante.minutosSemana;
    const panel = [
      util.el("h3", {}, `Su semana, ${estudiante.nombre}`),
      util.el("div", { class: "medidor" },
        util.el("span", {}, `${util.duracion(usado)} reservadas de 6 h`),
        util.el("div", { class: "medidor-barra", role: "img", "aria-label": `${util.duracion(usado)} de 6 h` },
          util.el("span", { class: "medidor-actual", style: `width:${(usado / MAX_SEMANA) * 100}%` })))
    ];
    const r = estudiante.reservaVigente;
    if (r) {
      panel.push(util.el("div", { class: "tarjeta-reserva" },
        util.el("strong", {}, `Reserva ${r.id}: ${r.maquina}, ${util.fechaLarga(r.fecha)}, ${r.inicio} a ${r.fin}`),
        util.el("span", { class: "limite" }, `Preséntese antes de las ${util.aHora(util.aMinutos(r.inicio) + TOLERANCIA)}.`),
        util.el("span", {}, "Si no llega en los primeros 15 minutos, la reserva se libera y la máquina queda para otra persona."),
        util.el("button", { type: "button", class: "boton boton-secundario", onclick: simularInasistencia },
          "Simular que pasan 15 minutos sin llegar")));
    } else {
      panel.push(util.el("p", { class: "ayuda" }, "No tiene reservas activas."));
    }
    $("panel-estudiante").replaceChildren(...panel);
  }

  function simularInasistencia() {
    const r = estudiante.reservaVigente;
    estado.reservas = estado.reservas.filter((x) => x.id !== r.id);
    estudiante.minutosSemana -= util.aMinutos(r.fin) - util.aMinutos(r.inicio);
    estudiante.reservaVigente = null;
    const mensaje = `La reserva ${r.id} venció porque nadie se presentó: ${r.maquina} vuelve a estar libre.`;
    util.avisar(mensaje);
    util.anunciar(mensaje);
    actualizar();
  }

  function actualizar() {
    const s = solicitud();
    const reglas = evaluar(s);
    util.pintarReglas($("reglas-reserva"), reglas);
    pintarApertura(s);
    pintarPlano(s);
    pintarEstudiante();
    $("boton-reservar").textContent = `Reservar ${s.maquina.id}`;
    return reglas;
  }

  Object.values(campos).forEach((campo) => {
    campo.addEventListener("input", actualizar);
    campo.addEventListener("change", () => { campo.removeAttribute("aria-invalid"); $("errores-reserva").hidden = true; });
  });

  $("form-reserva").addEventListener("submit", (evento) => {
    evento.preventDefault();
    const fallas = actualizar().filter((r) => r.estado === "falla");
    Object.values(campos).forEach((c) => c.removeAttribute("aria-invalid"));
    fallas.forEach((f) => f.campo && $(f.campo).setAttribute("aria-invalid", "true"));
    util.mostrarErrores($("errores-reserva"),
      fallas.map((f) => ({ campo: f.campo, mensaje: f.detalle ? `${f.titulo}. ${f.detalle}` : f.titulo })),
      "No se hizo la reserva");
    if (fallas.length) return;

    const s = solicitud();
    consecutivo += 1;
    const reserva = { id: `R-0${consecutivo}`, estudiante: estudiante.id, maquina: s.maquina.id,
      fecha: s.fecha, inicio: util.aHora(s.inicio), fin: util.aHora(s.fin) };
    estado.reservas.push(reserva);
    estudiante.reservaVigente = reserva;
    estudiante.minutosSemana += s.fin - s.inicio;
    const mensaje = `Reservó ${reserva.maquina} de ${reserva.inicio} a ${reserva.fin}. Preséntese antes de las ${util.aHora(s.inicio + TOLERANCIA)}.`;
    util.avisar(mensaje);
    util.anunciar(mensaje);
    actualizar();
  });

  actualizar();
})();
