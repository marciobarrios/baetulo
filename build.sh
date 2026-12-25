#!/usr/bin/env bash
# Uso: bun install && ./build.sh
set -euo pipefail; cd "$(dirname "$0")"
bunx esbuild src/main.js --bundle --minify --format=iife --loader:.webp=dataurl --loader:.gz=binary --outfile=.bundle.js --log-level=warning
bun -e '
const fs=require("fs"),{enCatalan}=require("./src/idioma.js");
// {{català|castellano}} en page.html: van los dos y el CSS esconde el que no toca
const p=fs.readFileSync("src/page.html","utf8").replace(/{{([^|{}]+)\|([^|{}]+)}}/g,(_,ca,es)=>`<span class="ca">${ca}</span><span class="es">${es}</span>`),j=fs.readFileSync(".bundle.js","utf8").replace(/<\/script/gi,"<\\/script");
const mk=(size,glb)=>p.replace("/*SIZE*/",()=>size).replace("<!--GLB-->",()=>glb).replace("/*JS*/",()=>j);
fs.writeFileSync("baetulo.html",mk("#app{height:100vh;height:100dvh}","<button id=\"glb\"><span class=\"ca\">Descarrega el GLB per a Blender</span><span class=\"es\">Descargar GLB para Blender</span></button>"));
const sin=["casa","heura","termas"].flatMap(n=>JSON.parse(fs.readFileSync(`web/${n}.json`,"utf8")).objetos.map(o=>o[0])).filter(n=>!enCatalan(n));
if(sin.length)throw Error("Faltan en src/objetos-ca.json: "+[...new Set(sin)].join(" / "));
// fuentes.html (catalán) y fuentes-es.html: las imágenes y las letras van dentro, y cada lugar y cada fuente del mapa ha de tener su ficha en las dos
const b64=f=>fs.readFileSync(f).toString("base64"),P=JSON.parse(fs.readFileSync("data/plan.json","utf8")),css=fs.readFileSync("src/fuentes.css","utf8"),todos={};
for(const f of ["fuentes.html","fuentes-es.html"]){
  const F=fs.readFileSync("src/"+f,"utf8").replace("/*CSS*/",()=>css).replace(/{{img:([\w-]+)}}/g,(_,n)=>"data:image/webp;base64,"+b64(`docs/fuentes/${n}.webp`))
    .replace(/{{fuente:([\w-]+)}}/g,(_,n)=>"data:font/woff2;base64,"+b64(`node_modules/@fontsource/${n.split("-latin")[0]}/files/${n}.woff2`));
  const ids=todos[f]=new Set([...F.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]));
  const faltan=[...Object.keys(P.fuentes).map(k=>"fuente-"+k),...Object.keys(P.sitios).map(k=>"lugar-"+k),...[...F.matchAll(/href="#([^"]+)"/g)].map(m=>m[1]),...todos["fuentes.html"]].filter(k=>!ids.has(k));
  if(faltan.length)throw Error(`Faltan en src/${f}: `+faltan.join(", "));
  fs.writeFileSync(f,F);
}
'
rm .bundle.js; ls -la baetulo.html fuentes.html fuentes-es.html
