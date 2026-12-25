// Los dos idiomas de la página: catalán, el de por defecto, y castellano (?lang=es)
import OBJETOS from './objetos-ca.json';

export const idioma = () => document.documentElement.lang === 'es' ? 'es' : 'ca';
export const t = (ca, es) => idioma() === 'es' ? es : ca;
export const tx = v => typeof v === 'string' ? v : v[idioma()]; // textos de plan.json: iguales en los dos idiomas o {ca, es}

// Los nombres de los objetos vienen de Blender en castellano y se traducen por trozos: «Atrio, lado este · zócalo».
// Devuelve null si falta algún trozo; build.sh comprueba que no falte ninguno.
export function enCatalan(nombre) {
  let ok = true;
  const trozo = s => {
    if (OBJETOS[s]) return OBJETOS[s];
    if (/^[Hh]ab\. [\d-]+$/.test(s)) return s;
    const [, a, b] = s.match(/^(Pares|Tablazón|Tejas|Caballete|Pintura) (.+)$/) ?? [];
    if (a) return OBJETOS[a] + ' ' + trozo(b);
    ok = false; return s;
  };
  const r = nombre.split(/( · |, )/).map((s, i) => i % 2 ? s : trozo(s)).join('');
  return ok ? r : null;
}
export const objeto = nombre => t(enCatalan(nombre) ?? nombre, nombre);
