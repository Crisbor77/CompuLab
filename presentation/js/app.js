"use strict";

// Punto de entrada de la interfaz: navegación por pestañas y utilidades compartidas.
// Las vistas trabajan sobre una copia de window.CompuLabMockData; no hay red ni BD.
(function () {
  const DIAS_LARGOS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"];
  const DIAS_CORTOS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"];
  const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
    "septiembre", "octubre", "noviembre", "diciembre"];

  const util = {
    estado: structuredClone(window.CompuLabMockData),

    aMinutos(hora) {
      if (!/^\d{2}:\d{2}$/.test(hora || "")) return null;
      const [h, m] = hora.split(":").map(Number);
      return h * 60 + m;
    },
    aHora(minutos) {
      const h = Math.floor(minutos / 60);
      const m = minutos % 60;
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}`;
    },
    duracion(minutos) {
      const h = Math.floor(minutos / 60);
      const m = minutos % 60;
      if (h && m) return `${h} h ${m} min`;
      return h ? `${h} h` : `${m} min`;
    },
    // Fechas ISO sin hora: se interpretan como días de calendario (sin zona).
    indiceDia(fechaIso) {
      const [a, m, d] = fechaIso.split("-").map(Number);
      return (new Date(Date.UTC(a, m - 1, d)).getUTCDay() + 6) % 7; // 0 = lunes.
    },
    fechaLarga(fechaIso) {
      const [, m, d] = fechaIso.split("-").map(Number);
      return `${DIAS_LARGOS[util.indiceDia(fechaIso)]} ${d} de ${MESES[m - 1]}`;
    },
    fechaCorta(fechaIso) {
      const d = Number(fechaIso.split("-")[2]);
      return { dia: DIAS_CORTOS[util.indiceDia(fechaIso)], numero: d };
    },
    nombreMes(periodo) {
      const [a, m] = periodo.split("-").map(Number);
      return `${MESES[m - 1]} de ${a}`;
    },
    moneda(valor) {
      return new Intl.NumberFormat("es-CR", { style: "currency", currency: "CRC", minimumFractionDigits: 2 }).format(valor);
    },
    traslapan(a1, a2, b1, b2) {
      return a1 < b2 && a2 > b1; // Intervalos [inicio, fin): tocarse no es traslape.
    },
    asistente(id) {
      return util.estado.asistentes.find((a) => a.id === id);
    },
    laboratorio(id) {
      return util.estado.laboratorios.find((l) => l.id === id);
    },
    el(etiqueta, atributos = {}, ...hijos) {
      const nodo = document.createElement(etiqueta);
      for (const [clave, valor] of Object.entries(atributos)) {
        if (valor === false || valor === null || valor === undefined) continue;
        if (clave === "class") nodo.className = valor;
        else if (clave === "style") nodo.setAttribute("style", valor);
        else if (clave.startsWith("on")) nodo.addEventListener(clave.slice(2), valor);
        else nodo.setAttribute(clave, valor === true ? "" : valor);
      }
      for (const hijo of hijos.flat()) {
        if (hijo === null || hijo === undefined || hijo === false) continue;
        nodo.append(hijo instanceof Node ? hijo : document.createTextNode(String(hijo)));
      }
      return nodo;
    },

    // Lista de reglas: cada regla es { estado: "cumple" | "falla" | "aviso", titulo, detalle, campo }.
    pintarReglas(lista, reglas) {
      const iconos = { cumple: "✓", falla: "✕", aviso: "!" };
      const textos = { cumple: "Se cumple", falla: "No se cumple", aviso: "Requiere atención" };
      lista.replaceChildren(...reglas.map((r) =>
        util.el("li", { class: `regla regla-${r.estado}` },
          util.el("span", { class: "regla-icono", "aria-hidden": "true" }, iconos[r.estado]),
          util.el("span", { class: "regla-texto" },
            util.el("span", { class: "solo-lectores" }, `${textos[r.estado]}: `),
            util.el("strong", {}, r.titulo),
            r.detalle ? util.el("span", { class: "regla-detalle" }, r.detalle) : null,
            r.accion || null))));
    },

    // Resumen de errores al enviar: enlaza cada problema con su campo.
    mostrarErrores(contenedor, problemas, titulo) {
      if (!problemas.length) {
        contenedor.hidden = true;
        contenedor.replaceChildren();
        return;
      }
      contenedor.replaceChildren(
        util.el("h2", {}, titulo),
        util.el("ul", {}, problemas.map((p) => util.el("li", {},
          p.campo
            ? util.el("a", { href: `#${p.campo}`, onclick: (e) => { e.preventDefault(); document.getElementById(p.campo).focus(); } }, p.mensaje)
            : p.mensaje))));
      contenedor.hidden = false;
      contenedor.focus();
    },

    anunciar(texto) {
      const zona = document.getElementById("anuncio");
      zona.textContent = "";
      window.setTimeout(() => { zona.textContent = texto; }, 50);
    },

    avisar(texto) {
      const aviso = document.getElementById("aviso-flotante");
      aviso.textContent = texto;
      aviso.hidden = false;
      window.clearTimeout(util._temporizador);
      util._temporizador = window.setTimeout(() => { aviso.hidden = true; }, 5000);
    },

    confirmar({ titulo, texto, accion, peligro = false }) {
      const dialogo = document.getElementById("dialogo");
      document.getElementById("dialogo-titulo").textContent = titulo;
      document.getElementById("dialogo-texto").textContent = texto;
      const boton = document.getElementById("dialogo-confirmar");
      boton.textContent = accion;
      boton.className = `boton ${peligro ? "boton-peligro" : "boton-primario"}`;
      return new Promise((resolver) => {
        dialogo.addEventListener("close", () => resolver(dialogo.returnValue === "confirmar"), { once: true });
        dialogo.returnValue = "cancelar";
        dialogo.showModal();
      });
    }
  };

  window.CompuLab = { util };

  // ---------- Pestañas accesibles (patrón WAI-ARIA con flechas) ----------
  const pestanas = Array.from(document.querySelectorAll('[role="tab"]'));

  function activar(pestana, enfocar) {
    for (const otra of pestanas) {
      const activa = otra === pestana;
      otra.setAttribute("aria-selected", String(activa));
      otra.tabIndex = activa ? 0 : -1;
      document.getElementById(otra.getAttribute("aria-controls")).hidden = !activa;
    }
    if (enfocar) pestana.focus();
    pestana.scrollIntoView({ block: "nearest", inline: "nearest" });
    try { window.localStorage.setItem("compulab-pestana", pestana.id); } catch (_) { /* Sin almacenamiento. */ }
  }

  pestanas.forEach((pestana, indice) => {
    pestana.addEventListener("click", () => activar(pestana, false));
    pestana.addEventListener("keydown", (evento) => {
      const mover = { ArrowRight: 1, ArrowLeft: -1 }[evento.key];
      if (mover) {
        evento.preventDefault();
        activar(pestanas[(indice + mover + pestanas.length) % pestanas.length], true);
      } else if (evento.key === "Home" || evento.key === "End") {
        evento.preventDefault();
        activar(pestanas[evento.key === "Home" ? 0 : pestanas.length - 1], true);
      }
    });
  });

  let guardada = null;
  try { guardada = window.localStorage.getItem("compulab-pestana"); } catch (_) { /* Sin almacenamiento. */ }
  const inicial = pestanas.find((p) => p.id === guardada);
  if (inicial) activar(inicial, false);
})();
