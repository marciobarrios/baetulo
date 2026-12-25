// La Badalona actual: segunda escena, con la misma cámara que la romana, y las dos líneas de costa
import * as THREE from 'three';
import P from '../data/plan.json';
import T from '../data/terrain.json';
import M from '../data/modern.json';
import BIN from '../data/edificios.bin.gz';

const PISO = 3.1; // metros por planta: el Catastro da plantas, no alturas
export const TONO = {roma: '#c2410c', hoy: '#1d4ed8'};
const U = -T.u0, V0 = T.v0, V1 = T.v0 + (T.nv - 1) * T.step;

const entre = (l, u) => { // v de una línea dada como lista de [u, v] con u creciente
  const i = Math.max(1, Math.min(l.length - 1, l.findIndex(p => p[0] >= u) + (u > l.at(-1)[0] ? l.length : 0))), [a, b] = [l[i - 1], l[i]];
  return a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (u - a[0]) / (b[0] - a[0])));
};
export const costaRoma = u => entre(P.costa.linea, u);
export const costaHoy = u => entre(M.costa, u);

// altura del terreno actual, sin mar
export function relieve(u, v) {
  const a = Math.min(T.nu - 1.001, Math.max(0, (u - T.u0) / T.step)), b = Math.min(T.nv - 1.001, Math.max(0, (v - T.v0) / T.step));
  const i = a | 0, j = b | 0, f = a - i, g = b - j, z = (p, q) => T.z[q * T.nu + p];
  return (z(i, j) * (1 - f) + z(i + 1, j) * f) * (1 - g) + (z(i, j + 1) * (1 - f) + z(i + 1, j + 1) * f) * g;
}
function suelo(u, v) { // el modelo del terreno falla en la orilla: ahí la playa sube con pendiente fija
  const d = v - costaHoy(u), playa = .25 + Math.max(0, d) * .05;
  return d < 0 ? .2 : Math.min(playa, Math.max(relieve(u, v), Math.min(1.5, playa)));
}

// cinta pegada al suelo; trazo: longitud de los guiones, 0 para una línea continua
export function cinta(puntos, ancho, color, {alto, trazo = 0, opacidad = 1}) {
  const pos = []; let s = 0;
  for (let i = 1; i < puntos.length; i++) {
    const [a, b] = [puntos[i - 1], puntos[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / 5));
    if (!L) continue;
    const x = -(b[1] - a[1]) / L * ancho / 2, y = (b[0] - a[0]) / L * ancho / 2;
    const p = (k, l) => { const u = a[0] + (b[0] - a[0]) * k / n + x * l, v = a[1] + (b[1] - a[1]) * k / n + y * l; return [u, Math.max(.2, alto(u, v)) + .8, -v]; };
    for (let k = 0; k < n; k++, s += L / n) if (!trazo || s % trazo < trazo * .6) pos.push(...p(k, -1), ...p(k + 1, -1), ...p(k + 1, 1), ...p(k, -1), ...p(k + 1, 1), ...p(k, 1));
  }
  const m = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)),
    new THREE.MeshBasicMaterial({color, side: THREE.DoubleSide, transparent: true, opacity: opacidad, depthTest: false, depthWrite: false, fog: false}));
  m.renderOrder = 6; return m;
}

// ---- costas -----------------------------------------------------------
const medida = (() => { // de la costa romana a la actual, por el camino más corto, a la altura del Carrer de Mar
  const a = [-60, costaRoma(-60)]; let b, d = Infinity;
  for (let u = -400; u < 400; u++) { const e = Math.hypot(u - a[0], costaHoy(u) - a[1]); if (e < d) { d = e; b = [u, costaHoy(u)]; } }
  return {a, b, d: Math.round(d / 50) * 50};
})();
export const AVANCE = {texto: {ca: `Uns ${medida.d} m de terra guanyada al mar`, es: `Unos ${medida.d} m de tierra ganada al mar`}, p: medida.a.map((x, i) => x + (medida.b[i] - x) * .68)};
export function costas(alto, conMargen) {
  const g = new THREE.Group(), us = Array.from({length: 2 * U / 16 + 1}, (_, i) => -U + i * 16), roma = us.map(u => [u, costaRoma(u)]);
  if (conMargen) g.add(cinta(roma, 2 * P.costa.margen, TONO.roma, {alto, opacidad: .2}));
  g.add(cinta(roma, 7, TONO.roma, {alto, trazo: 28}), cinta(us.map(u => [u, costaHoy(u)]), 7, TONO.hoy, {alto}), cinta([medida.a, medida.b], 2.5, '#2b2a26', {alto, trazo: 12}));
  return g;
}

