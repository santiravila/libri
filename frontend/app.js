const GENEROS = ["romance", "ficcion", "ciencia_ficcion", "misterio",
                 "clasico", "contemporaneo", "juvenil", "no_ficcion"];
const ESTADOS = ["quiero_leer", "leyendo", "terminado"];

const TOKEN_KEY = "legre_token";
const UID_KEY = "legre_uid";

const estado = {
  token: localStorage.getItem(TOKEN_KEY) || null,
  usuarioId: Number(localStorage.getItem(UID_KEY)) || null,
  usuario: null,
  entradaActual: null,
  libroCache: {},
};

const $ = (sel) => document.querySelector(sel);

function bonito(s) {
  if (!s) return "";
  const limpio = s.replace(/_/g, " ");
  return limpio.charAt(0).toUpperCase() + limpio.slice(1);
}

function esc(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;").replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function fecha(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("es");
}

function estrellas(n) {
  if (!n) return "sin calificar";
  return "★".repeat(n) + "☆".repeat(5 - n);
}

let toastTimer = null;
function toast(mensaje, tipo = "error") {
  const el = $("#toast");
  el.textContent = mensaje;
  el.className = `toast ${tipo}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3500);
}

let modalResolver = null;
let modalEsTexto = false;

function abrirModal({ mensaje, texto = false, valor = "" }) {
  return new Promise((resolve) => {
    modalResolver = resolve;
    modalEsTexto = texto;
    $("#modal-mensaje").textContent = mensaje;
    const input = $("#modal-input");
    input.classList.toggle("hidden", !texto);
    if (texto) input.value = valor;
    $("#modal-overlay").classList.remove("hidden");
    if (texto) setTimeout(() => input.focus(), 30);
  });
}

function resolverModal(aceptado) {
  if (!modalResolver) return;
  const resolve = modalResolver;
  modalResolver = null;
  $("#modal-overlay").classList.add("hidden");
  if (modalEsTexto) resolve(aceptado ? $("#modal-input").value.trim() : null);
  else resolve(aceptado);
}

const confirmar = (mensaje) => abrirModal({ mensaje });
const pedirTexto = (mensaje, valor = "") => abrirModal({ mensaje, texto: true, valor });

async function api(method, path, body) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (estado.token) headers["Authorization"] = `Bearer ${estado.token}`;

  const res = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  let data = null;
  try { data = await res.json(); } catch {}

  if (!res.ok) {
    const err = new Error((data && data.detail) || `Error ${res.status}`);
    err.status = res.status;
    throw err;
  }
  return data;
}

async function getLibro(id) {
  if (!estado.libroCache[id]) {
    estado.libroCache[id] = await api("GET", `/libros/${id}`);
  }
  return estado.libroCache[id];
}

async function hacerLogin(email, password) {
  const r = await api("POST", "/sesiones/login", { email, password });
  estado.token = r.token;
  estado.usuarioId = r.usuario_id;
  localStorage.setItem(TOKEN_KEY, r.token);
  localStorage.setItem(UID_KEY, String(r.usuario_id));
  await entrarApp();
}

async function entrarApp() {
  estado.usuario = await api("GET", `/usuarios/${estado.usuarioId}`);
  $("#view-auth").classList.add("hidden");
  $("#app-shell").classList.remove("hidden");
  $("#whoami").textContent = `${estado.usuario.nombre} · ${bonito(estado.usuario.rol)}`;
  $("#nav-admin").classList.toggle("hidden", estado.usuario.rol !== "admin");
  mostrarVista("bitacora");
}

function salir() {
  api("POST", "/sesiones/logout").catch(() => {});
  estado.token = null;
  estado.usuarioId = null;
  estado.usuario = null;
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(UID_KEY);
  $("#app-shell").classList.add("hidden");
  $("#view-auth").classList.remove("hidden");
}

function mostrarVista(nombre) {
  for (const v of document.querySelectorAll(".view")) v.classList.add("hidden");
  $(`#view-${nombre}`).classList.remove("hidden");
  for (const link of document.querySelectorAll(".nav-link")) {
    link.classList.toggle("active", link.dataset.view === nombre);
  }
  if (nombre === "bitacora") cargarBitacora();
  if (nombre === "libros") cargarLibros();
  if (nombre === "perfil") cargarPerfil();
}

