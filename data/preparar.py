#!/usr/bin/env python3
"""Prepara la Badalona actual y el relieve de alrededor. Solo hace falta para actualizar los datos: bun run datos

Descarga en data/.cache/ (no se publica: la licencia del Catastro solo deja difundir datos transformados) y escribe:
  data/modern.json        costa, playas, parques, plazas, calles y vías de OpenStreetMap
  data/edificios.bin.gz   volúmenes simplificados a partir del Catastro, sin referencias catastrales
  data/terrain.json       lo que rodea a la malla del ICGC, con el modelo de 5 m del IGN. La malla del ICGC no cambia
Coordenadas: las de la ciudad (ver README). No necesita nada más que Python.
"""
import gzip, json, math, re, struct, sys, urllib.parse, urllib.request, zipfile
from pathlib import Path

AQUI = Path(__file__).parent
CACHE = AQUI / '.cache'
O = json.loads((AQUI / 'plan.json').read_text())['origen']
G = math.radians(O['giro_grados'])
U, V0, V1, PASO = 704, -1200, 336, 8          # zona: u de -U a U, v de V0 a V1; malla de 8 m
ICGC = (-336, -400, 336, 336)                 # zona que ya venía del ICGC
LAT, LON = (41.4380, 41.4605), (2.2350, 2.2635)
ANCHO = {'motorway': 11, 'motorway_link': 6, 'primary': 13, 'secondary': 10, 'tertiary': 9, 'primary_link': 6, 'secondary_link': 6,
         'unclassified': 7, 'residential': 6, 'living_street': 5, 'pedestrian': 6}
DESTACA = ['Museu de Badalona', 'Parròquia de Santa Maria']


def uv(e, n):
    e, n = e - O['E'], n - O['N']
    return e * math.cos(G) + n * math.sin(G), -e * math.sin(G) + n * math.cos(G)


def utm(lat, lon):  # ETRS89 / UTM 31N, series de Krüger
    a, f, k0 = 6378137.0, 1 / 298.257222101, .9996
    n = f / (2 - f); la, lo = math.radians(lat), math.radians(lon - 3)
    b = a / (1 + n) * (1 + n * n / 4 + n**4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n**3 / 16, 13 * n * n / 48 - 3 * n**3 / 5, 61 * n**3 / 240]
    c = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(la)) - c * math.atanh(c * math.sin(la)))
    xi, et = math.atan2(t, math.cos(lo)), math.atanh(math.sin(lo) / math.sqrt(1 + t * t))
    s = lambda g, h, x, y: sum(al[j] * g(2 * (j + 1) * x) * h(2 * (j + 1) * y) for j in range(3))
    return 500000 + k0 * b * (et + s(math.cos, math.sinh, xi, et)), k0 * b * (xi + s(math.sin, math.cosh, xi, et))


ciudad = lambda lat, lon: uv(*utm(lat, lon))


def inversa(u, v):  # de la ciudad a latitud y longitud, por aproximaciones
    la, lo, d = 41.449, 2.249, 1e-4
    for _ in range(4):
        a, b, c = ciudad(la, lo), ciudad(la + d, lo), ciudad(la, lo + d)
        m = (b[0] - a[0]) / d, (c[0] - a[0]) / d, (b[1] - a[1]) / d, (c[1] - a[1]) / d
        det, ru, rv = m[0] * m[3] - m[1] * m[2], u - a[0], v - a[1]
        la += (ru * m[3] - m[1] * rv) / det; lo += (m[0] * rv - m[2] * ru) / det
    return la, lo


def baja(nombre, url, datos=None):
    p = CACHE / nombre
    if not p.exists():
        print('descargando', nombre)
        r = urllib.request.Request(url, datos, {'User-Agent': 'preparar-datos/1.0'})
        b = urllib.request.urlopen(r, timeout=180).read()
        CACHE.mkdir(exist_ok=True); p.write_bytes(b)
    return p


# ---- OpenStreetMap ----------------------------------------------------
def osm():
    q = f'''[out:json][timeout:120][bbox:{LAT[0]},{LON[0]},{LAT[1]},{LON[1]}];
(way["highway"~"^({'|'.join(ANCHO)})$"];way["railway"="rail"];way["natural"="coastline"];relation["natural"="beach"];way["natural"="beach"];
way["leisure"="park"];relation["leisure"="park"];way["place"="square"];way["man_made"="pier"];way["building"]["name"];);out geom;'''
    p = baja('osm.json', 'https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': q}).encode())
    return json.loads(p.read_text())['elements']


