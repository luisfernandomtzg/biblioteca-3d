// Biblioteca 3D: dibuja la sala, los estantes y los libros, y manda cada acción al Mostrador
// de Python (python.js). El estado que se dibuja es siempre el que regresa Python.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { iniciarPython } from "./python.js";

const COLOR_CATEGORIA = {
  "Literatura mexicana": ["#8c2f39", "#a3433f", "#6f2433", "#b2573f", "#7d3a2c"],
  "Literatura latinoamericana": ["#2f5d7c", "#3d6e6a", "#254a66", "#4a7a8c", "#355c4f"],
  "Computación": ["#1f5f4a", "#2c3e50", "#33691e", "#1b4f72", "#4a4a6a"],
  "Matemáticas": ["#5b3f8c", "#6d4c9c", "#4a3470", "#7a5aa8"],
  "Ciencias": ["#0f6e7a", "#2a7f62", "#1d5c74"],
  "Consulta": ["#6b4e16", "#7c5a1a", "#5a4212"],
};
const COLOR_ESTADO = {
  disponible: "#2f8f5b", prestado: "#7a8699", vencido: "#c0392b", apartado: "#2e6fd8", consulta: "#b8902a",
};
const NOMBRE_ESTADO = {
  disponible: "En estante", prestado: "Prestado", vencido: "Vencido", apartado: "Apartado", consulta: "Consulta",
};
const SIN_MOVIMIENTO = matchMedia("(prefers-reduced-motion: reduce)").matches;

const $ = (id) => document.getElementById(id);
const fechaLarga = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
const fechaCorta = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString("es-MX", { day: "numeric", month: "short", year: "numeric" });

// ───────────────────────── escena ─────────────────────────
const contenedor = $("escena");
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
contenedor.appendChild(renderer.domElement);

const etiquetas = new CSS2DRenderer();
etiquetas.setSize(innerWidth, innerHeight);
Object.assign(etiquetas.domElement.style, { position: "absolute", inset: "0", pointerEvents: "none" });
contenedor.appendChild(etiquetas.domElement);

const escena = new THREE.Scene();
escena.background = new THREE.Color("#2a2420");
escena.fog = new THREE.Fog("#2a2420", 14, 30);

const camara = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.05, 80);
const VISTA_GENERAL = { posicion: new THREE.Vector3(1.3, 4.3, 9.4), objetivo: new THREE.Vector3(1.3, 1.2, -1.2) };
camara.position.copy(VISTA_GENERAL.posicion);

const controles = new OrbitControls(camara, renderer.domElement);
controles.target.copy(VISTA_GENERAL.objetivo);
controles.enableDamping = true;
controles.minDistance = 0.8;
controles.maxDistance = 14;
controles.maxPolarAngle = Math.PI * 0.49;

escena.add(new THREE.HemisphereLight("#fff4e0", "#3a2c22", 0.75));
const sol = new THREE.DirectionalLight("#ffe2b8", 1.6);
sol.position.set(4, 9, 6);
sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048);
Object.assign(sol.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 30 });
escena.add(sol);
const lampara = new THREE.PointLight("#ffc98a", 14, 9, 1.6);
lampara.position.set(0, 2.1, 1.2);
escena.add(lampara);

