# Baetulo

Reconstrucción en 3D de Baetulo, la Badalona romana: la ciudad en volúmenes, para verla en el navegador, y tres edificios en detalle en los que se puede entrar a pie: la Casa dels Dofins, la Casa de l'Heura y las termas.

![Atrio de la Casa dels Dofins en la página](docs/web-atrio.png)

![Atrio de la Casa de l'Heura en la página](docs/web-heura.png)

![Caldarium de las termas en la página](docs/web-termas.png)

Con **Compara**, una cortina separa Baetulo de la Badalona actual, vistas desde el mismo punto. También se marcan la costa romana y la playa de hoy.

![Baetulo y la Badalona actual, con las dos líneas de costa](docs/web-comparar.png)

Cada elemento está marcado como **excavado**, **deducido** o **inventado**. En la página se ve con el botón «Evidència» o al tocar cualquier cosa.

## Ver la página

**<https://marciobarrios.github.io/baetulo/>** (unos 19 MB). Se publica sola con cada cambio en `main`. Está en catalán; en castellano, con el botón del panel o en <https://marciobarrios.github.io/baetulo/?lang=es>.

Para generarla en local:

```sh
bun install
bun run build     # genera baetulo.html
```

`baetulo.html` es un único archivo, sin servidor ni conexión: basta con abrirlo. El mismo comando genera `fuentes.html` y `fuentes-es.html`, la página que explica de dónde sale cada dato, en catalán y en castellano. Se enlazan entre sí, así que déjalas en la misma carpeta.

Dentro de los edificios: arrastrar para mirar, tocar el suelo o usar WASD o las flechas para andar, `Esc` para volver a la ciudad. Las paredes, las columnas y los muebles cierran el paso.

## Qué hay

| Ruta | Contenido |
|---|---|
| `data/` | Plano de la ciudad con sus fuentes (`plan.json`), relieve, calles y costa actuales, y edificios actuales |
| `data/preparar.py` | Descarga y prepara los datos de la Badalona actual |
| `src/fuentes.html`, `src/fuentes-es.html` | Página de fuentes, en catalán y en castellano, con el estilo común en `src/fuentes.css`: qué está excavado, qué se deduce y qué es inventado, con las referencias. Cada lugar y cada fuente de `plan.json` ha de tener su ficha en las dos (`lugar-…`, `fuente-…`); si falta alguna, `build.sh` falla |
| `src/idioma.js`, `src/objetos-ca.json` | Los dos idiomas del mapa y los nombres de los objetos en catalán |
| `docs/fuentes/` | Imágenes de esa página |
| `src/main.js` | La ciudad: geometría, escena e interfaz |
| `src/hoy.js` | La Badalona actual y las dos líneas de costa |
| `src/edificio.js`, `src/paseo.js` | Carga de los edificios y paseo en primera persona |
| `web/` | Los edificios preparados para la página. La genera Blender; no se edita a mano |
| `casa-dofins/casa.py` | Modelo paramétrico de la casa. Genera `casa-dofins.blend` |
| `casa-dofins/pavimentos.py` | Dibuja los mosaicos y las paredes pintadas |
| `casa-heura/heura.py`, `casa-heura/mosaicos.py` | Lo mismo para la Casa de l'Heura |
| `termas/termas.py`, `termas/mosaicos.py` | Lo mismo para las termas |
| `comun/piezas.py`, `comun/dibujo.py` | Materiales, tejados y teselas que comparten los edificios |
| `comun/superficies.py`, `comun/muebles.py` | Paredes con huecos, piscinas, columnas, muebles, ánforas y plantas |
| `comun/exportar_web.py` | Funde la geometría, calcula la luz con Cycles y escribe `web/` |
| `casa-dofins/renders.sh`, `casa-heura/renders.sh`, `termas/renders.sh` | Vuelven a hacer las imágenes de `renders/` |

## Idiomas

El catalán es el idioma por defecto. Todo texto que se vea en la página va en los dos:

- En `src/page.html`, `{{català|castellano}}`; los `aria-label` llevan el castellano en `data-es`.
- En el JavaScript, `tr('català','castellano')` o `{ca, es}`.
- En `data/plan.json`, `{"ca": …, "es": …}`, o un texto suelto si es igual en los dos.
- Los nombres de los objetos salen de Blender en castellano y se traducen con `src/objetos-ca.json`. Si falta alguno, `build.sh` falla.

## Cambiar los edificios

Hace falta Blender 5.2. Los cambios se hacen en `casa.py`, `heura.py` y `termas.py`: los `.blend` se sobrescriben cada vez.

```sh
bun run casa      # modelo + luz, unos minutos de CPU
bun run heura     # igual, para la Casa de l'Heura
bun run termas    # igual, para las termas
bun run build
```

Para retocar solo el tono de la luz, sin recalcularla: `blender -b casa-dofins.blend -P ../comun/exportar_web.py -- 3072 160 tono`, dentro de `casa-dofins/` (o con `casa-heura.blend`, dentro de `casa-heura/`), o `blender -b termas.blend -P ../comun/exportar_web.py -- 2048 384 tono`, dentro de `termas/`.

## Actualizar la Badalona actual

```sh
bun run datos     # solo necesita Python; descarga unos 14 MB
bun run build
```

Las descargas se guardan en `data/.cache/`, fuera del repositorio: el Catastro no permite redistribuir sus datos originales, solo productos transformados. Para volver a descargarlas, borra esa carpeta. El centro del relieve, que viene del ICGC, no cambia.

La costa romana se cambia a mano en `data/plan.json` (`costa`): es una lista de puntos `[u, v]` y un margen en metros.

## Coordenadas

Metros. `u` va paralela a la costa, positiva hacia el noreste; `v`, hacia la montaña. El origen es el centro del recinto que se proponía en 1994: EPSG:25831, E 437019,5, N 4589313,4, giro de 33° y un error estimado de 5 m. En Three.js, `x = u`, `y` es la altura y `z = -v`.

El límite de la ciudad, las calles, la muralla, el foro y la costa siguen la tesis de Clara Forn, [«Baetulo de l'origen a la fi»](https://www.tdx.cat/handle/10803/692830) (UAB, 2024). Están medidos sobre sus planos, con un error de unos 3 m en las calles; la costa lleva un margen de ±50 m. El teatro es del siglo II, posterior al resto de lo que se ve.

Entre la Via Augusta y la playa el suelo romano está rebajado respecto al actual, porque las cotas de las excavaciones quedan entre 3 y 5 m más abajo. La capa romana puede estar unos 6 m al oeste de los edificios actuales: es lo que sale al compararla con 12 parcelas del Catastro, y no se ha corregido.

La casa se lee en píxeles de la planta publicada (22,9 px = 1 m). En la ciudad está centrada en su manzana, con el atrio a la altura de la calle de la entrada: es un ajuste, no una cota medida.

La Casa de l'Heura se lee en metros desde su esquina sur, a partir de la planta publicada (40,3 px = 1 m, unos 10 cm de error). La altura del atrio respecto a la calle también es un ajuste.

Las termas se leen en metros desde el cardo de la entrada, con el suelo de las salas de baño a 0. No hemos encontrado una planta con medidas: el reparto de las salas sale del panel del museo y las dimensiones, del plano de la ciudad, con un error de ±1 m.

## Qué es y qué no es

Es una interpretación divulgativa hecha con datos públicos. No es un trabajo arqueológico ni está relacionada con el Museu de Badalona. Los alzados, tejados, muebles y jardines son hipotéticos o inventados, y así están marcados. Si ves un error o conoces una fuente mejor, abre una *issue*.

## Licencias

| Qué | Licencia |
|---|---|
| Código (`src/`, `*.py`, `*.sh`) | [MIT](LICENSE) |
| Modelos de las casas y las termas, texturas propias, imágenes y `web/` | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt), porque incluyen los mosaicos |
| `data/plan.json` | CC BY-SA 4.0; las fuentes están en el propio archivo |
| `data/terrain.json` | Centro derivado del modelo de elevaciones del ICGC; alrededores, obra derivada de MDT05, CC BY 4.0, scne.es. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es) |
| `data/edificios.bin.gz` | Elaboración propia a partir de datos de la [Dirección General del Catastro](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf): contornos simplificados y número de plantas |
| Letras de `fuentes.html` | [Alegreya y Alegreya Sans](https://github.com/huertatipografica/Alegreya-Sans), de Huerta Tipográfica, SIL OFL 1.1 |
| `data/modern.json` | © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) |
| Texturas de Poly Haven | CC0 |

Los mosaicos de la Casa dels Dofins derivan de fotos de Enric en Wikimedia Commons (CC BY-SA 4.0). Los enlaces, los cambios y el resto de sus fuentes están en [casa-dofins/CREDITOS.md](casa-dofins/CREDITOS.md); los de la Casa de l'Heura, en [casa-heura/CREDITOS.md](casa-heura/CREDITOS.md), y los de las termas, en [termas/CREDITOS.md](termas/CREDITOS.md). Al reutilizar el modelo o las imágenes, cita este proyecto y a Enric.