// ---- plano pintado ----------------------------------------------------
function lienzo(escala, pinta) {
  const c = document.createElement('canvas'); c.width = 2 * U * escala; c.height = (V1 - V0) * escala;
  const x = c.getContext('2d'); x.setTransform(escala, 0, 0, -escala, U * escala, V1 * escala); x.lineCap = x.lineJoin = 'round';
  pinta(x, (l, cerrada) => { x.beginPath(); l.forEach(p => x.lineTo(...p)); if (cerrada) x.closePath(); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const traza = (x, via, l, ancho, color) => { via(l); x.lineWidth = ancho; x.strokeStyle = color; x.stroke(); };
const uvPlano = (u, v) => [(u + U) / (2 * U), (v - V0) / (V1 - V0)];

// calles actuales sobre la ciudad romana
export function callesSobre(alto, escala, aniso) {
  const map = lienzo(escala, (x, via) => { for (const l of M.tren) traza(x, via, l, 4, '#334155'); for (const [a, , l] of M.calles) traza(x, via, l, a, TONO.hoy); });
  map.anisotropy = aniso;
  const g = new THREE.PlaneGeometry(2 * U, V1 - V0, 2 * U / 8, (V1 - V0) / 8); g.rotateX(-Math.PI / 2); g.translate(0, 0, -(V0 + V1) / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.max(.2, alto(p.getX(i), -p.getZ(i))) + .5);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({map, transparent: true, opacity: .62, depthTest: false, depthWrite: false, fog: false}));
  m.renderOrder = 4; return m;
}

// ---- escena -----------------------------------------------------------
function terreno(escala, aniso) {
  const nu = 2 * U / 8, nv = 200, pos = [], uv = [], ix = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = -U + i * 8, c = Math.max(V0, costaHoy(u)), v = V1 + (c - V1) * j / nv;
    pos.push(u, suelo(u, v), -v); uv.push(...uvPlano(u, v));
    if (i < nu && j < nv) { const k = j * (nu + 1) + i; ix.push(k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  const map = lienzo(escala, (x, via) => {
    x.fillStyle = '#d3d5cf'; x.fillRect(-U, V0, 2 * U, V1 - V0);
    const llena = (ls, color) => { x.fillStyle = color; for (const l of ls) { via(l, true); x.fill(); } };
    llena(M.playas, '#ecdcab'); llena(M.parques, '#a9bf8b'); llena(M.plazas, '#e4dfd2');
    for (const [a, , l] of M.calles) traza(x, via, l, a, a >= 11 ? '#878d95' : '#a3a8ad');
    for (const l of M.tren) { traza(x, via, l, 4.5, '#8a7f73'); traza(x, via, l, 1.2, '#4b4640'); }
  });
  map.anisotropy = aniso;
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({map})); m.receiveShadow = true; return m;
}

async function edificios() {
  const buf = await new Response(new Blob([BIN]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [n, m] = new Uint32Array(buf, 0, 2), np = (buf.byteLength - 8 - m * 2 - n * 3) / 4;
  const xy = new Int16Array(buf, 8, np * 2), largo = new Uint16Array(buf, 8 + np * 4, m), pie = 8 + np * 4 + m * 2;
  const plantas = new Uint8Array(buf, pie, n), marca = new Uint8Array(buf, pie + n, n), nrec = new Uint8Array(buf, pie + 2 * n, n);
  const pos = [], nor = [], col = [], cual = [], borde = [];
  const vert = (p, y, nx, ny, nz, c) => { pos.push(p.x, y, -p.y); nor.push(nx * 127, ny * 127, nz * 127, 0); col.push(...c, 255); };
  let r = 0, q = 0;
  for (let e = 0; e < n; e++) {
    const rec = [];
    for (let k = 0; k < nrec[e]; k++, r++) {
      let x = 0, y = 0; const l = [];
      for (let i = 0; i < largo[r]; i++, q += 2) l.push(new THREE.Vector2((x += xy[q]) / 10, (y += xy[q + 1]) / 10));
      if (THREE.ShapeUtils.isClockWise(l) === !k) l.reverse(); // exterior y patios en sentidos opuestos: así las fachadas miran hacia fuera
      rec.push(l);
    }
    const hs = rec[0].map(p => suelo(p.x, p.y)), z0 = Math.min(...hs) - 1, z1 = hs.reduce((a, b) => a + b) / hs.length + plantas[e] * PISO + .5;
    const t = 232 + e * 37 % 19, muro = marca[e] ? [196, 88, 112] : [t - 8, t - 6, t - 2], techo = marca[e] ? [214, 108, 130] : [t + 2, t + 2, t];
    for (const l of rec) for (let i = 0; i < l.length; i++) {
      const a = l[i], b = l[(i + 1) % l.length], L = a.distanceTo(b) || 1, nx = (b.y - a.y) / L, nz = (b.x - a.x) / L;
      for (const [p, y] of [[a, z0], [b, z0], [b, z1], [a, z0], [b, z1], [a, z1]]) vert(p, y, nx, 0, nz, muro);
      cual.push(e, e); borde.push(a.x, z1, -a.y, b.x, z1, -b.y);
    }
    const todos = rec.flat();
    for (let [a, b, c] of THREE.ShapeUtils.triangulateShape(rec[0], rec.slice(1))) {
      [a, b, c] = [todos[a], todos[b], todos[c]]; if ((b.x - a.x) * (c.y - a.y) < (b.y - a.y) * (c.x - a.x)) [b, c] = [c, b];
      for (const p of [a, b, c]) vert(p, z1, 0, 1, 0, techo); cual.push(e);
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nor), 4, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(col), 4, true));
  const malla = new THREE.Mesh(g, new THREE.MeshLambertMaterial({vertexColors: true})); malla.castShadow = malla.receiveShadow = true;
  const lineas = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(borde, 3)), new THREE.LineBasicMaterial({color: '#475569', transparent: true, opacity: .35}));
  return {malla, lineas, plantas, marca, cual};
}

function muelle() {
  const g = new THREE.Group(), mat = new THREE.MeshLambertMaterial({color: '#9aa1a8'});
  for (const [a, b] of M.muelle.map(l => [l[0], l.at(-1)])) {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]), m = new THREE.Mesh(new THREE.BoxGeometry(L, .8, 4), mat);
    m.position.set((a[0] + b[0]) / 2, 5, -(a[1] + b[1]) / 2); m.rotation.y = Math.atan2(b[1] - a[1], b[0] - a[0]); g.add(m);
    for (let s = 12; s < L; s += 12) { const p = new THREE.Mesh(new THREE.BoxGeometry(1, 6, 3), mat); p.position.set(a[0] + (b[0] - a[0]) * s / L, 2, -(a[1] + (b[1] - a[1]) * s / L)); p.rotation.y = m.rotation.y; g.add(p); }
  }
  return g;
}