// Texturas dibujadas al vuelo: el proyecto no lleva imágenes (todo es texto).
function texturaMadera(base, veta, ancho = 512, alto = 512, repeticion = [4, 4]) {
  const lienzo = document.createElement("canvas");
  lienzo.width = ancho;
  lienzo.height = alto;
  const c = lienzo.getContext("2d");
  c.fillStyle = base;
  c.fillRect(0, 0, ancho, alto);
  for (let tabla = 0; tabla < 8; tabla++) {
    const y = (tabla * alto) / 8;
    c.fillStyle = tabla % 2 ? "rgba(0,0,0,0.06)" : "rgba(255,255,255,0.03)";
    c.fillRect(0, y, ancho, alto / 8);
    c.strokeStyle = "rgba(0,0,0,0.25)";
    c.lineWidth = 2;
    c.beginPath(); c.moveTo(0, y); c.lineTo(ancho, y); c.stroke();
    for (let i = 0; i < 14; i++) {
      c.strokeStyle = veta;
      c.globalAlpha = 0.18 + Math.random() * 0.15;
      c.lineWidth = 1 + Math.random() * 1.5;
      c.beginPath();
      const y0 = y + Math.random() * (alto / 8);
      c.moveTo(0, y0);
      for (let x = 0; x <= ancho; x += 32) c.lineTo(x, y0 + Math.sin(x / 60 + i) * 3);
      c.stroke();
    }
    c.globalAlpha = 1;
  }
  const textura = new THREE.CanvasTexture(lienzo);
  textura.colorSpace = THREE.SRGBColorSpace;
  textura.wrapS = textura.wrapT = THREE.RepeatWrapping;
  textura.repeat.set(...repeticion);
  textura.anisotropy = 8;
  return textura;
}

const piso = new THREE.Mesh(
  new THREE.CircleGeometry(16, 64),
  new THREE.MeshStandardMaterial({ map: texturaMadera("#6b4a32", "#2d1c10"), roughness: 0.8 }),
);
piso.rotation.x = -Math.PI / 2;
piso.receiveShadow = true;
escena.add(piso);

const alfombra = new THREE.Mesh(
  new THREE.CircleGeometry(2.6, 64),
  new THREE.MeshStandardMaterial({ color: "#1f5f4a", roughness: 1 }),
);
alfombra.rotation.x = -Math.PI / 2;
alfombra.position.set(0, 0.005, 0.6);
alfombra.receiveShadow = true;
escena.add(alfombra);

const maderaMueble = new THREE.MeshStandardMaterial({
  map: texturaMadera("#5a3a24", "#1e120a", 256, 256, [1, 1]),
  roughness: 0.65,
});

// Mostrador al centro, con su lámpara.
const mostradorMueble = new THREE.Group();
const cubierta = new THREE.Mesh(new RoundedBoxGeometry(2.4, 0.08, 0.9, 3, 0.03), maderaMueble);
cubierta.position.y = 0.95;
const frente = new THREE.Mesh(new RoundedBoxGeometry(2.3, 0.9, 0.75, 3, 0.03), maderaMueble);
frente.position.y = 0.45;
[cubierta, frente].forEach((m) => { m.castShadow = m.receiveShadow = true; mostradorMueble.add(m); });
const pie = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.08, 0.5), new THREE.MeshStandardMaterial({ color: "#222", metalness: 0.6, roughness: 0.4 }));
pie.position.set(0.8, 1.24, -0.1);
const pantalla = new THREE.Mesh(
  new THREE.ConeGeometry(0.18, 0.2, 32, 1, true),
  new THREE.MeshStandardMaterial({ color: "#1f5f4a", side: THREE.DoubleSide, emissive: "#ffb84d", emissiveIntensity: 0.15 }),
);
pantalla.position.set(0.8, 1.55, -0.1);
mostradorMueble.add(pie, pantalla);
mostradorMueble.position.set(0, 0, 1.2);
escena.add(mostradorMueble);
const letrero = document.createElement("div");
letrero.className = "etiqueta-estante";
letrero.textContent = "Mostrador";
const letrero3d = new CSS2DObject(letrero);
letrero3d.position.set(0, 1.25, 0.45);
mostradorMueble.add(letrero3d);

// ───────────────────────── estantes y libros ─────────────────────────
const ANCHO_ESTANTE = 1.9;
const ALTO_ESTANTE = 2.3;
const FONDO_ESTANTE = 0.42;
const REPISAS = [0.12, 0.66, 1.2, 1.74];
const REPISA_PRINCIPAL = 2; // la que queda a la altura de los ojos
const libros = new Map(); // código → { malla, cinta, base, ficha }
const seleccionables = [];