async function cargarBitacora() {
  estado.libroCache = {};
  const entradas = await api("GET", "/bitacoras");
  const ul = $("#lista-bitacora");

  if (!entradas.length) {
    ul.innerHTML = `<li class="empty">Tu bitacora esta vacia. Agrega libros desde "Mis libros".</li>`;
    return;
  }

  const filas = await Promise.all(entradas.map(async (e) => {
    let libro = null;
    try { libro = await getLibro(e.id_libro); } catch {}
    return { e, libro };
  }));

  ul.innerHTML = filas.map(({ e, libro }) => {
    const titulo = libro ? esc(libro.titulo) : `Libro #${e.id_libro}`;
    const badge = libro ? `<span class="badge ${libro.tipo}">${libro.tipo}</span>` : "";
    return `
    <li class="card card-click" data-id="${e.id}">
      <div class="card-head">
        <span class="card-title">${titulo} ${badge}</span>
        <button class="btn btn-small btn-danger" data-action="quitar">Quitar</button>
      </div>
      <div class="card-meta">
        Estado: ${e.estado ? bonito(e.estado) : "—"} · <span class="stars">${estrellas(e.calificacion)}</span>
      </div>
      <div class="card-meta open-hint">Ver apuntes →</div>
    </li>`;
  }).join("");
}

async function abrirDetalle(idEntrada) {
  estado.entradaActual = Number(idEntrada);
  const entrada = await api("GET", `/bitacoras/${idEntrada}`);

  let libro = null;
  try { libro = await getLibro(entrada.id_libro); } catch {}

  $("#detalle-titulo").textContent = libro ? libro.titulo : `Libro #${entrada.id_libro}`;
  $("#detalle-meta").innerHTML = libro
    ? `${libro.genero ? bonito(libro.genero) + " · " : ""}` +
      `${libro.isbn ? "ISBN " + esc(libro.isbn) + " · " : ""}` +
      `${libro.num_paginas ? libro.num_paginas + " pags · " : ""}` +
      `<span class="badge ${libro.tipo}">${libro.tipo}</span>`
    : "";
  $("#detalle-estado").value = entrada.estado || "";
  $("#detalle-calif").value = entrada.calificacion || "";

  for (const v of document.querySelectorAll(".view")) v.classList.add("hidden");
  $("#view-detalle").classList.remove("hidden");

  await renderApuntesDetalle(idEntrada);
}

async function renderApuntesDetalle(idBitacora) {
  const cont = $("#detalle-apuntes");
  const apuntes = await api("GET", `/apuntes?id_bitacora=${idBitacora}`);
  if (!apuntes.length) {
    cont.innerHTML = `<span class="empty">Sin apuntes todavia.</span>`;
    return;
  }
  cont.innerHTML = apuntes.map((a) => `
    <div class="apunte-item" data-apunte="${a.id}">
      <span class="apunte-texto">${esc(a.contenido)}</span>
      <span class="apunte-botones">
        <button class="btn btn-small btn-ghost" data-action="editar-apunte">Editar</button>
        <button class="btn btn-small btn-danger" data-action="eliminar-apunte">Eliminar</button>
      </span>
    </div>`).join("");
}

async function cargarLibros() {
  estado.libroCache = {};
  await renderMisLibros();
  $("#buscar-input").value = "";
  $("#resultados-busqueda").innerHTML = "";
}

async function renderMisLibros() {
  const libros = await api("GET", "/libros");
  const ul = $("#lista-libros");
  if (!libros.length) {
    ul.innerHTML = `<li class="empty">Aun no has creado libros.</li>`;
    return;
  }
  ul.innerHTML = libros.map((l) => `
    <li class="card" data-id="${l.id}">
      <div class="card-head">
        <span class="card-title">${esc(l.titulo)} <span class="badge ${l.tipo}">${l.tipo}</span></span>
      </div>
      <div class="card-meta">
        ${l.genero ? bonito(l.genero) + " · " : ""}
        ${l.isbn ? "ISBN " + esc(l.isbn) + " · " : ""}
        ${l.num_paginas ? l.num_paginas + " pags · " : ""} id ${l.id}
      </div>
      <div class="card-actions">
        <button class="btn btn-small btn-ghost" data-action="editar">Editar</button>
        <button class="btn btn-small btn-ghost" data-action="agregar">+ A mi bitacora</button>
        <button class="btn btn-small btn-danger" data-action="eliminar">Eliminar</button>
      </div>
    </li>`).join("");
}

async function ejecutarBusqueda(q) {
  const ul = $("#resultados-busqueda");
  try {
    const libros = await api("GET", `/libros/buscar?q=${encodeURIComponent(q)}`);
    if (!libros.length) {
      ul.innerHTML = `<li class="empty">Sin resultados para "${esc(q)}".</li>`;
      return;
    }
    ul.innerHTML = libros.map((l) => `
      <li class="card" data-id="${l.id}">
        <div class="card-head">
          <span class="card-title">${esc(l.titulo)} <span class="badge ${l.tipo}">${l.tipo}</span></span>
          <button class="btn btn-small btn-primary" data-action="agregar-busqueda">+ A mi bitacora</button>
        </div>
        <div class="card-meta">
          ${l.genero ? bonito(l.genero) + " · " : ""}
          ${l.isbn ? "ISBN " + esc(l.isbn) + " · " : ""} id ${l.id}
        </div>
      </li>`).join("");
  } catch (e) { toast(e.message); }
}

