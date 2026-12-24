#!/bin/bash
# Vuelve a generar las imágenes de renders/ (varios minutos en CPU)
cd "$(dirname "$0")"; mkdir -p renders
r(){ blender -b -t 6 termas.blend --python-exit-code 3 -P ../casa-dofins/render.py -- "$@" 2>&1 | grep -E 'Error|Traceback|Saved'; }
(r 1 renders/1-caldarium.png 80 128; r 3 renders/3-tepidarium.png 80 128)&
(r 5 renders/5-frigidarium.png 80 160; r 7 renders/7-palestra.png 80 40)&
(r 2 renders/2-planta-abierta.png 80 40 sintejado; r 2 renders/8-evidencia.png 80 40 sintejado,evidencia; r 6 renders/6-mosaicos.png 80 128)&
wait
