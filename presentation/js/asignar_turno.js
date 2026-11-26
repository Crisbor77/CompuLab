"use strict";

// Vista «Asignar turno» (contrato 1). Simula en el navegador las reglas que el
// núcleo valida en AsignarTurno: activo, disponibilidad declarada o aceptación,
// sin traslapes en ningún laboratorio y sin superar el tope semanal.
(function () {
  const { util } = window.CompuLab;
  const estado = util.estado;
  const HORA_MIN = 7 * 60;
  const HORA_MAX = 23 * 60;
  const PASO = 15;

  const $ = (id) => document.getElementById(id);
  const campos = {
    laboratorio: $("turno-laboratorio"),
    asistente: $("turno-asistente"),
    dia: $("turno-dia"),
    inicio: $("turno-inicio"),
    fin: $("turno-fin"),
    acepta: $("turno-acepta")
  };
  let consecutivo = 200;

  // ---------- Opciones de los campos ----------
  campos.laboratorio.replaceChildren(...estado.laboratorios.map((l) =>
    util.el("option", { value: l.id }, `${l.nombre} (${l.campus})`)));
  campos.asistente.replaceChildren(...estado.asistentes.map((a) =>
    util.el("option", { value: a.id }, a.estado === "activo" ? a.nombre : `${a.nombre} (${a.estado})`)));
  campos.dia.replaceChildren(...estado.semanaHorario.dias.map((d) =>
    util.el("option", { value: d }, util.fechaLarga(d))));
  campos.asistente.value = "A-2";
  campos.dia.value = "2026-11-16";
  campos.inicio.value = "16:00";
  campos.fin.value = "17:00";

  function solicitud() {
    return {
      laboratorio: campos.laboratorio.value,
      asistente: util.asistente(campos.asistente.value),
      fecha: campos.dia.value,
      inicio: util.aMinutos(campos.inicio.value),
      fin: util.aMinutos(campos.fin.value),
      acepta: campos.acepta.checked
    };
  }

  function minutosSemana(asistenteId) {
    return estado.turnos
      .filter((t) => t.asistente === asistenteId && estado.semanaHorario.dias.includes(t.fecha))
      .reduce((total, t) => total + util.aMinutos(t.fin) - util.aMinutos(t.inicio), 0);
  }

  function dentroDeDisponibilidad(asistente, fecha, inicio, fin) {
    const dia = util.indiceDia(fecha);
    return asistente.disponibilidad.some((b) =>
      b.dia === dia && util.aMinutos(b.inicio) <= inicio && util.aMinutos(b.fin) >= fin);
  }

  // ---------- Reglas del contrato, en su orden ----------
  function evaluar(s) {
    const reglas = [];
    const nombre = s.asistente.nombre.split(" ")[0];
    const franjaValida = s.inicio !== null && s.fin !== null && s.fin > s.inicio;

    reglas.push(franjaValida
      ? { estado: "cumple", titulo: `Horario válido: ${util.aHora(s.inicio)} a ${util.aHora(s.fin)}`, detalle: util.duracion(s.fin - s.inicio) }
      : { estado: "falla", campo: "turno-fin", titulo: "La hora de fin debe ser posterior a la de inicio",
          detalle: "Este prototipo asigna turnos dentro de un mismo día; los que cruzan la medianoche los valida el núcleo." });

    reglas.push(s.asistente.estado === "activo"
      ? { estado: "cumple", titulo: `${nombre} está activo este semestre` }
      : { estado: "falla", campo: "turno-asistente", titulo: `${s.asistente.nombre} está ${s.asistente.estado}`,
          detalle: "A un asistente que ya no está activo no se le asignan turnos nuevos. Elija otro asistente." });

    if (!franjaValida) return reglas;

    const declarado = dentroDeDisponibilidad(s.asistente, s.fecha, s.inicio, s.fin);
    if (declarado) {
      reglas.push({ estado: "cumple", titulo: `${nombre} declaró este bloque como disponible` });
    } else if (s.acepta) {
      reglas.push({ estado: "aviso", titulo: "Fuera de lo declarado, con aceptación de " + nombre,
        detalle: "El turno quedará registrado como aceptado fuera de su disponibilidad." });
    } else {
      reglas.push({ estado: "falla", campo: "turno-acepta", titulo: `${nombre} no declaró este bloque`,
        detalle: `Elija un horario dentro de su disponibilidad o marque que ${nombre} lo aceptó.` });
    }

    const choques = estado.turnos.filter((t) => t.asistente === s.asistente.id && t.fecha === s.fecha &&
      util.traslapan(s.inicio, s.fin, util.aMinutos(t.inicio), util.aMinutos(t.fin)));
    reglas.push(choques.length
      ? { estado: "falla", campo: "turno-inicio", titulo: `Choca con otro turno de ${nombre}`,
          detalle: choques.map((t) => `${t.id} en ${util.laboratorio(t.laboratorio).nombre}, ${t.inicio} a ${t.fin}`).join("; ") +
            ". Los choques se revisan en todos los laboratorios y campus." }
      : { estado: "cumple", titulo: `Sin choques con otros turnos de ${nombre}`, detalle: "Revisado en los cuatro laboratorios." });

    const previos = minutosSemana(s.asistente.id);
    const total = previos + (s.fin - s.inicio);
    const disponible = Math.max(s.asistente.topeMin - previos, 0);
    reglas.push(total <= s.asistente.topeMin
      ? { estado: "cumple", titulo: `Dentro del tope semanal: ${util.duracion(total)} de ${util.duracion(s.asistente.topeMin)}` }
      : { estado: "falla", campo: "turno-fin", titulo: `Superaría su tope semanal: ${util.duracion(total)} de ${util.duracion(s.asistente.topeMin)}`,
          detalle: disponible ? `Le quedan ${util.duracion(disponible)} esta semana; acorte el turno.` : `${nombre} ya llegó a su tope esta semana.` });
    return reglas;
  }

  // ---------- Grilla semanal ----------
  function fila(minutos) {
    return 5 + Math.round((Math.min(Math.max(minutos, HORA_MIN), HORA_MAX) - HORA_MIN) / PASO);
  }

  function pintarGrilla(s, reglas) {
    const grilla = $("grilla-horario");
    const nodos = [util.el("div", { style: "grid-column:1;grid-row:1 / span 4" })];
    estado.semanaHorario.dias.forEach((fecha, i) => {
      const { dia, numero } = util.fechaCorta(fecha);
      nodos.push(util.el("div", { class: "grilla-dia", style: `grid-column:${i + 2}` }, dia, util.el("span", {}, numero)));
    });
    for (let m = HORA_MIN; m < HORA_MAX; m += 60) {
      nodos.push(util.el("div", { class: "grilla-hora", style: `grid-row:${fila(m)}` }, util.aHora(m)));
      for (let d = 0; d < 7; d += 1) {
        nodos.push(util.el("div", { class: "grilla-celda", style: `grid-column:${d + 2};grid-row:${fila(m)} / ${fila(m + 60)}` }));
      }
    }
    // Disponibilidad declarada del asistente elegido.
    s.asistente.disponibilidad.forEach((b) => {
      nodos.push(util.el("div", { class: "grilla-disponible", "aria-hidden": "true",
        style: `grid-column:${b.dia + 2};grid-row:${fila(util.aMinutos(b.inicio))} / ${fila(util.aMinutos(b.fin))}` }));
    });
    // Turnos del laboratorio y, en tono claro, los del asistente en otros laboratorios.
    estado.turnos
      .filter((t) => estado.semanaHorario.dias.includes(t.fecha))
      .filter((t) => t.laboratorio === s.laboratorio || t.asistente === s.asistente.id)
      .forEach((t) => {
        const propio = t.laboratorio === s.laboratorio;
        const asistente = util.asistente(t.asistente);
        nodos.push(util.el("div", {
          class: propio ? "bloque" : "bloque bloque-otro",
          style: `grid-column:${util.indiceDia(t.fecha) + 2};grid-row:${fila(util.aMinutos(t.inicio))} / ${fila(util.aMinutos(t.fin))}`
        }, util.el("strong", {}, asistente.nombre.split(" ")[0]),
          `${t.inicio}–${t.fin}`, propio ? "" : ` (${util.laboratorio(t.laboratorio).nombre})`));
      });
    // Turno que se va a asignar.
    if (s.inicio !== null && s.fin !== null && s.fin > s.inicio) {
      const falla = reglas.some((r) => r.estado === "falla");
      nodos.push(util.el("div", {
        class: `bloque bloque-nuevo${falla ? " choque" : ""}`,
        style: `grid-column:${util.indiceDia(s.fecha) + 2};grid-row:${fila(s.inicio)} / ${fila(s.fin)}`
      }, util.el("strong", {}, falla ? "No se puede asignar" : "Nuevo"), `${util.aHora(s.inicio)}–${util.aHora(s.fin)}`));
    }
    grilla.replaceChildren(...nodos);
    $("horario-titulo").textContent = `Horario de ${util.laboratorio(s.laboratorio).nombre}`;
  }

  function pintarPanel(s) {
    const previos = minutosSemana(s.asistente.id);
    const nuevo = s.inicio !== null && s.fin !== null && s.fin > s.inicio ? s.fin - s.inicio : 0;
    const tope = s.asistente.topeMin;
    const escala = Math.max(tope, previos + nuevo);
    const excede = previos + nuevo > tope;
    const dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"];
    $("panel-asistente").replaceChildren(
      util.el("h3", {}, `${s.asistente.nombre}, categoría ${s.asistente.categoria}`),
      util.el("div", { class: "medidor" },
        util.el("span", {}, `Horas de la semana: ${util.duracion(previos)} asignadas` +
          (nuevo ? ` + ${util.duracion(nuevo)} nuevas` : "") + ` de un tope de ${util.duracion(tope)}`),
        util.el("div", { class: "medidor-barra", role: "img",
          "aria-label": `${util.duracion(previos + nuevo)} de ${util.duracion(tope)}` },
          util.el("span", { class: "medidor-actual", style: `width:${(previos / escala) * 100}%` }),
          util.el("span", { class: `medidor-nuevo${excede ? " excede" : ""}`,
            style: `left:${(previos / escala) * 100}%;width:${(nuevo / escala) * 100}%` }))),
      util.el("p", { class: "ayuda" }, "Disponibilidad declarada en su postulación:"),
      util.el("ul", { class: "etiquetas-disponibilidad" }, s.asistente.disponibilidad.map((b) =>
        util.el("li", {}, `${dias[b.dia]} ${b.inicio}–${b.fin}`))));
  }

  function actualizar() {
    const s = solicitud();
    const nombre = s.asistente.nombre.split(" ")[0];
    $("turno-asistente-ayuda").textContent =
      `Categoría ${s.asistente.categoria}. Tope semanal fijado por Becas: ${util.duracion(s.asistente.topeMin)}.`;
    const fueraDeLoDeclarado = s.inicio !== null && s.fin !== null && s.fin > s.inicio &&
      !dentroDeDisponibilidad(s.asistente, s.fecha, s.inicio, s.fin);
    $("turno-aceptacion").hidden = !fueraDeLoDeclarado;
    if (!fueraDeLoDeclarado) campos.acepta.checked = false;
    $("turno-acepta-texto").textContent = `${nombre} aceptó trabajar este bloque aunque no lo declaró en su postulación.`;

    const reglas = evaluar(solicitud());
    util.pintarReglas($("reglas-turno"), reglas);
    pintarGrilla(s, reglas);
    pintarPanel(s);
    return reglas;
  }

  Object.values(campos).forEach((campo) => campo.addEventListener("input", actualizar));
  Object.values(campos).forEach((campo) => campo.addEventListener("change", () => {
    campo.removeAttribute("aria-invalid");
    $("errores-turno").hidden = true;
  }));

  $("form-turno").addEventListener("submit", (evento) => {
    evento.preventDefault();
    const reglas = actualizar();
    const fallas = reglas.filter((r) => r.estado === "falla");
    Object.values(campos).forEach((c) => c.removeAttribute("aria-invalid"));
    fallas.forEach((f) => f.campo && $(f.campo).setAttribute("aria-invalid", "true"));
    util.mostrarErrores($("errores-turno"),
      fallas.map((f) => ({ campo: f.campo, mensaje: f.detalle ? `${f.titulo}. ${f.detalle}` : f.titulo })),
      "No se asignó el turno");
    if (fallas.length) return;

    const s = solicitud();
    consecutivo += 1;
    const turno = { id: `T-0${consecutivo}`, laboratorio: s.laboratorio, asistente: s.asistente.id,
      fecha: s.fecha, inicio: util.aHora(s.inicio), fin: util.aHora(s.fin), aceptado: !!s.acepta };
    estado.turnos.push(turno);
    const mensaje = `Turno ${turno.id} asignado a ${s.asistente.nombre}: ${util.fechaLarga(s.fecha)}, ${turno.inicio} a ${turno.fin}.`;
    util.avisar(mensaje);
    util.anunciar(mensaje);
    actualizar();
  });

  actualizar();
})();
