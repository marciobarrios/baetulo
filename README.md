# Baetulo

Reconstrucción en 3D de Baetulo, la Badalona romana: la ciudad en volúmenes, para verla en el navegador, y la Casa dels Dofins en detalle, en la que se puede entrar a pie.

![Atrio de la Casa dels Dofins en la página](docs/web-atrio.png)

Cada elemento está marcado como **excavado**, **deducido** o **inventado**. En la página se ve con el botón «Evidencia» o al tocar cualquier cosa.

## Ver la página

**<https://marciobarrios.github.io/baetulo/>** (unos 9 MB). Se publica sola con cada cambio en `main`.

Para generarla en local:

```sh
bun install
bun run build     # genera baetulo.html
```

`baetulo.html` es un único archivo, sin servidor ni conexión: basta con abrirlo.

Dentro de la casa: arrastrar para mirar, tocar el suelo o usar WASD o las flechas para andar, `Esc` para volver a la ciudad. Las paredes, las columnas y los muebles cierran el paso.

## Qué hay

| Ruta | Contenido |
|---|---|
| `data/` | Plano de la ciudad con sus fuentes (`plan.json`), relieve del ICGC y calles actuales de OpenStreetMap |
| `src/main.js` | La ciudad: geometría, escena e interfaz |
| `src/casa.js`, `src/paseo.js` | Carga de la casa y paseo en primera persona |
| `web/` | La casa preparada para la página. La genera Blender; no se edita a mano |
| `casa-dofins/casa.py` | Modelo paramétrico de la casa. Genera `casa-dofins.blend` |
| `casa-dofins/pavimentos.py` | Dibuja los mosaicos y las paredes pintadas |
| `casa-dofins/exportar_web.py` | Funde la geometría, calcula la luz con Cycles y escribe `web/` |
| `casa-dofins/renders.sh` | Vuelve a hacer las imágenes de `renders/` |

## Cambiar la casa

Hace falta Blender 5.2. Los cambios se hacen en `casa.py`: el `.blend` se sobrescribe cada vez.

```sh
bun run casa      # modelo + luz, unos minutos de CPU
bun run build
```

Para retocar solo el tono de la luz, sin recalcularla: `blender -b casa-dofins.blend -P exportar_web.py -- 3072 160 tono`, dentro de `casa-dofins/`.

## Coordenadas

Metros. `u` va paralela a la costa, positiva hacia el noreste; `v`, hacia la montaña. El origen es el centro del recinto: EPSG:25831, E 437019,5, N 4589313,4, giro de 33° y un error estimado de 5 m. En Three.js, `x = u`, `y` es la altura y `z = -v`.

La casa se lee en píxeles de la planta publicada (22,9 px = 1 m). En la ciudad está centrada en su manzana, con el atrio a la altura de la calle de la entrada: es un ajuste, no una cota medida.

## Qué es y qué no es

Es una interpretación divulgativa hecha con datos públicos. No es un trabajo arqueológico ni está relacionada con el Museu de Badalona. Los alzados, tejados, muebles y jardines son hipotéticos o inventados, y así están marcados. Si ves un error o conoces una fuente mejor, abre una *issue*.

## Licencias

| Qué | Licencia |
|---|---|
| Código (`src/`, `*.py`, `*.sh`) | [MIT](LICENSE) |
| Modelo de la casa, texturas propias, imágenes y `web/` | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt), porque incluyen los mosaicos |
| `data/plan.json` | CC BY-SA 4.0; las fuentes están en el propio archivo |
| `data/terrain.json` | Derivado del modelo de elevaciones del ICGC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es) |
| `data/modern.json` | © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) |
| Texturas de Poly Haven | CC0 |

Los mosaicos derivan de fotos de Enric en Wikimedia Commons (CC BY-SA 4.0). Los enlaces, los cambios y el resto de fuentes de la casa están en [casa-dofins/CREDITOS.md](casa-dofins/CREDITOS.md). Al reutilizar el modelo o las imágenes, cita este proyecto y a Enric.
