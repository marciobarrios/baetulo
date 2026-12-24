// Paseo a pie: arrastrar para mirar, WASD o flechas para andar, tocar el suelo para ir hasta allí
import * as THREE from 'three';

const OJO = 1.62, RADIO = .28, CUERPO = .22, ESCALON = .55, PASO = .25;
export function crearPaseo({cam, el, solidos, obstaculos, suelo, alPisar, alTocar}) {
  const ray = new THREE.Raycaster(), teclas = new Set(), o = new THREE.Vector3(), d = new THREE.Vector3(), abajo = new THREE.Vector3(0, -1, 0);
  let activo = false, giro = 0, alza = 0, pies = 0, ruta = null, dedo = null, sucio = false, pisado;

  function altura(x, z, desde) {
    ray.set(o.set(x, desde + ESCALON, z), abajo); ray.far = 6;
    const h = ray.intersectObjects(solidos(x, z), false)[0], s = suelo(x, z); // s es null dentro de la casa
    if (h && (s === null || h.point.y > s)) return {y: h.point.y, h};
    return {y: s ?? pies, h: null};
  }
  function choca(dx, dz, paso) {
    d.set(dx, 0, dz).normalize(); ray.far = paso + RADIO;
    for (const y of [.62, 1.4]) { ray.set(o.set(cam.position.x, pies + y, cam.position.z), d); if (ray.intersectObjects(solidos(cam.position.x, cam.position.z), false).length) return true; }
    return false;
  }
  // cuánto se mete el cuerpo en una caja vista desde arriba; 0 si no la toca
  const invade = (c, x, z) => Math.max(0, Math.min(x - c[0], c[3] - x, z - c[1], c[4] - z) + CUERPO);
  function tropieza(dx, dz) {
    const {x, z} = cam.position;
    return obstaculos().some(c => c[5] > pies + PASO && c[2] < pies + OJO && invade(c, x + dx, z + dz) > invade(c, x, z)); // salir de una caja siempre se puede
  }
  // avanza por ejes, para deslizarse junto a paredes y muebles; devuelve si se ha movido
  function mueve(dx, dz) {
    let ok = false;
    if (Math.abs(dx) > 1e-5 && !choca(dx, 0, Math.abs(dx)) && !tropieza(dx, 0)) { cam.position.x += dx; ok = true; }
    if (Math.abs(dz) > 1e-5 && !choca(0, dz, Math.abs(dz)) && !tropieza(0, dz)) { cam.position.z += dz; ok = true; }
    return ok;
  }
  function mirar() { cam.rotation.set(alza, giro, 0, 'YXZ'); sucio = true; }
  function pisa(k = 1) {
    const a = altura(cam.position.x, cam.position.z, pies); pies += (a.y - pies) * k; cam.position.y = pies + OJO; sucio = true;
    const k_ = a.h ? a.h.object.id + ':' + a.h.faceIndex : 'calle'; if (k_ !== pisado) { pisado = k_; alPisar(a.h); }
  }
  function ir(p, t) {
    ruta = null; cam.position.copy(p); pies = p.y; pisado = null; pisa();
    giro = Math.atan2(p.x - t.x, p.z - t.z); alza = Math.atan2(t.y - cam.position.y, Math.hypot(t.x - p.x, t.z - p.z)); mirar();
  }
  const util = e => activo && !e.ctrlKey && !e.metaKey && !e.altKey && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
  addEventListener('keydown', e => { if (!util(e) || !/^(Key[WASD]|Arrow)/.test(e.code)) return; e.preventDefault(); teclas.add(e.code); ruta = null; });
  addEventListener('keyup', e => teclas.delete(e.code));
  addEventListener('blur', () => teclas.clear());
  el.addEventListener('pointerdown', e => { if (!activo || dedo) return; dedo = {id: e.pointerId, x: e.clientX, y: e.clientY, mov: 0}; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => {
    if (!activo || dedo?.id !== e.pointerId) return;
    const dx = e.clientX - dedo.x, dy = e.clientY - dedo.y, k = cam.fov * Math.PI / 180 / el.clientHeight;
    dedo.mov += Math.abs(dx) + Math.abs(dy); dedo.x = e.clientX; dedo.y = e.clientY;
    giro += dx * k; alza = Math.max(-1.4, Math.min(1.4, alza + dy * k)); mirar();
  });
  const suelta = e => {
    if (dedo?.id !== e.pointerId) return;
    const toque = activo && e.type === 'pointerup' && dedo.mov < 6; dedo = null; if (!toque) return;
    const r = el.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), cam); ray.far = Infinity;
    const p = alTocar(ray); // devuelve un punto si lo tocado es suelo
    if (p) ruta = p.clone();
  };
  el.addEventListener('pointerup', suelta); el.addEventListener('pointercancel', suelta);

  return {
    get activo() { return activo; },
    entrar(p, t) { activo = true; ir(p, t); },
    paso(dx, dz) { const ok = mueve(dx, dz); pisa(); return ok; },
    salir() { activo = false; ruta = null; dedo = null; teclas.clear(); },
    avanza(dt) { // devuelve true si hay que redibujar
      if (!activo) return false;
      const t = c => teclas.has(c) ? 1 : 0, g = t('ArrowLeft') - t('ArrowRight');
      if (g) { giro += g * dt * 1.8; mirar(); }
      const f = Math.min(1, t('KeyW') + t('ArrowUp')) - Math.min(1, t('KeyS') + t('ArrowDown')), l = t('KeyD') - t('KeyA');
      if (f || l) {
        const n = 2.6 * dt / Math.hypot(f, l), dx = (-Math.sin(giro) * f + Math.cos(giro) * l) * n, dz = (-Math.cos(giro) * f - Math.sin(giro) * l) * n;
        mueve(dx, dz);
        pisa(Math.min(1, dt * 14));
      } else if (ruta) {
        const dx = ruta.x - cam.position.x, dz = ruta.z - cam.position.z, D = Math.hypot(dx, dz), v = Math.min(D, Math.max(2.6, D * 2.2) * dt);
        if (D < .05 || !mueve(dx / D * v, dz / D * v)) ruta = null;
        else {
          pisa(Math.min(1, dt * 14));
          if (D - Math.hypot(ruta.x - cam.position.x, ruta.z - cam.position.z) < v * .1) ruta = null; // atascado contra algo
        }
      } else if (Math.abs(altura(cam.position.x, cam.position.z, pies).y - pies) > .004) pisa(Math.min(1, dt * 14));
      const s = sucio; sucio = false; return s;
    },
  };
}
