// Edificios que se recorren a pie: carga la geometría y la luz precalculadas por comun/exportar_web.py
import * as THREE from 'three';
import casaI from '../web/casa.json';
import casaBin from '../web/casa.bin.gz';
import casaLuz from '../web/luz.webp';
import heuraI from '../web/heura.json';
import heuraBin from '../web/heura.bin.gz';
import heuraLuz from '../web/heura-luz.webp';
import termasI from '../web/termas.json';
import termasBin from '../web/termas.bin.gz';
import termasLuz from '../web/termas-luz.webp';

const tex = n => require(`../web/tex/${n}.webp`);
const EVN = ['excavado', 'deducido', 'inventado'];
// planta: [u0, v0, u1, v1] en metros de la ciudad. aMundo: coordenadas del modelo -> escena
export const DATOS = {
  dofins: {I: casaI, BIN: casaBin, LUZ: casaLuz, planta: casaI.planta, // en píxeles de la planta publicada
    aMundo: (px, py, z) => new THREE.Vector3((px - 348) / 22.9 - 16.1 + casaI.origen[0], z + casaI.origen[1], (py - 490) / 22.9 - 20.4 + casaI.origen[2])},
  heura: {I: heuraI, BIN: heuraBin, LUZ: heuraLuz, planta: heuraI.planta, // en metros, como en heura.py
    aMundo: (x, y, z) => new THREE.Vector3(x - 14.3 + heuraI.origen[0], z + heuraI.origen[1], 19.85 - y + heuraI.origen[2])},
  termas: {I: termasI, BIN: termasBin, LUZ: termasLuz, planta: termasI.planta, // en metros, como en termas.py
    aMundo: (x, y, z) => new THREE.Vector3(x - 10 + termasI.origen[0], z + termasI.origen[1], 15 - y + termasI.origen[2])},
};

const imagen = (src, aniso) => new Promise((ok, no) => new THREE.TextureLoader().load(src, t => {
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; ok(t);
}, undefined, no));

const texturas = {}; // compartidas entre edificios
export async function cargar(id, EV, aniso) {
  const {I, BIN, LUZ} = DATOS[id];
  const buf = await new Response(new Blob([BIN]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const luz = await imagen(LUZ, 1); luz.channel = 1;
  const maps = {};
  await Promise.all([...new Set(Object.values(I.materiales).map(m => m.tex).filter(Boolean))].map(async n => {
    const t = maps[n] = await (texturas[n] ??= imagen(tex(n), aniso)); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  }));
  const lineal = Uint16Array.from({length: 256}, (_, i) => new THREE.Color().setRGB(i / 255, 0, 0, THREE.SRGBColorSpace).r * 65535);
  const ev = EV.map(h => new THREE.Color(h));
  const base = {side: THREE.DoubleSide, vertexColors: true};
  // las superficies grandes solo tienen cara buena: el dorso queda dentro del muro
  const conMapa = {side: THREE.FrontSide, lightMap: luz, lightMapIntensity: Math.PI};
  const evLuz = new THREE.MeshBasicMaterial({...base, ...conMapa}), evVert = new THREE.MeshBasicMaterial(base), mats = {};

  const grupo = new THREE.Group(); grupo.name = id;
  grupo.position.fromArray(I.origen); grupo.scale.setScalar(.001);
  const partes = I.partes.map(p => {
    const g = new THREE.BufferGeometry(), n = p.nv, id = new Uint16Array(buf, p.id, n);
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, p.idx, p.ni), 1));
    // copia con relleno: WebGL prefiere vértices alineados a 4 bytes
    const src = new Int16Array(buf, p.pos, n * 3), pos = new Int16Array(n * 4);
    for (let i = 0; i < n; i++) { pos[i * 4] = src[i * 3]; pos[i * 4 + 1] = src[i * 3 + 1]; pos[i * 4 + 2] = src[i * 3 + 2]; }
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(pos, 4), 3, 0));
    if (p.uv !== undefined) {
      const a = new Int16Array(buf, p.uv, n * 2), f = new Float32Array(n * 2);
      for (let i = 0; i < f.length; i++) f[i] = a[i] * p.uvk;
      g.setAttribute('uv', new THREE.BufferAttribute(f, 2));
    }
    if (p.lm !== undefined) g.setAttribute('uv1', new THREE.BufferAttribute(new Uint16Array(buf, p.lm, n * 2), 2, true));
    const nat = new Uint16Array(n * 4).fill(65535), evc = new Uint16Array(n * 4).fill(65535), l = p.luz !== undefined && new Uint8Array(buf, p.luz, n * 3);
    for (let i = 0; i < n; i++) {
      const c = ev[I.objetos[id[i]][1]].toArray();
      for (let k = 0; k < 3; k++) { const s = l ? lineal[l[i * 3 + k]] : 65535; nat[i * 4 + k] = s; evc[i * 4 + k] = s * c[k]; }
    }
    const col = {nat: new THREE.BufferAttribute(nat, 4, true), ev: new THREE.BufferAttribute(evc, 4, true)};
    g.setAttribute('color', col.nat);
    const conLm = p.lm !== undefined, M = I.materiales[p.mat];
    const mat = mats[p.mat + conLm] ??= new THREE.MeshBasicMaterial({...base, ...(conLm && conMapa), map: maps[M.tex] ?? null,
      ...(M.alfa && {color: new THREE.Color().setRGB(...M.color, THREE.SRGBColorSpace).multiplyScalar(2.2), transparent: true, opacity: M.alfa, depthWrite: false}), ...(M.luce && {vertexColors: false}),
      color: M.color ? new THREE.Color().setRGB(...M.color, THREE.SRGBColorSpace) : '#fff'});
    const m = new THREE.Mesh(g, mat); m.name = p.mat; m.castShadow = conLm;
    m.userData = {fase: p.f, techo: !!p.techo, grande: conLm, id, col, mat, evMat: conLm ? evLuz : evVert};
    grupo.add(m); return m;
  });

  const cajas = [0, 1, 2].map(f => I.obstaculos.filter(c => !c[6] || c[6] === f));
  const estado = {fase: 1, techo: true};
  const ver = () => { for (const m of partes) { const d = m.userData; m.visible = (!d.fase || d.fase === estado.fase) && (estado.techo || !d.techo); } };
  ver(); grupo.updateMatrixWorld(true);
  return {
    grupo, estado,
    poner(k, v) { estado[k] = v; ver(); },
    modo(m) { for (const p of partes) { p.geometry.setAttribute('color', p.userData.col[m]); p.material = m === 'ev' ? p.userData.evMat : p.userData.mat; } },
    visibles: () => grupo.visible ? partes.filter(m => m.visible) : [],
    solidos: () => grupo.visible ? partes.filter(m => m.visible && m.userData.grande && !m.userData.techo) : [],
    // cajas de muebles y columnas de la fase visible: [x0, z0, y0, x1, z1, y1, fase]
    obstaculos: () => grupo.visible ? cajas[estado.fase] : [],
    objeto(hit) { const d = hit.object.userData; if (!d.id) return null; const [nombre, e] = I.objetos[d.id[hit.face.a]]; return {nombre, e, evidencia: EVN[e], id}; },
  };
}