function lomo(ficha, color) {
  const lienzo = document.createElement("canvas");
  lienzo.width = 96;
  lienzo.height = 512;
  const c = lienzo.getContext("2d");
  c.fillStyle = color;
  c.fillRect(0, 0, 96, 512);
  c.fillStyle = "rgba(255,255,255,0.12)";
  c.fillRect(0, 26, 96, 6);
  c.fillRect(0, 480, 96, 6);
  c.save();
  c.translate(52, 256);
  c.rotate(-Math.PI / 2);
  c.fillStyle = "#f6efe0";
  c.textAlign = "center";
  c.textBaseline = "middle";
  let tamano = 34;
  c.font = `600 ${tamano}px Georgia, serif`;
  while (c.measureText(ficha.titulo).width > 400 && tamano > 18) {
    tamano -= 2;
    c.font = `600 ${tamano}px Georgia, serif`;
  }
  c.fillText(ficha.titulo, 0, -4);
  c.restore();
  c.fillStyle = "rgba(246,239,224,0.85)";
  c.font = "bold 20px ui-monospace, monospace";
  c.textAlign = "center";
  c.fillText(ficha.codigo, 48, 505 - 12);
  const textura = new THREE.CanvasTexture(lienzo);
  textura.colorSpace = THREE.SRGBColorSpace;
  textura.anisotropy = 8;
  return textura;
}

function crearEstante(categoria, indice, total, fichas) {
  const grupo = new THREE.Group();
  const angulo = THREE.MathUtils.degToRad(-70 + (140 * indice) / (total - 1));
  const radio = 5.2;
  grupo.position.set(Math.sin(angulo) * radio, 0, -Math.cos(angulo) * radio + 0.8);
  grupo.lookAt(0, 0, 0.8);

  const mueble = new THREE.Group();
  const lado = new THREE.BoxGeometry(0.06, ALTO_ESTANTE, FONDO_ESTANTE);
  for (const x of [-ANCHO_ESTANTE / 2, ANCHO_ESTANTE / 2]) {
    const m = new THREE.Mesh(lado, maderaMueble);
    m.position.set(x, ALTO_ESTANTE / 2, 0);
    mueble.add(m);
  }
  const fondo = new THREE.Mesh(new THREE.BoxGeometry(ANCHO_ESTANTE, ALTO_ESTANTE, 0.03), maderaMueble);
  fondo.position.set(0, ALTO_ESTANTE / 2, -FONDO_ESTANTE / 2);
  mueble.add(fondo);
  const tabla = new THREE.BoxGeometry(ANCHO_ESTANTE, 0.045, FONDO_ESTANTE);
  for (const y of [...REPISAS, ALTO_ESTANTE - 0.02]) {
    const m = new THREE.Mesh(tabla, maderaMueble);
    m.position.set(0, y - 0.02, 0);
    mueble.add(m);
  }
  mueble.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  grupo.add(mueble);

  const paleta = COLOR_CATEGORIA[categoria] ?? ["#555"];
  // Repisas de relleno: libros del acervo que no están en el sistema todavía (decorado).
  const relleno = new THREE.MeshStandardMaterial({ roughness: 0.85 });
  REPISAS.forEach((y, repisa) => {
    if (repisa === REPISA_PRINCIPAL) return;
    let x = -ANCHO_ESTANTE / 2 + 0.07;
    while (x < ANCHO_ESTANTE / 2 - 0.12) {
      const grosor = 0.045 + Math.random() * 0.05;
      const alto = 0.3 + Math.random() * 0.14;
      const material = relleno.clone();
      material.color = new THREE.Color(paleta[Math.floor(Math.random() * paleta.length)]).multiplyScalar(0.32 + Math.random() * 0.2);
      const m = new THREE.Mesh(new THREE.BoxGeometry(grosor, alto, 0.24 + Math.random() * 0.06), material);
      m.position.set(x + grosor / 2, y + alto / 2, 0.02);
      m.rotation.z = Math.random() < 0.08 ? 0.12 : 0;
      m.castShadow = true;
      grupo.add(m);
      x += grosor + 0.004 + (Math.random() < 0.1 ? 0.08 : 0);
    }
  });

  // Repisa principal: los libros del sistema, con su lomo y su estado.
  const y = REPISAS[REPISA_PRINCIPAL];
  const separacion = Math.min(0.32, (ANCHO_ESTANTE - 0.3) / Math.max(fichas.length, 1));
  fichas.forEach((ficha, i) => {
    const color = paleta[i % paleta.length];
    const grosor = 0.12;
    const alto = 0.4 + (i % 3) * 0.03;
    const tapa = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
    const frenteLomo = new THREE.MeshStandardMaterial({ map: lomo(ficha, color), roughness: 0.55 });
    // Caja con seis materiales: la cara +z (índice 4) es el lomo que mira al centro de la sala.
    const malla = new THREE.Mesh(new THREE.BoxGeometry(grosor, alto, 0.27), [tapa, tapa, tapa, tapa, frenteLomo, tapa]);
    const xBase = -((fichas.length - 1) * separacion) / 2 + i * separacion;
    malla.position.set(xBase, y + alto / 2, 0.03);
    malla.castShadow = true;
    malla.userData.codigo = ficha.codigo;

    const cinta = new THREE.Mesh(
      new THREE.BoxGeometry(grosor + 0.01, 0.035, 0.275),
      new THREE.MeshStandardMaterial({ color: COLOR_ESTADO.apartado, emissive: COLOR_ESTADO.apartado, emissiveIntensity: 0.4 }),
    );
    cinta.position.y = alto / 2 - 0.07;
    cinta.visible = false;
    malla.add(cinta);

    grupo.add(malla);
    seleccionables.push(malla);
    libros.set(ficha.codigo, {
      malla, cinta, ficha,
      base: { x: xBase, z: 0.03 },
      objetivo: { z: 0.03, opacidad: 1, brillo: 0 },
      materiales: [tapa, frenteLomo],
    });
  });

  const etiqueta = document.createElement("div");
  etiqueta.className = "etiqueta-estante";
  etiqueta.textContent = categoria;
  const etiqueta3d = new CSS2DObject(etiqueta);
  etiqueta3d.position.set(0, ALTO_ESTANTE + 0.22, 0);
  grupo.add(etiqueta3d);

  escena.add(grupo);
}