export async function crearHoy({fondo, niebla, escala, aniso, sombra}) {
  const escena = new THREE.Scene(); escena.background = fondo; escena.fog = niebla;
  escena.add(new THREE.HemisphereLight('#eef4fa', '#a3a6a4', 1.7));
  const sol = new THREE.DirectionalLight('#fff4e2', 2.3); sol.position.set(-570, 780, 1152); sol.target.position.set(0, 0, 432); sol.castShadow = true; sol.shadow.mapSize.set(sombra, sombra);
  Object.assign(sol.shadow.camera, {left: -1000, right: 1000, top: 800, bottom: -800, near: 20, far: 2600}); sol.shadow.bias = -.0008; sol.shadow.normalBias = 1; escena.add(sol, sol.target);
  const mar = new THREE.Mesh(new THREE.PlaneGeometry(6000, 4000), new THREE.MeshLambertMaterial({color: '#5f97a6'})); mar.rotation.x = -Math.PI / 2; mar.position.set(0, .1, 2205);
  const e = await edificios(), capaCostas = costas(suelo, true);
  escena.add(mar, terreno(escala, aniso), e.malla, e.lineas, muelle(), cinta([...P.limite, P.limite[0]], 4, TONO.roma, {alto: suelo, opacidad: .9}), capaCostas);
  return {escena, costas: capaCostas, triangulos: e.cual.length,
    toca(ray) { // el edificio tocado, o nada
      const h = ray.intersectObject(e.malla)[0]; if (!h) return null;
      const k = e.cual[h.faceIndex]; return {plantas: e.plantas[k], destacado: e.marca[k]};
    }};
}