r1 = lambda ps: [[round(a, 1), round(b, 1)] for a, b in ps]
linea = lambda x: [ciudad(p['lat'], p['lon']) for p in x.get('geometry', [])]


def anillos(x):  # contornos exteriores; los de una relación pueden venir partidos en varias vías
    if x['type'] == 'way': return [linea(x)]
    t = [linea(m) for m in x['members'] if m.get('role') == 'outer' and m.get('geometry')]
    out = []
    while t:
        r = t.pop(0)
        while math.dist(r[0], r[-1]) > .5:
            k = next((i for i, s in enumerate(t) if min(math.dist(r[-1], s[0]), math.dist(r[-1], s[-1])) < .5), None)
            if k is None: break
            s = t.pop(k); r += (s if math.dist(r[-1], s[0]) < .5 else s[::-1])[1:]
        out.append(r)
    return out


def simplifica(ps, tol):
    if len(ps) < 3: return ps
    (ax, ay), (bx, by) = ps[0], ps[-1]; L = math.hypot(bx - ax, by - ay)
    d = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L if L > 1e-6 else math.hypot(x - ax, y - ay) for x, y in ps[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    return [ps[0], ps[-1]] if d[i] < tol else simplifica(ps[:i + 2], tol)[:-1] + simplifica(ps[i + 1:], tol)


def dentro(p, r):
    c = False
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax: c = not c
    return c


cerca = lambda ps, m=20: any(abs(a) < U + m and V0 - 200 < b < V1 + m for a, b in ps)


def moderna(E):
    tag = lambda k, v=None: [x for x in E if k in x.get('tags', {}) and (v is None or x['tags'][k] == v)]
    costa = sorted((p for x in tag('natural', 'coastline') for p in linea(x) if abs(p[0]) < U + 150), key=lambda p: p[0])
    limpia = lambda ls, tol: [r1(simplifica(l, tol)) for l in ls if len(l) > 1 and cerca(l)]
    zona = lambda k, v, tol=.5: limpia([a for x in tag(k, v) for a in anillos(x)], tol)
    calles = []
    for x in tag('highway'):
        t, l = x['tags'], linea(x)
        if t['highway'] not in ANCHO or t.get('tunnel') == 'yes' or t.get('area') == 'yes' or not cerca(l): continue
        calles.append([ANCHO[t['highway']], t.get('name', ''), r1(simplifica(l, .3))])
    sal = {'costa': r1(simplifica(costa, .5)), 'playas': zona('natural', 'beach'), 'parques': zona('leisure', 'park'),
           'plazas': limpia([l for x in tag('place', 'square') for l in anillos(x) if math.dist(l[0], l[-1]) < .5], .3),
           'calles': calles, 'tren': limpia([linea(x) for x in tag('railway', 'rail') if x['tags'].get('tunnel') != 'yes'], .3),
           'muelle': limpia([linea(x) for x in tag('man_made', 'pier') if x['tags'].get('area') != 'yes'], .3)}
    destaca = [next(a for x in tag('building') if x['tags'].get('name') == n for a in anillos(x)) for n in DESTACA]
    return sal, destaca


# ---- Catastro ---------------------------------------------------------
def edificios(destaca):
    p = baja('catastro.zip', 'https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/08/08015-BADALONA/A.ES.SDGC.BU.08015.zip')
    z = zipfile.ZipFile(p); gml = z.read(next(n for n in z.namelist() if n.endswith('buildingpart.gml'))).decode()
    plantas, marca, nrec, largo, pts = [], [], [], [], []
    for f in gml.split('<gml:featureMember>')[1:]:
        h = re.search(r'numberOfFloorsAboveGround>(\d+)<', f); h = int(h[1]) if h else 0
        if not h: continue
        rec = []
        for r in re.findall(r'<gml:posList[^>]*>([^<]+)<', f):  # el primero es el exterior; los demás, patios
            c = list(map(float, r.split())); q = [uv(*c[i:i + 2]) for i in range(0, len(c) - 2, 2)]
            if len(q) < 3: continue
            k = max(range(len(q)), key=lambda i: math.dist(q[0], q[i]))
            q = simplifica(q[:k + 1], .25)[:-1] + simplifica(q[k:] + q[:1], .25)[:-1]
            area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
            if len(q) < 3 or area < (8 if not rec else 4):
                if not rec: break
                continue
            rec.append(q)
        if not rec: continue
        c = [sum(p[i] for p in rec[0]) / len(rec[0]) for i in (0, 1)]
        if not (all(abs(a) < U - 2 and V0 < b < V1 - 2 for a, b in rec[0])): continue
        plantas.append(min(h, 255)); nrec.append(len(rec)); marca.append(next((i + 1 for i, d in enumerate(destaca) if dentro(c, d)), 0))
        for q in rec:
            largo.append(len(q)); x0 = y0 = 0
            for a, b in q:  # en decímetros, cada punto respecto al anterior: así comprime mejor
                x, y = round(a * 10), round(b * 10); pts += [x - x0, y - y0]; x0, y0 = x, y
    n, m = len(plantas), len(largo)
    b = struct.pack('<2I', n, m) + struct.pack(f'<{len(pts)}h', *pts) + struct.pack(f'<{m}H', *largo) + bytes(plantas) + bytes(marca) + bytes(nrec)
    (AQUI / 'edificios.bin.gz').write_bytes(gzip.compress(b, 9, mtime=0))
    print(n, 'edificios,', len(pts) // 2, 'vértices,', sum(map(bool, marca)), 'destacados')


# ---- relieve ----------------------------------------------------------
def relieve():
    q = urllib.parse.urlencode({'SERVICE': 'WCS', 'VERSION': '2.0.1', 'REQUEST': 'GetCoverage', 'COVERAGEID': 'Elevacion4258_5', 'FORMAT': 'application/asc'})
    p = baja('mdt.asc', f'https://servicios.idee.es/wcs-inspire/mdt?{q}&SUBSET=lat({LAT[0]},{LAT[1]})&SUBSET=long({LON[0]},{LON[1]})')
    L = p.read_text(errors='ignore').replace('\r', '').split('\n')
    i = next(k for k, l in enumerate(L) if l.startswith('ncols'))
    h = dict((l.split()[0], float(l.split()[1])) for l in L[i:i + 5]); nr = int(h['nrows'])
    i = next(k for k in range(i + 5, len(L)) if re.match(r'\s*-?\d', L[k])); Z = [list(map(float, L[i + k].split())) for k in range(nr)]

    def ign(u, v):
        la, lo = inversa(u, v); x = (lo - h['xllcorner']) / h['cellsize'] - .5; y = nr - 1 - ((la - h['yllcorner']) / h['cellsize'] - .5)
        i, j = int(x), int(y); f, g = x - i, y - j
        return (Z[j][i] * (1 - f) + Z[j][i + 1] * f) * (1 - g) + (Z[j + 1][i] * (1 - f) + Z[j + 1][i + 1] * f) * g

    T = json.loads((AQUI / 'terrain.json').read_text())
    icgc = lambda u, v: T['z'][round((v - T['v0']) / PASO) * T['nu'] + round((u - T['u0']) / PASO)]
    suave = lambda u, v: sum(ign(u + a, v + b) for a in (-6, 0, 6) for b in (-6, 0, 6)) / 9  # el del IGN viene a saltos de 1 m en el llano
    z = []
    for v in range(V0, V1 + 1, PASO):
        for u in range(-U, U + 1, PASO):
            a, b = min(ICGC[2], max(ICGC[0], u)), min(ICGC[3], max(ICGC[1], v)); d = math.hypot(u - a, v - b)
            z.append(icgc(u, v) if d == 0 else round(max(0, suave(u, v) + (icgc(a, b) - suave(a, b)) * max(0, 1 - d / 64)), 1))
    sal = {'nota': 'Alturas en metros, malla de 8 m. Centro: ICGC. Alrededor: MDT05 del IGN.', 'u0': -U, 'v0': V0, 'step': PASO,
           'nu': 2 * U // PASO + 1, 'nv': (V1 - V0) // PASO + 1, 'z': z}
    (AQUI / 'terrain.json').write_text(json.dumps(sal, separators=(',', ':')))
    print('relieve', sal['nu'], 'x', sal['nv'])


if __name__ == '__main__':
    M, destaca = moderna(osm())
    (AQUI / 'modern.json').write_text(json.dumps(M, ensure_ascii=False, separators=(',', ':')))
    print({k: len(v) for k, v in M.items()})
    edificios(destaca); relieve()