// ───────────────────────── estado y dibujo ─────────────────────────
let python = null;
let estado = null;
let seleccionado = null;
let socioResaltado = null;
let ocupado = false;

function aplicarEstado(nuevo) {
  estado = nuevo;
  $("hoy").textContent = fechaLarga(estado.hoy);
  for (const ficha of estado.libros) {
    const libro = libros.get(ficha.codigo);
    if (!libro) continue;
    libro.ficha = ficha;
    const fuera = ficha.estado === "prestado" || ficha.estado === "vencido";
    libro.objetivo.z = fuera ? 0.55 : ficha.estado === "apartado" ? 0.09 : 0.03;
    libro.objetivo.opacidad = ficha.estado === "vencido" ? 0.6 : fuera ? 0.22 : 1;
    libro.cinta.visible = ficha.estado === "apartado";
    for (const material of libro.materiales) {
      material.transparent = fuera;
      material.depthWrite = !fuera;
      material.emissive = new THREE.Color(ficha.estado === "vencido" ? COLOR_ESTADO.vencido : "#000000");
    }
    libro.malla.castShadow = !fuera;
  }
  dibujarSocios();
  if (seleccionado) mostrarFicha(seleccionado, false);
}

function pedir(accion, datos) {
  if (!python || ocupado) return;
  ocupado = true;
  try {
    const respuesta = python.ejecutar(accion, datos);
    anotar(respuesta.mensaje, respuesta.ok);
    aplicarEstado(respuesta.estado);
  } catch (error) {
    anotar(`Error inesperado: ${error.message}`, false);
    console.error(error);
  } finally {
    ocupado = false;
  }
}

function anotar(texto, ok) {
  const li = document.createElement("li");
  li.className = ok ? "ok" : "no";
  const hora = document.createElement("time");
  hora.textContent = estado ? fechaCorta(estado.hoy) : "";
  li.append(hora, texto);
  $("bitacora").append(li);
  while ($("bitacora").children.length > 40) $("bitacora").firstChild.remove();
}

