#!/usr/bin/env bash
# Uso: bun install && ./build.sh
set -euo pipefail; cd "$(dirname "$0")"
bunx esbuild src/main.js --bundle --minify --format=iife --loader:.webp=dataurl --loader:.gz=binary --outfile=.bundle.js --log-level=warning
bun -e '
const fs=require("fs");const p=fs.readFileSync("src/page.html","utf8"),j=fs.readFileSync(".bundle.js","utf8").replace(/<\/script/gi,"<\\/script");
const mk=(size,glb)=>p.replace("/*SIZE*/",()=>size).replace("<!--GLB-->",()=>glb).replace("/*JS*/",()=>j);
fs.writeFileSync("baetulo.html",mk("#app{height:100vh;height:100dvh}","<button id=\"glb\">Descargar GLB para Blender</button>"));
'
rm .bundle.js; ls -la baetulo.html