async function agregarABitacora(idLibro) {
  try {
    await api("POST", "/bitacoras", { id_libro: Number(idLibro) });
    toast("Agregado a tu bitacora", "ok");
  } catch (e) { toast(e.message); }
}

async function cargarPerfil() {
  const u = await api("GET", `/usuarios/${estado.usuarioId}`);
  estado.usuario = u;
  $("#perfil-datos").innerHTML = `
    <dt>ID</dt><dd>${u.id}</dd>
    <dt>Nombre</dt><dd>${esc(u.nombre)}</dd>
    <dt>Email</dt><dd>${esc(u.email)}</dd>
    <dt>Rol</dt><dd>${bonito(u.rol)}</dd>
    <dt>Estado</dt><dd>${u.activo ? "Activo" : "Inactivo"}</dd>
    <dt>Creado</dt><dd>${fecha(u.creado_en)}</dd>`;
}

function poblarGeneros() {
  for (const sel of document.querySelectorAll("select[name='genero']")) {
    for (const g of GENEROS) {
      const opt = document.createElement("option");
      opt.value = g; opt.textContent = bonito(g);
      sel.appendChild(opt);
    }
  }
}

function poblarSelectsDetalle() {
  $("#detalle-estado").innerHTML =
    "<option value=''>— estado —</option>" +
    ESTADOS.map((s) => `<option value="${s}">${bonito(s)}</option>`).join("");
  $("#detalle-calif").innerHTML =
    "<option value=''>— calif —</option>" +
    [1, 2, 3, 4, 5].map((n) => `<option value="${n}">${n} ★</option>`).join("");
}

function payloadLibro(form) {
  const fd = new FormData(form);
  const p = { titulo: fd.get("titulo").trim() };
  if (fd.get("genero")) p.genero = fd.get("genero");
  if (fd.get("isbn")?.trim()) p.isbn = fd.get("isbn").trim();
  if (fd.get("num_paginas")) p.num_paginas = Number(fd.get("num_paginas"));
  return p;
}

$("#modal-aceptar").addEventListener("click", () => resolverModal(true));
$("#modal-cancelar").addEventListener("click", () => resolverModal(false));
$("#modal-overlay").addEventListener("click", (ev) => {
  if (ev.target.id === "modal-overlay") resolverModal(false);
});
$("#modal-input").addEventListener("keydown", (ev) => {
  if (ev.key === "Enter") { ev.preventDefault(); resolverModal(true); }
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    const esLogin = tab.dataset.tab === "login";
    $("#form-login").classList.toggle("hidden", !esLogin);
    $("#form-signup").classList.toggle("hidden", esLogin);
  });
});

$("#form-login").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fd = new FormData(ev.target);
  try { await hacerLogin(fd.get("email"), fd.get("password")); }
  catch (e) { toast(e.message); }
});

$("#form-signup").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fd = new FormData(ev.target);
  try {
    await api("POST", "/usuarios", {
      nombre: fd.get("nombre"), email: fd.get("email"), password: fd.get("password"),
    });
    toast("Cuenta creada. Entrando…", "ok");
    await hacerLogin(fd.get("email"), fd.get("password"));
  } catch (e) { toast(e.message); }
});

document.querySelectorAll(".nav-link").forEach((link) => {
  link.addEventListener("click", () => mostrarVista(link.dataset.view));
});
$("#btn-logout").addEventListener("click", salir);
$("#btn-volver").addEventListener("click", () => mostrarVista("bitacora"));

$("#lista-bitacora").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-action]");
  const card = ev.target.closest(".card-click");
  if (!card) return;
  const idEntrada = card.dataset.id;

  if (btn && btn.dataset.action === "quitar") {
    if (!(await confirmar("¿Quitar este libro de tu bitacora?"))) return;
    try { await api("DELETE", `/bitacoras/${idEntrada}`); await cargarBitacora(); }
    catch (e) { toast(e.message); }
    return;
  }
  try { await abrirDetalle(idEntrada); }
  catch (e) { toast(e.message); }
});

$("#detalle-estado").addEventListener("change", async (ev) => {
  try { await api("PATCH", `/bitacoras/${estado.entradaActual}`, { estado: ev.target.value || null }); toast("Actualizado", "ok"); }
  catch (e) { toast(e.message); }
});
$("#detalle-calif").addEventListener("change", async (ev) => {
  try { await api("PATCH", `/bitacoras/${estado.entradaActual}`, { calificacion: ev.target.value ? Number(ev.target.value) : null }); toast("Actualizado", "ok"); }
  catch (e) { toast(e.message); }
});