// ───────────────────────── panel ─────────────────────────
function cambiarPestana(nombre) {
  for (const id of ["libro", "socios", "reglas"]) {
    $(`tab-${id}`).setAttribute("aria-selected", String(id === nombre));
    $(`vista-${id}`).hidden = id !== nombre;
  }
}
["libro", "socios", "reglas"].forEach((id) => $(`tab-${id}`).addEventListener("click", () => cambiarPestana(id)));

function boton(texto, alHacer, clase = "") {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = texto;
  if (clase) b.className = clase;
  b.addEventListener("click", alHacer);
  return b;
}

function nombreSocio(numero) {
  return estado.socios.find((s) => s.numero === numero)?.nombre ?? numero;
}

function mostrarFicha(codigo, volar = true) {
  seleccionado = codigo;
  const { ficha, malla } = libros.get(codigo);
  cambiarPestana("libro");
  $("libro-vacio").hidden = true;
  $("libro-ficha").hidden = false;
  $("ficha-codigo").textContent = ficha.codigo;
  $("ficha-titulo").textContent = ficha.titulo;
  $("ficha-autor").textContent = ficha.autor;
  const chip = $("ficha-estado");
  chip.textContent = NOMBRE_ESTADO[ficha.estado];
  chip.className = `chip ${ficha.estado}`;
  $("ficha-categoria").textContent = ficha.categoria;

  const datos = $("ficha-datos");
  datos.replaceChildren();
  const fila = (dt, dd) => {
    const a = document.createElement("dt"); a.textContent = dt;
    const b = document.createElement("dd"); b.textContent = dd;
    datos.append(a, b);
  };
  if (ficha.socio) fila("Lo tiene", nombreSocio(ficha.socio));
  if (ficha.vence) fila("Regresa a más tardar", fechaLarga(ficha.vence));
  if (ficha.estado === "vencido") fila("Multa si regresa hoy", `${ficha.multa_si_regresa_hoy} pesos`);
  if (ficha.apartado_por) fila("Apartado para", nombreSocio(ficha.apartado_por));
  if (ficha.es_consulta) fila("Uso", "Solo en sala");

  const selector = $("ficha-socio");
  const previo = selector.value;
  selector.replaceChildren(...estado.socios.map((s) => new Option(`${s.numero} · ${s.nombre}`, s.numero)));
  selector.value = ficha.apartado_por ?? (estado.socios.some((s) => s.numero === previo) ? previo : estado.socios[0].numero);
  const prestado = ficha.estado === "prestado" || ficha.estado === "vencido";
  selector.parentElement.hidden = prestado;

  const acciones = $("ficha-acciones");
  acciones.replaceChildren();
  if (prestado) {
    acciones.append(boton("Recibir devolución", () => pedir("devolver", { libro: codigo }), ficha.estado === "vencido" ? "peligro" : ""));
  } else {
    acciones.append(boton("Prestar", () => pedir("prestar", { socio: selector.value, libro: codigo })));
    if (ficha.estado === "apartado") {
      acciones.append(boton("Quitar apartado", () => pedir("liberar", { libro: codigo }), "secundario"));
    } else {
      acciones.append(boton("Apartar", () => pedir("apartar", { socio: selector.value, libro: codigo }), "secundario"));
    }
  }

  if (volar) {
    const destino = new THREE.Vector3();
    malla.getWorldPosition(destino);
    const haciaCentro = new THREE.Vector3(0, destino.y, 0.8).sub(destino).normalize();
    volarA(destino.clone().add(haciaCentro.multiplyScalar(2.3)).add(new THREE.Vector3(0, 0.25, 0)), destino);
  }
}

$("vista-general").addEventListener("click", () => {
  seleccionado = null;
  $("libro-ficha").hidden = true;
  $("libro-vacio").hidden = false;
  volarA(VISTA_GENERAL.posicion, VISTA_GENERAL.objetivo);
});

