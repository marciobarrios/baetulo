#!/bin/bash
# Vuelve a generar las imágenes de renders/ (varios minutos en CPU)
cd "$(dirname "$0")"; mkdir -p renders
r(){ blender -b -t 5 casa-heura.blend --python-exit-code 3 -P ../casa-dofins/render.py -- "$@" 2>&1 | grep -E 'Error|Traceback|Saved'; }
(r 1 renders/1-atrio.png 80 96; r 8 renders/8-triclinio-7.png 80 96; r 5 renders/5-patio-vino.png 80 40 fase2)&
(r 3 renders/3-triclinio-6.png 80 96; r 6 renders/6-umbral-hiedra.png 80 96; r 4 renders/4-exterior.png 80 32)&
(r 2 renders/2-planta-abierta.png 80 32 sintejado; r 2 renders/9-evidencia.png 80 32 sintejado,evidencia; r 7 renders/7-peristilo.png 80 40)&
wait
