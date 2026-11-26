"use strict";

// Vista «Cerrar mes» (contrato 3). Muestra las condiciones previas (mes terminado,
// sin entradas sin salida, tarifas vigentes), pide confirmación porque el cierre es
// irreversible y presenta el resultado guardado. Un mes ya cerrado no se recalcula.
(function () {
  const { util } = window.CompuLab;
  const estado = util.estado;
  const $ = (id) => document.getElementById(id);
  const selector = $("cierre-periodo");

  function nombreCompleto(id) {
    return util.asistente(id).nombre;
  }

  function capitalizar(texto) {
    return texto.charAt(0).toUpperCase() + texto.slice(1);
  }

  function condiciones(periodo, cierre) {
    const t = estado.tarifas;
    const reglas = [{ estado: "cumple", titulo: `${capitalizar(util.nombreMes(periodo))} ya terminó`,
      detalle: "Se puede cerrar desde el primer día del mes siguiente." }];

    if (cierre.marcajesIncompletos.length) {
      cierre.marcajesIncompletos.forEach((m) => {
        const [fecha, hora] = m.entrada.split(" ");
        reglas.push({
          estado: "falla",
          titulo: `${nombreCompleto(m.asistente)} tiene una entrada sin salida`,
          detalle: `Marcó entrada el ${util.fechaLarga(fecha)} a las ${hora} (turno ${m.turno}) y no marcó salida. Corrija el marcaje antes de cerrar.`,
          accion: util.el("div", { class: "regla-accion" },
            util.el("button", { type: "button", class: "boton boton-secundario",
              onclick: () => corregirMarcaje(periodo, m) }, `Registrar salida a las ${m.salidaSugerida}`))
        });
      });
    } else {
      reglas.push({ estado: "cumple", titulo: "Todas las entradas tienen su salida" });
    }

    reglas.push({ estado: "cumple", titulo: "Hay tarifas vigentes",
      detalle: `Categoría A: ${util.moneda(t.A)} por hora; categoría B: ${util.moneda(t.B)}. ` +
        `Recargo del ${t.recargo * 100} % para turnos desde las 18:00 y fines de semana.` });
    return reglas;
  }

  function corregirMarcaje(periodo, marcaje) {
    const cierre = estado.cierres[periodo];
    cierre.marcajesIncompletos = cierre.marcajesIncompletos.filter((m) => m.id !== marcaje.id);
    const mensaje = `Salida registrada para ${nombreCompleto(marcaje.asistente)}. Ya puede cerrar el mes.`;
    util.avisar(mensaje);
    util.anunciar(mensaje);
    pintar();
  }

  async function cerrar(periodo) {
    const cierre = estado.cierres[periodo];
    const errores = $("errores-cierre");
    if (cierre.marcajesIncompletos.length) {
      util.mostrarErrores(errores, [{ mensaje:
        "Hay marcajes con entrada sin salida. Corríjalos con el botón de cada uno y vuelva a intentarlo." }],
        "No se cerró el mes");
      return;
    }
    const confirmado = await util.confirmar({
      titulo: `¿Cerrar ${util.nombreMes(periodo)}?`,
      texto: `Se calculará el pago de ${cierre.lineas.length} asistentes con sus marcas reales de entrada y salida, ` +
        "y se generará el archivo para Becas. Un mes cerrado no se vuelve a calcular ni se corrige.",
      accion: "Cerrar el mes"
    });
    if (!confirmado) return;
    cierre.estado = "cerrado";
    cierre.cerradoEn = `${estado.ahoraCierre.fecha} ${estado.ahoraCierre.hora}`;
    const mensaje = `${capitalizar(util.nombreMes(periodo))} quedó cerrado. El archivo para Becas está listo.`;
    util.avisar(mensaje);
    util.anunciar(mensaje);
    pintar();
    $("resultado-titulo").focus();
  }

  function descargar(periodo, cierre) {
    const filas = ["asistente_id,categoria,minutos_trabajados,minutos_pagables,minutos_no_pagables,minutos_con_recargo,monto"]
      .concat(cierre.lineas.map((l) =>
        [l.asistente, l.categoria, l.trabajados, l.pagables, l.noPagables, l.recargo, l.monto.toFixed(2)].join(",")));
    const enlace = util.el("a", {
      href: URL.createObjectURL(new Blob([filas.join("\n") + "\n"], { type: "text/csv" })),
      download: `becas_${periodo}_PROVISIONAL.csv`
    });
    document.body.append(enlace);
    enlace.click();
    enlace.remove();
  }

  function pintarAcciones(periodo, cierre) {
    const acciones = $("acciones-cierre");
    if (cierre.estado === "cerrado") {
      const [fecha, hora] = cierre.cerradoEn.split(" ");
      acciones.replaceChildren(
        util.el("p", { class: "nota nota-info" },
          `Cerrado el ${util.fechaLarga(fecha)} a las ${hora}. Se muestra el resultado guardado: un mes cerrado no se recalcula.`),
        util.el("button", { type: "button", class: "boton boton-primario", onclick: () => descargar(periodo, cierre) },
          "Descargar archivo para Becas"),
        util.el("p", { class: "ayuda" }, "Formato provisional (CSV). El formato oficial de Becas está pendiente de confirmar."));
      return;
    }
    acciones.replaceChildren(
      util.el("div", { id: "errores-cierre", class: "resumen-errores", tabindex: "-1", hidden: true }),
      util.el("button", { type: "button", class: "boton boton-primario", onclick: () => cerrar(periodo) },
        `Cerrar ${util.nombreMes(periodo)}`));
  }

  function pintarResultado(periodo, cierre) {
    const destino = $("resultado-cierre");
    if (cierre.estado !== "cerrado") {
      destino.replaceChildren(util.el("div", { class: "estado-vacio" },
        util.el("strong", {}, `${capitalizar(util.nombreMes(periodo))} todavía no está cerrado`),
        util.el("span", {}, "Cuando se cumplan las condiciones, cierre el mes para calcular el pago de cada asistente.")));
      return;
    }
    const total = cierre.lineas.reduce((suma, l) => suma + l.monto, 0);
    const conExceso = cierre.lineas.filter((l) => l.noPagables > 0);
    destino.replaceChildren(
      util.el("div", { class: "tabla-desplazable", tabindex: "0", role: "region", "aria-labelledby": "resultado-titulo" },
        util.el("table", { class: "tabla-pago" },
          util.el("caption", {}, `Horas según las marcas reales de ${util.nombreMes(periodo)}.`),
          util.el("thead", {}, util.el("tr", {},
            util.el("th", { scope: "col" }, "Asistente"),
            util.el("th", { scope: "col" }, "Categoría"),
            util.el("th", { scope: "col", class: "num" }, "Trabajadas"),
            util.el("th", { scope: "col", class: "num" }, "Pagables"),
            util.el("th", { scope: "col", class: "num" }, "Sin pagar"),
            util.el("th", { scope: "col", class: "num" }, "Con recargo"),
            util.el("th", { scope: "col", class: "num" }, "Monto"))),
          util.el("tbody", {}, cierre.lineas.map((l) => util.el("tr", {},
            util.el("th", { scope: "row" }, nombreCompleto(l.asistente)),
            util.el("td", {}, l.categoria),
            util.el("td", { class: "num" }, util.duracion(l.trabajados)),
            util.el("td", { class: "num" }, util.duracion(l.pagables)),
            util.el("td", { class: `num${l.noPagables ? " no-pagable" : ""}` }, l.noPagables ? util.duracion(l.noPagables) : "0"),
            util.el("td", { class: "num" }, util.duracion(l.recargo)),
            util.el("td", { class: "num" }, util.moneda(l.monto))))),
          util.el("tfoot", {}, util.el("tr", {},
            util.el("td", { colspan: "6" }, "Total a pagar"),
            util.el("td", { class: "num" }, util.moneda(total)))))),
      conExceso.length
        ? util.el("p", { class: "nota nota-aviso" },
          "Se avisó a la Coordinación de soporte: " + conExceso.map((l) =>
            `${nombreCompleto(l.asistente)} trabajó ${util.duracion(l.noPagables)} por encima de su tope semanal`).join("; ") +
          ". Esas horas quedan registradas y no se pagan.")
        : null);
  }

  function pintar() {
    const periodo = selector.value;
    const cierre = estado.cierres[periodo];
    if (cierre.estado === "cerrado") {
      util.pintarReglas($("condiciones-cierre"), [{ estado: "cumple", titulo: "Mes cerrado",
        detalle: "El resultado ya está guardado y se entregó a Becas." }]);
    } else {
      util.pintarReglas($("condiciones-cierre"), condiciones(periodo, cierre));
    }
    pintarAcciones(periodo, cierre);
    pintarResultado(periodo, cierre);
  }

  $("resultado-titulo").tabIndex = -1;
  selector.addEventListener("change", pintar);
  pintar();
})();