function dibujarSocios() {
  const lista = $("lista-socios");
  lista.replaceChildren();
  for (const socio of estado.socios) {
    const li = document.createElement("li");
    const titulo = document.createElement("h3");
    titulo.textContent = `${socio.nombre}`;
    const fila1 = document.createElement("div");
    fila1.className = "fila";
    fila1.append(`${socio.numero} · ${socio.prestados.length} de ${estado.reglas.max_libros_por_socio} libros`);
    const medidor = document.createElement("div");
    medidor.className = "medidor";
    const barra = document.createElement("span");
    barra.style.width = `${(100 * socio.prestados.length) / estado.reglas.max_libros_por_socio}%`;
    medidor.append(barra);
    const fila2 = document.createElement("div");
    fila2.className = "fila";
    const adeudo = document.createElement("span");
    if (socio.adeudo) { adeudo.className = "adeudo"; adeudo.textContent = `Debe ${socio.adeudo} pesos`; }
    else adeudo.textContent = "Sin adeudo";
    const acciones = document.createElement("span");
    acciones.append(boton(socioResaltado === socio.numero ? "Dejar de resaltar" : "Ver sus libros", () => {
      socioResaltado = socioResaltado === socio.numero ? null : socio.numero;
      dibujarSocios();
    }, "secundario"));
    if (socio.adeudo) acciones.append(" ", boton("Cobrar", () => pedir("pagar", { socio: socio.numero }), "peligro"));
    fila2.append(adeudo, acciones);
    const resumen = document.createElement("p");
    resumen.className = "pista";
    resumen.textContent = socio.resumen;
    li.append(titulo, fila1, medidor, fila2, resumen);
    lista.append(li);
  }
}

function dibujarReglas() {
  const r = estado.reglas;
  const reglas = [
    `Cada socio puede tener como máximo ${r.max_libros_por_socio} libros prestados al mismo tiempo.`,
    `Los préstamos duran ${r.dias_prestamo} días.`,
    `Por cada día de retraso se cobran ${r.multa_por_dia} pesos, con tope de ${r.tope_multa_por_libro} pesos por libro.`,
    "Quien debe multas no puede pedir otro libro hasta pagarlas.",
    "Un libro apartado solo se le presta a quien lo apartó.",
    "Los libros de consulta nunca salen de la biblioteca.",
  ];
  $("lista-reglas").replaceChildren(...reglas.map((t) => Object.assign(document.createElement("li"), { textContent: t })));
}

$("buscar").addEventListener("input", (e) => {
  const texto = e.target.value.trim().toLowerCase();
  const lista = $("resultados");
  lista.replaceChildren();
  if (!texto || !estado) return;
  for (const ficha of estado.libros.filter((l) => l.titulo.toLowerCase().includes(texto)).slice(0, 8)) {
    const li = document.createElement("li");
    li.append(boton(`${ficha.titulo} · ${NOMBRE_ESTADO[ficha.estado]}`, () => mostrarFicha(ficha.codigo)));
    lista.append(li);
  }
});

document.querySelectorAll("[data-avanzar]").forEach((b) =>
  b.addEventListener("click", () => pedir("avanzar", { dias: Number(b.dataset.avanzar) })));
$("reiniciar").addEventListener("click", () => pedir("reiniciar"));

// ───────────────────────── interacción 3D ─────────────────────────
const rayo = new THREE.Raycaster();
const puntero = new THREE.Vector2();
const globo = Object.assign(document.createElement("div"), { className: "globo", hidden: true });
document.body.append(globo);
let encima = null;
let arrastre = 0;

function libroBajoPuntero(evento) {
  puntero.set((evento.clientX / innerWidth) * 2 - 1, -(evento.clientY / innerHeight) * 2 + 1);
  rayo.setFromCamera(puntero, camara);
  return rayo.intersectObjects(seleccionables, false)[0]?.object.userData.codigo ?? null;
}