$("#form-apunte").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const contenido = new FormData(ev.target).get("contenido").trim();
  if (!contenido) return;
  try {
    await api("POST", "/apuntes", { id_bitacora: estado.entradaActual, contenido });
    ev.target.reset();
    await renderApuntesDetalle(estado.entradaActual);
  } catch (e) { toast(e.message); }
});

$("#detalle-apuntes").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-action]");
  if (!btn) return;
  const item = btn.closest("[data-apunte]");
  const idApunte = item.dataset.apunte;
  try {
    if (btn.dataset.action === "eliminar-apunte") {
      if (!(await confirmar("¿Eliminar este apunte?"))) return;
      await api("DELETE", `/apuntes/${idApunte}`);
    } else if (btn.dataset.action === "editar-apunte") {
      const actual = item.querySelector(".apunte-texto").textContent;
      const nuevo = await pedirTexto("Editar apunte:", actual);
      if (!nuevo) return;
      await api("PATCH", `/apuntes/${idApunte}`, { contenido: nuevo });
    }
    await renderApuntesDetalle(estado.entradaActual);
  } catch (e) { toast(e.message); }
});

$("#form-libro").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  try {
    await api("POST", "/libros", payloadLibro(ev.target));
    ev.target.reset();
    estado.libroCache = {};
    await renderMisLibros();
    toast("Libro creado", "ok");
  } catch (e) { toast(e.message); }
});

$("#lista-libros").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-action]");
  if (!btn) return;
  const id = btn.closest(".card").dataset.id;
  try {
    if (btn.dataset.action === "eliminar") {
      if (!(await confirmar("¿Eliminar este libro?"))) return;
      await api("DELETE", `/libros/${id}`);
      estado.libroCache = {};
      await renderMisLibros();
    } else if (btn.dataset.action === "agregar") {
      await agregarABitacora(id);
    } else if (btn.dataset.action === "editar") {
      const nuevo = await pedirTexto("Nuevo titulo:", "");
      if (!nuevo) return;
      await api("PATCH", `/libros/${id}`, { titulo: nuevo });
      estado.libroCache = {};
      await renderMisLibros();
    }
  } catch (e) { toast(e.message); }
});

let buscarTimer = null;
$("#buscar-input").addEventListener("input", (ev) => {
  clearTimeout(buscarTimer);
  const q = ev.target.value.trim();
  if (!q) { $("#resultados-busqueda").innerHTML = ""; return; }
  buscarTimer = setTimeout(() => ejecutarBusqueda(q), 300);
});

$("#resultados-busqueda").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-action='agregar-busqueda']");
  if (!btn) return;
  await agregarABitacora(btn.closest(".card").dataset.id);
});

$("#form-libro-publico").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  try {
    await api("POST", "/admin", payloadLibro(ev.target));
    ev.target.reset();
    toast("Libro publico creado", "ok");
  } catch (e) { toast(e.message); }
});

$("#form-promover").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const id = new FormData(ev.target).get("id_usuario");
  try {
    const u = await api("POST", `/admin/usuarios/${id}/promover`);
    toast(`${u.nombre} ahora es admin`, "ok");
    ev.target.reset();
  } catch (e) { toast(e.message); }
});

$("#form-perfil").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fd = new FormData(ev.target);
  const payload = {};
  if (fd.get("nombre")?.trim()) payload.nombre = fd.get("nombre").trim();
  if (fd.get("email")?.trim()) payload.email = fd.get("email").trim();
  if (fd.get("password")) payload.password = fd.get("password");
  if (Object.keys(payload).length === 0) { toast("Nada que cambiar"); return; }
  try {
    await api("PATCH", `/usuarios/${estado.usuarioId}`, payload);
    ev.target.reset();
    await cargarPerfil();
    $("#whoami").textContent = `${estado.usuario.nombre} · ${bonito(estado.usuario.rol)}`;
    toast("Perfil actualizado", "ok");
  } catch (e) { toast(e.message); }
});

$("#btn-baja").addEventListener("click", async () => {
  if (!(await confirmar("¿Dar de baja tu cuenta? Se desactivara y cerraras sesion."))) return;
  try {
    await api("DELETE", `/usuarios/${estado.usuarioId}`);
    toast("Cuenta dada de baja", "ok");
    salir();
  } catch (e) { toast(e.message); }
});

poblarGeneros();
poblarSelectsDetalle();

(async () => {
  if (estado.token && estado.usuarioId) {
    try { await entrarApp(); }
    catch { salir(); }
  }
})();
