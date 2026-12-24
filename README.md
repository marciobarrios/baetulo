# Baetulo

Reconstrucción en 3D de Baetulo, la Badalona romana: la ciudad en volúmenes, para verla en el navegador, y dos edificios en detalle en los que se puede entrar a pie: la Casa dels Dofins y las termas.

![Atrio de la Casa dels Dofins en la página](docs/web-atrio.png)

![Caldarium de las termas en la página](docs/web-termas.png)

Cada elemento está marcado como **excavado**, **deducido** o **inventado**. En la página se ve con el botón «Evidencia» o al tocar cualquier cosa.

## Ver la página

**<https://marciobarrios.github.io/baetulo/>** (unos 12 MB). Se publica sola con cada cambio en `main`.

Para generarla en local:

```sh
bun install
bun run build     # genera baetulo.html
```

`baetulo.html` es un único archivo, sin servidor ni conexión: basta con abrirlo.

Dentro de los edificios: arrastrar para mirar, tocar el suelo o usar WASD o las flechas para andar, `Esc` para volver a la ciudad. Las paredes, las columnas y los muebles cierran el paso.

## Qué hay

| Ruta | Contenido |
|---|---|
| `data/` | Plano de la ciudad con sus fuentes (`plan.json`), relieve del ICGC y calles actuales de OpenStreetMap |
| `src/main.js` | La ciudad: geometría, escena e interfaz |
| `src/edificio.js`, `src/paseo.js` | Carga de los edificios y paseo en primera persona |
| `web/` | Los edificios preparados para la página. La genera Blender; no se edita a mano |
| `casa-dofins/casa.py` | Modelo paramétrico de la casa. Genera `casa-dofins.blend` |
| `casa-dofins/pavimentos.py` | Dibuja los mosaicos y las paredes pintadas |
| `termas/termas.py`, `termas/mosaicos.py` | Lo mismo para las termas |
| `comun/piezas.py`, `comun/dibujo.py` | Materiales, tejados, molduras y teselas que comparten los dos edificios |
| `comun/exportar_web.py` | Funde la geometría, calcula la luz con Cycles y escribe `web/` |
| `casa-dofins/renders.sh`, `termas/renders.sh` | Vuelven a hacer las imágenes de `renders/` |

## Cambiar los edificios

Hace falta Blender 5.2. Los cambios se hacen en `casa.py` y `termas.py`: los `.blend` se sobrescriben cada vez.

```sh
bun run casa      # modelo + luz, unos minutos de CPU
bun run termas    # igual, para las termas
bun run build
```

Para retocar solo el tono de la luz, sin recalcularla: `blender -b casa-dofins.blend -P ../comun/exportar_web.py -- 3072 160 tono`, dentro de `casa-dofins/`, o `blender -b termas.blend -P ../comun/exportar_web.py -- 2048 384 tono`, dentro de `termas/`.

## Coordenadas

Metros. `u` va paralela a la costa, positiva hacia el noreste; `v`, hacia la montaña. El origen es el centro del recinto: EPSG:25831, E 437019,5, N 4589313,4, giro de 33° y un error estimado de 5 m. En Three.js, `x = u`, `y` es la altura y `z = -v`.

La casa se lee en píxeles de la planta publicada (22,9 px = 1 m). En la ciudad está centrada en su manzana, con el atrio a la altura de la calle de la entrada: es un ajuste, no una cota medida.

Las termas se leen en metros desde el cardo de la entrada, con el suelo de las salas de baño a 0. No hemos encontrado una planta con medidas: el reparto de las salas sale del panel del museo y las dimensiones, del plano de la ciudad, con un error de ±1 m.

## Qué es y qué no es

Es una interpretación divulgativa hecha con datos públicos. No es un trabajo arqueológico ni está relacionada con el Museu de Badalona. Los alzados, tejados, muebles y jardines son hipotéticos o inventados, y así están marcados. Si ves un error o conoces una fuente mejor, abre una *issue*.

## Licencias

| Qué | Licencia |
|---|---|
| Código (`src/`, `*.py`, `*.sh`) | [MIT](LICENSE) |
| Modelos de la casa y las termas, texturas propias, imágenes y `web/` | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt), porque incluyen los mosaicos |
| `data/plan.json` | CC BY-SA 4.0; las fuentes están en el propio archivo |
| `data/terrain.json` | Derivado del modelo de elevaciones del ICGC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es) |
| `data/modern.json` | © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) |
| Texturas de Poly Haven | CC0 |

Los mosaicos de la casa derivan de fotos de Enric en Wikimedia Commons (CC BY-SA 4.0). Los enlaces, los cambios y el resto de fuentes de la casa están en [casa-dofins/CREDITOS.md](casa-dofins/CREDITOS.md); los de las termas, en [termas/CREDITOS.md](termas/CREDITOS.md). Al reutilizar el modelo o las imágenes, cita este proyecto y a Enric.