renderer.domElement.addEventListener("pointermove", (evento) => {
  arrastre += Math.abs(evento.movementX) + Math.abs(evento.movementY);
  if (!estado) return;
  encima = libroBajoPuntero(evento);
  renderer.domElement.style.cursor = encima ? "pointer" : "grab";
  if (encima) {
    const { ficha } = libros.get(encima);
    globo.textContent = `${ficha.titulo} · ${NOMBRE_ESTADO[ficha.estado]}`;
    globo.style.left = `${evento.clientX}px`;
    globo.style.top = `${evento.clientY}px`;
  }
  globo.hidden = !encima;
});
renderer.domElement.addEventListener("pointerdown", () => { arrastre = 0; });
renderer.domElement.addEventListener("pointerup", (evento) => {
  if (arrastre > 6 || !estado) return;
  const codigo = libroBajoPuntero(evento);
  if (codigo) mostrarFicha(codigo);
});

let vuelo = null;
function volarA(posicion, objetivo) {
  if (SIN_MOVIMIENTO) {
    camara.position.copy(posicion);
    controles.target.copy(objetivo);
    return;
  }
  vuelo = { desde: camara.position.clone(), hacia: posicion.clone(), objDesde: controles.target.clone(), objHacia: objetivo.clone(), t: 0 };
}

addEventListener("resize", () => {
  camara.aspect = innerWidth / innerHeight;
  camara.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  etiquetas.setSize(innerWidth, innerHeight);
});

const reloj = new THREE.Clock();
function cuadro() {
  const dt = Math.min(reloj.getDelta(), 0.05);
  const t = reloj.elapsedTime;
  if (vuelo) {
    vuelo.t = Math.min(1, vuelo.t + dt / 0.9);
    const k = 1 - Math.pow(1 - vuelo.t, 3);
    camara.position.lerpVectors(vuelo.desde, vuelo.hacia, k);
    controles.target.lerpVectors(vuelo.objDesde, vuelo.objHacia, k);
    if (vuelo.t === 1) vuelo = null;
  }
  const suavizado = SIN_MOVIMIENTO ? 1 : 1 - Math.pow(0.001, dt);
  for (const [codigo, libro] of libros) {
    const { malla, objetivo, materiales, ficha } = libro;
    malla.position.z += (objetivo.z - malla.position.z) * suavizado;
    const resaltado = codigo === encima || codigo === seleccionado || (socioResaltado && (ficha.socio === socioResaltado || ficha.apartado_por === socioResaltado));
    const elevacion = resaltado ? 0.04 : 0;
    malla.position.y += (REPISAS[REPISA_PRINCIPAL] + malla.geometry.parameters.height / 2 + elevacion - malla.position.y) * suavizado;
    for (const material of materiales) {
      material.opacity += (objetivo.opacidad - material.opacity) * suavizado;
      if (ficha.estado === "vencido") material.emissiveIntensity = 0.35 + 0.35 * Math.sin(t * 4);
      else material.emissiveIntensity = resaltado ? 0.25 : 0;
      if (resaltado && ficha.estado !== "vencido") material.emissive.set("#ffcf7a");
      else if (ficha.estado !== "vencido") material.emissive.set("#000000");
    }
  }
  controles.update();
  renderer.render(escena, camara);
  etiquetas.render(escena, camara);
  requestAnimationFrame(cuadro);
}

// ───────────────────────── arranque ─────────────────────────
async function arrancar() {
  const aviso = (texto) => { $("cargando-texto").textContent = texto; };
  try {
    python = await iniciarPython(aviso);
    const inicial = python.estado();
    inicial.categorias.forEach((categoria, i, todas) =>
      crearEstante(categoria, i, todas.length, inicial.libros.filter((l) => l.categoria === categoria)));
    aplicarEstado(inicial);
    dibujarReglas();
    $("version-python").textContent = `Python ${python.version} (Pyodide) · paquete biblioteca`;
    anotar(`Mostrador abierto: ${inicial.libros.length} libros y ${inicial.socios.length} socios.`, true);
    const vencidos = inicial.libros.filter((l) => l.estado === "vencido");
    if (vencidos.length) anotar(`${vencidos.length} préstamo(s) vencido(s): ${vencidos.map((l) => l.codigo).join(", ")}.`, false);
    $("cargando").classList.add("listo");
  } catch (error) {
    console.error(error);
    $("cargando").classList.add("error");
    aviso(`No se pudo abrir el mostrador: ${error.message}`);
  }
}

cuadro();
arrancar();
