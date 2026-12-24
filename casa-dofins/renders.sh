#!/bin/bash
# Vuelve a generar todas las imágenes de renders/ (varios minutos en CPU)
cd "$(dirname "$0")"; mkdir -p renders
r(){ blender -b -t 8 casa-dofins.blend --python-exit-code 3 -P render.py -- "$@" 2>&1 | grep -E 'Error|Traceback|Saved'; }
(r 1 renders/1-atrio.png 100 72; r 3 renders/3-peristilo.png 100 48)&
(r 2 renders/2-planta-abierta.png 100 40 sintejado; r 2 renders/7-evidencia.png 100 40 sintejado,evidencia; r 4 renders/4-exterior.png 100 40; r 5 renders/5-patio-vino.png 100 48 fase2; r 6 renders/6-mosaico.png 100 56)&
wait
