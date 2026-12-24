#!/usr/bin/env bash
# Uso: bun install && ./build.sh
set -euo pipefail; cd "$(dirname "$0")"
bunx esbuild src/main.js --bundle --minify --format=iife --loader:.webp=dataurl --loader:.gz=binary --outfile=.bundle.js --log-level=warning
bun -e '
const fs=require("fs");const p=fs.readFileSync("src/page.html","utf8"),j=fs.readFileSync(".bundle.js","utf8").replace(/<\/script/gi,"<\\/script");
const mk=(size,glb)=>p.replace("/*SIZE*/",()=>size).replace("<!--GLB-->",()=>glb).replace("/*JS*/",()=>j);
fs.writeFileSync("baetulo.html",mk("#app{height:100vh;height:100dvh}","<button id=\"glb\">Descargar GLB para Blender</button>"));
// fuentes.html: las imágenes y las letras van dentro, y cada lugar y cada fuente del mapa ha de tener su ficha
const b64=f=>fs.readFileSync(f).toString("base64"),P=JSON.parse(fs.readFileSync("data/plan.json","utf8"));
const F=fs.readFileSync("src/fuentes.html","utf8").replace(/{{img:([\w-]+)}}/g,(_,n)=>"data:image/webp;base64,"+b64(`docs/fuentes/${n}.webp`))
  .replace(/{{fuente:([\w-]+)}}/g,(_,n)=>"data:font/woff2;base64,"+b64(`node_modules/@fontsource/${n.split("-latin")[0]}/files/${n}.woff2`));
const ids=new Set([...F.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]));
const faltan=[...Object.keys(P.fuentes).map(k=>"fuente-"+k),...Object.keys(P.sitios).map(k=>"lugar-"+k),...[...F.matchAll(/href="#([^"]+)"/g)].map(m=>m[1])].filter(k=>!ids.has(k));
if(faltan.length)throw Error("Faltan en src/fuentes.html: "+faltan.join(", "));
fs.writeFileSync("fuentes.html",F);
'
rm .bundle.js; ls -la baetulo.html fuentes.html
