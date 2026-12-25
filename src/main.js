import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import P from '../data/plan.json';
import {cargar,DATOS} from './edificio.js';
import {crearPaseo} from './paseo.js';
import {idioma,t as tr,tx,objeto as nombreDe} from './idioma.js';
import {crearHoy,costas,callesSobre,costaRoma,costaHoy,relieve,cinta,AVANCE} from './hoy.js';

const EV=['#d9982b','#3f8f95','#b9b4ab'];
const C={wall:'#eadfca',wall2:'#dcc9a8',ocre:'#c98f5a',roof:'#b5583a',roof2:'#a64d33',stone:'#cfc5b1',stone2:'#b9ae99',street:'#9b9284',court:'#8fa06a',pave:'#d8cfbd',water:'#6fa9b3',pine:'#4f6b3a',trunk:'#6d5138',city:'#a8a07a'};
const col=(()=>{const m={};return h=>m[h]??=new THREE.Color(h)})();
let seed=7;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
const R=(a,b)=>a+(b-a)*rnd();
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};

function H(u,v){ // el relieve actual, rebajado entre la Via Augusta y la playa romana, donde el suelo antiguo está 3-5 m más abajo, y hundido bajo el mar
  const c=costaRoma(u),a=Math.max(-176,c+80);let h=relieve(u,v);if(v>=a)return h;
  const k=Math.min(1,(a-v)/(a-c-15));h+=(2.2-h)*k;return v<c+15?h+(-4-h)*smooth(c+15,c-13,v):h;
}
const dentroDe=(u,v)=>{let k=false;const l=P.limite;for(let i=0,j=l.length-1;i<l.length;j=i++){const[a,b]=l[i],[c,d]=l[j];if((b>v)!==(d>v)&&u<(c-a)*(v-b)/(d-b)+a)k=!k}return k};
const range=(u0,v0,u1,v1)=>{let lo=1e9,hi=-1e9,s=0,n=0;for(let i=0;i<=4;i++)for(let j=0;j<=4;j++){const h=H(u0+(u1-u0)*i/4,v0+(v1-v0)*j/4);lo=Math.min(lo,h);hi=Math.max(hi,h);s+=h;n++}return{lo,hi,m:s/n}};

// ---- geometry buckets -------------------------------------------------
const B={};let cur;
function on(layer,site,e){const k=layer;cur=B[k]??={pos:[],nat:[],ev:[],id:[]};cur.site=site;cur.e=e??P.sitios[site].e}
function tri(a,b,c,h){for(const p of[a,b,c])cur.pos.push(p[0],p[2],-p[1]);const n=col(h),e=col(EV[cur.e]);
  const ux=b[0]-a[0],uy=b[2]-a[2],uz=-(b[1]-a[1]),wx=c[0]-a[0],wy=c[2]-a[2],wz=-(c[1]-a[1]);
  const nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx,k=.86+.14*Math.abs(ny)/(Math.hypot(nx,ny,nz)||1);
  for(let i=0;i<3;i++){cur.nat.push(n.r,n.g,n.b);cur.ev.push(e.r*k,e.g*k,e.b*k)}cur.id.push(cur.site)}
const quad=(a,b,c,d,h)=>{tri(a,b,c,h);tri(a,c,d,h)};
function box(u0,v0,u1,v1,z0,z1,h,top=h){
  quad([u0,v0,z0],[u1,v0,z0],[u1,v0,z1],[u0,v0,z1],h);quad([u1,v0,z0],[u1,v1,z0],[u1,v1,z1],[u1,v0,z1],h);
  quad([u1,v1,z0],[u0,v1,z0],[u0,v1,z1],[u1,v1,z1],h);quad([u0,v1,z0],[u0,v0,z0],[u0,v0,z1],[u0,v1,z1],h);
  quad([u0,v0,z1],[u1,v0,z1],[u1,v1,z1],[u0,v1,z1],top)}
function gable(u0,v0,u1,v1,z,h,r,w,along){const o=.35;
  if(along==='v'){const m=(u0+u1)/2;quad([u0-o,v0-o,z],[m,v0-o,z+h],[m,v1+o,z+h],[u0-o,v1+o,z],r);quad([m,v0-o,z+h],[u1+o,v0-o,z],[u1+o,v1+o,z],[m,v1+o,z+h],r);
    // face order so normals point up
    tri([u0,v0,z],[u1,v0,z],[m,v0,z+h],w);tri([u1,v1,z],[u0,v1,z],[m,v1,z+h],w)}
  else{const m=(v0+v1)/2;quad([u0-o,v0-o,z],[u1+o,v0-o,z],[u1+o,m,z+h],[u0-o,m,z+h],r);quad([u0-o,m,z+h],[u1+o,m,z+h],[u1+o,v1+o,z],[u0-o,v1+o,z],r);
    tri([u1,v0,z],[u1,v1,z],[u1,m,z+h],w);tri([u0,v1,z],[u0,v0,z],[u0,m,z+h],w)}}
function ring(u0,v0,u1,v1,a0,b0,a1,b1,z0,base,z1,rise,w,r,floor){ // patio house
  const O=[[u0,v0],[u1,v0],[u1,v1],[u0,v1]],I=[[a0,b0],[a1,b0],[a1,b1],[a0,b1]];
  const Mi=O.map((p,i)=>[(p[0]+I[i][0])/2,(p[1]+I[i][1])/2]);
  for(let i=0;i<4;i++){const j=(i+1)%4,q=(X,k,z)=>[X[k][0],X[k][1],z];
    quad(q(O,i,z0),q(O,j,z0),q(O,j,z1),q(O,i,z1),w);
    quad(q(I,j,base),q(I,i,base),q(I,i,z1),q(I,j,z1),w);
    quad(q(O,i,z1),q(O,j,z1),q(Mi,j,z1+rise),q(Mi,i,z1+rise),r);
    quad(q(Mi,i,z1+rise),q(Mi,j,z1+rise),q(I,j,z1),q(I,i,z1),r)}
  quad([a0,b0,base+.1],[a1,b0,base+.1],[a1,b1,base+.1],[a0,b1,base+.1],floor)}
function cyl(u,v,r,z0,z1,h,n=8,r2=r){for(let i=0;i<n;i++){const a=i/n*6.2832,b=(i+1)/n*6.2832,p=(t,q,z)=>[u+Math.cos(t)*q,v+Math.sin(t)*q,z];
  quad(p(a,r,z0),p(b,r,z0),p(b,r2,z1),p(a,r2,z1),h);tri([u,v,z1],p(a,r2,z1),p(b,r2,z1),h)}}

const wallC=()=>[C.wall,C.wall,C.wall2,C.ocre][rnd()*4|0],roofC=()=>rnd()<.5?C.roof:C.roof2;
function domus(u0,v0,u1,v1,flip){ // atrium block + garden
  const g=range(u0,v0,u1,v1),b=g.m,z0=g.lo-1,h=Math.max(b+4.6,g.hi+3),W=u1-u0,D=v1-v0,w=wallC(),r=roofC();
  const s=flip?u1-W*.55:u0+W*.55,[a,c]=flip?[s,u1]:[u0,s],[d,e]=flip?[u0,s]:[s,u1];
  const mu=(a+c)/2,mv=(v0+v1)/2,k=Math.min(2.6,D*.13);
  ring(a,v0,c,v1,mu-k*.8,mv-k,mu+k*.8,mv+k,z0,b,h,1.5,w,r,C.water);
  const t=Math.min(3,D*.16);ring(d,v0,e,v1,d+t,v0+t,e-t,v1-t,z0,b,h-1.1,.7,w,r,C.court)}
function small(u0,v0,u1,v1){const g=range(u0,v0,u1,v1),fl=rnd()<.4?2:1,h=Math.max(g.m+1+fl*3,g.hi+2.6),w=wallC(),r=roofC(),W=u1-u0,D=v1-v0;
  if(W>10&&D>10&&rnd()<.55)ring(u0,v0,u1,v1,u0+W*.36,v0+D*.36,u1-W*.36,v1-D*.36,g.lo-1,g.m,h,1.1,w,r,C.pave);
  else{box(u0,v0,u1,v1,g.lo-1,h,w);gable(u0,v0,u1,v1,h,Math.min(W,D)*.2,r,w,W<D?'v':'u')}}

// ---- insulae ----------------------------------------------------------
const via=Object.fromEntries([...P.cardines,...P.decumani].map(s=>[s.n.replace(/.*\((.*)\)/,'$1'),s]));
const hit=(r,[a,b,c,d])=>r[0]<c&&r[2]>a&&r[1]<d&&r[3]>b;
const TH=[-88,-111,-49,-65],BA=[57,-166,77.5,-117],SOLAR=[-18.55,29.9,14.85,69.85],HE=[23.2,29.9,51.8,70.1]; // teatro, termas y casas excavadas
const EO=Math.min(...P.limite.map(p=>p[0])),EE=Math.max(...P.limite.map(p=>p[0])),ES=P.limite[0][1],EN=P.limite.at(-1)[1],m_=3.5; // m_: paso libre junto al límite
const tramosDe=(ns,lo,hi)=>{const o=[];let a=lo;for(const n of ns){const s=via[n];o.push([a,s.c-s.w/2]);a=s.c+s.w/2}o.push([a,hi]);return o};
const cabe=(a,b,c,d)=>[[a-m_,b],[c+m_,b],[c+m_,d+m_],[a-m_,d+m_]].every(p=>dentroDe(...p)); // el lado este es oblicuo
const filas=tramosDe(['D1','D2','D3','D4','D5','D6','D7','D8','D9','D10'],ES+m_,EN-m_),alta=tramosDe(['K4','K3','K1'],EO+m_,EE-m_),baja=tramosDe(['K5','K4','K3','K2','K1'],EO+m_,EE-m_);
const g=.25,parcelas=(u0,v0,u1,v1,fu,fv,f)=>{const n=Math.max(1,Math.round((u1-u0)/fu)),m=Math.max(1,Math.round((v1-v0)/fv));for(let k=0;k<m;k++)for(let i=0;i<n;i++){
  const r=[u0+(u1-u0)*i/n+g,v0+(v1-v0)*k/m+g,u0+(u1-u0)*(i+1)/n-g,v0+(v1-v0)*(k+1)/m-g];if(!hit(r,TH)&&cabe(...r))f(r,k)}};
const grandes=(u0,v0,u1,v1)=>{on('casas','casa');parcelas(u0,v0,u1,v1,31,20,r=>domus(...r,rnd()<.5))};
filas.forEach(([v0,v1],j)=>(j<2?baja:alta).forEach(([u0,u1],i)=>{
  if(hit([u0,v0,u1,v1],P.foro))return;
  if(j===0){parcelas(u0,v0,u1,v1,17,14,r=>{on('casas','maritimo');small(...r)});return}
  if(j===5&&(i===1||i===2)){                             // las dos casas excavadas
    if(i===2){grandes(HE[2]+g,v0,u1,v1);return}          // la Heura tiene su propio volumen, más abajo
    const S=SOLAR,y=v1-28,x=(S[0]+S[2])/2;on('volumen','dofins');domus(S[0],y,S[2],v1-g,false);on('volumen','casa');small(S[0],v0+g,x-g,y-g);small(x+g,v0+g,S[2],y-g);
    const[p0,p1,p2]=P.pasaje;grandes(u0,v0,p0,v1);on('casas','casa');small(p0+g,p2+g,p1-g,v1-g);return}  // la casa vecina y, en medio, el pasaje de entrada
  if(j<3){                                               // parte baja: parcelas pequeñas
    parcelas(u0,v0,u1,v1,17,13,(r,k)=>{if(j===1&&i===4&&hit(r,BA)){if(r[2]<=80)return;r[0]=Math.max(r[0],78.2)}
      const ex=r[0]>20&&r[2]<53&&(j===1?r[1]>-168:k===0);on('casas',ex?'tiendas':'casa');small(...r)});return}
  if(i===3)parcelas(u0,v0,u1,v1,17,14,r=>{on('casas','casa');small(...r)});else if(i===2&&j>8)parcelas(u0,v0,u1,v1,20,18,r=>{on('casas','casa');small(...r)});else grandes(u0,v0,u1,v1);
}));

// ---- calles -----------------------------------------------------------
function strip(axis,s,a,b,site,dz){on('calles',site);const n=Math.ceil((b-a)/4),h=s.w>5?C.pave:C.street;
  for(let i=0;i<n;i++){const p=a+(b-a)*i/n,q=a+(b-a)*(i+1)/n;
    for(let k=0;k<2;k++){const l=s.c-s.w/2+s.w*k/2,r=l+s.w/2,f=(x,y)=>axis==='c'?[x,y,H(x,y)+dz]:[y,x,H(y,x)+dz];
      axis==='c'?quad(f(l,p),f(r,p),f(r,q),f(l,q),h):quad(f(l,p),f(l,q),f(r,q),f(r,p),h)}}}
P.cardines.forEach(s=>s.r.forEach(([a,b])=>strip('c',s,a,b,'calle',.3)));
P.decumani.forEach(s=>s.r.forEach(([a,b])=>strip('d',s,a,b,'calle',.34)));
P.tramos_excavados.forEach(t=>{const c=P.cardines.find(s=>s.n===t.n);strip(c?'c':'d',c??P.decumani.find(s=>s.n===t.n),t.a,t.b,'callex',.42)});
{const[a,b,c]=P.pasaje;strip('c',{c:(a+b)/2,w:b-a},via.D5.c+via.D5.w/2,c,'pasaje',.32)}
for(let v=-64;v<70;v+=4){if(P.decumani.some(d=>Math.abs(d.c-v)<d.w/2+1.5))continue;on(v>30?'heura':'calles','calle'); // el tramo de la Casa de l'Heura se cambia por su pórtico al acercarse
 const z=H(21,v);cyl(20.8,v,.28,z,z+3.4,C.stone,6);box(20.4,v-2,23.2,v+2,z+3.4,z+3.8,C.roof)}

// ---- muralla: dos lienzos, sin cierre al mar ni en la parte alta --------
for(const{linea,excavado,puertas,torres}of P.muralla){const lado=Math.sign(linea[0][0]),site=v=>lado>0&&v<-150&&v>-200?'puerta':'muralla',E=v=>excavado.some(([a,b])=>v>a&&v<b)?0:1;let k=0;
  for(let i=1;i<linea.length;i++){const[A,D]=[linea[i-1],linea[i]],L=Math.hypot(D[0]-A[0],D[1]-A[1]),n=Math.round(L/6),e=[(D[0]-A[0])/L,(D[1]-A[1])/L],nx=lado*e[1],ny=-lado*e[0]; // (nx, ny) mira hacia fuera
    for(let j=0;j<n;j++){const a=[A[0]+(D[0]-A[0])*j/n,A[1]+(D[1]-A[1])*j/n],b=[A[0]+(D[0]-A[0])*(j+1)/n,A[1]+(D[1]-A[1])*(j+1)/n],m=[(a[0]+b[0])/2,(a[1]+b[1])/2];if(puertas.some(p=>Math.abs(m[1]-p)<6.5))continue;
      const h=range(Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[0],b[0]),Math.max(a[1],b[1])),z0=h.lo-1.5,z1=h.m+6,q=(p,s,z)=>[p[0]+nx*s,p[1]+ny*s,z];on('muralla',site(m[1]),E(m[1]));
      quad(q(a,.85,z0),q(b,.85,z0),q(b,.85,z1),q(a,.85,z1),C.stone);quad(q(b,-.85,z0),q(a,-.85,z0),q(a,-.85,z1),q(b,-.85,z1),C.stone);quad(q(a,-.85,z1),q(b,-.85,z1),q(b,.85,z1),q(a,.85,z1),C.stone2);
      for(const[p,s]of[[a,1],[b,-1]])quad(q(p,-.85*s,z0),q(p,.85*s,z0),q(p,.85*s,z1),q(p,-.85*s,z1),C.stone);
      if(++k%6===3&&!puertas.some(p=>Math.abs(m[1]-p)<15)){on('muralla','muralla',2);const x=m[0]+nx*2.4,y=m[1]+ny*2.4,z=H(x,y);k%4===3?box(x-3,y-3,x+3,y+3,z-2,z+9,C.stone2,C.stone):cyl(x,y,3.2,z-2,z+9,C.stone2,14)}}}
  for(const t of torres){const x=linea[0][0],z=H(x,t);for(const q of[-1,1]){on('muralla',lado>0?'puerta':'muralla',lado>0&&q===1?0:2);const y=t+q*7,h=H(x+lado,y);box(x+lado-3.25,y-3.25,x+lado+3.25,y+3.25,h-2,h+10,C.stone,C.stone2)}
    on('muralla',lado>0?'puerta':'muralla',2);box(x-1.6,t-4,x+1.6,t+4,z+5,z+7.5,C.stone,C.stone2)}}

// ---- edificios publicos -----------------------------------------------
function temple(u,v,w,d,z){const pd=2.4;box(u-w/2,v-d/2,u+w/2,v+d/2,z-1,z+pd,C.stone,C.pave);
  for(let i=0;i<6;i++)box(u-w/2+1.5,v-d/2-3+i*.5,u+w/2-1.5,v-d/2,z-1,z+.4*(i+1),C.stone);
  const c=z+pd,h=7;box(u-w/2+1.6,v-d/2+7,u+w/2-1.6,v+d/2-.8,c,c+h,C.wall);
  for(let i=0;i<4;i++)for(const y of[-d/2+1,-d/2+4])cyl(u-w/2+1.2+i*(w-2.4)/3,v+y,.5,c,c+h,C.wall,10,.42);
  box(u-w/2+.3,v-d/2+.3,u+w/2-.3,v+d/2-.3,c+h,c+h+1,C.wall);gable(u-w/2+.3,v-d/2+.3,u+w/2-.3,v+d/2-.3,c+h+1,2.4,C.roof,C.wall,'v')}
{const[u0,a,u1,b]=P.foro,cortes=[a,a+28,b-36,b];let z; // tres terrazas, la de arriba con el templo
 for(let i=0;i<3;i++){const v0=cortes[i],v1=cortes[i+1],g=range(u0,v0,u1,v1),antes=z;z=g.hi+.15;on('publicos','foro');box(u0,v0,u1,v1,g.lo-1,z,C.stone2,C.pave);
  on('publicos','foro',2);box(u0,v0,u0+5,v1,z+4,z+4.6,C.roof);box(u0,v0,u0+.5,v1,z,z+4,C.wall);for(let y=v0+1;y<v1-(i===2?4:0);y+=3.6)cyl(u0+4.6,y,.32,z,z+4,C.stone,8);
  if(i===2){box(u0+5,v1-5,-10,v1,z+4,z+4.6,C.roof);box(u0,v1-.5,-10,v1,z,z+4,C.wall);for(let x=u0+8;x<-10;x+=3.6)cyl(x,v1-4.6,.32,z,z+4,C.stone,8)}
  if(i){const n=Math.ceil((z-antes)/.35);for(let k=0;k<n;k++)box(-22,v0-(n-k)*.45,-6,v0+.1,antes-.2,antes+(z-antes)*(k+1)/n-.02,C.stone)}}
 on('publicos','templo');temple(3,-40,12,20,z)}
{const[U,V,Z]=[57.3,-165.5,12],l=Z-2.5,q=(x,y,z)=>[U+x,V+y,Z+z],b=(x0,y0,x1,y1,z,h=C.wall,t=h)=>box(U+x0,V+y0,U+x1,V+y1,l,Z+z,h,t); // el volumen de termas/termas.py, visto de lejos
 on('termas','termas',1);b(0,0,20,.6,2.75);b(19.4,.6,20,23.3,2.75);b(0,.6,.6,17.4,2.75);b(.6,.6,19.4,17.4,-.45,C.pave);b(16.8,10.3,19.4,10.9,2.75);
 quad(q(3.3,7.2,2.3),q(19.4,7.2,2.3),q(19.4,10.3,3),q(3.3,10.3,3),C.roof);quad(q(3.7,.6,2.3),q(3.7,17.4,2.3),q(.6,17.4,3),q(.6,.6,3),C.roof);on('termas','termas',0);
 b(0,17.4,7.6,30.2,2.35);quad(q(0,17.3,2.4),q(7.6,17.3,3.4),q(7.6,30.3,3.4),q(0,30.3,2.4),C.roof);tri(q(0,17.4,2.35),q(7.6,17.4,2.35),q(7.6,17.4,3.35),C.wall);tri(q(0,30.2,2.35),q(7.6,30.2,3.35),q(7.6,30.2,2.35),C.wall);
 b(7.6,10.3,16.8,18,4.2);gable(U+7.6,V+10.3,U+16.8,V+18,Z+4.2,2,C.roof,C.wall,'u');
 b(7.6,18,16.8,23.3,4.15);b(7.6,23.3,20,30.2,4.15);
 for(const[x1,y0,y1,z0,h]of[[16.8,18,23.3,4.15,1.5],[20,23.6,29.9,4.15,1.9]])for(let i=0;i<10;i++){const m=(y0+y1)/2,r=(y1-y0)/2,p=k=>[m-Math.cos(k/10*Math.PI)*r,z0+Math.sin(k/10*Math.PI)*h],[a,c]=p(i),[d,e]=p(i+1);
  quad(q(7.6,a,c),q(x1,a,c),q(x1,d,e),q(7.6,d,e),C.stone);tri(q(7.6,m,z0),q(7.6,a,c),q(7.6,d,e),C.wall);tri(q(x1,m,z0),q(x1,d,e),q(x1,a,c),C.wall)}}
{const[U,V,Z]=[23.2,30.15,27.75],l=Z-2.6,q=(x,y,z)=>[U+x,V+y,Z+z],b=(x0,y0,x1,y1,z,h=C.wall,t=h)=>box(U+x0,V+y0,U+x1,V+y1,l,Z+z,h,t); // el volumen de casa-heura/heura.py
 const f=(x0,y0,x1,y1,z,r=C.roof)=>quad(...[[x0,y0],[x1,y0],[x1,y1],[x0,y1]].map((p,i)=>q(...p,z[i])),r);
 on('heura','heura',2);b(0,0,28.6,.45,2.1);b(0,.45,.45,14.1,2.1);b(28.15,.45,28.6,14.1,2.1);b(.45,.45,28.15,14.1,-.4,C.court);f(.45,11.2,28.15,14.1,[1.95,1.95,2.62,2.62],C.roof2);
 on('heura','heura',1);b(0,0+31.5,.45,39.7,3.4);b(0,21.4,.45,31.5,3.4);b(.45,39.25,10.4,39.7,3.4);b(.45,21.4,6.3,31.9,-.1,C.pave);b(.45,31.9,10.4,39.25,-.1,C.pave);
 on('heura','heura',0);b(0,14.1,28.6,20,2.7);b(0,20,10.9,21.4,2.7);b(6.3,21.4,10.9,32,3.35);b(10.4,32,28.6,39.7,3.45);b(23.7,20,28.6,32,3.05);b(10.9,20,24.2,32,4.6,C.wall,C.water);for(const w of[[10.9,20,24.2,20.3],[10.9,31.7,24.2,32],[10.9,20.3,11.2,31.7],[23.9,20.3,24.2,31.7]])b(...w,5.6);
 f(-.2,14,10.9,21.4,[2.74,2.74,4.72,4.72]);f(10.9,14,28.8,20,[2.74,2.74,4.34,4.34]);f(6,21.4,10.9,32.1,[3.36,4.64,4.64,3.36]);f(10.3,32,28.8,40,[4.94,4.94,3.46,3.46]);f(24.2,20,28.9,31.6,[4.34,3.06,3.06,4.34]);
 const c=(a,d,e,g_)=>quad(q(...a,5.62),q(...d,5.62),q(...e,4.7),q(...g_,4.7),C.roof),[A,D,E,F]=[[10.9,20],[24.2,20],[24.2,32],[10.9,32]],[a,d,e,g]=[[16.2,23.3],[18.7,23.3],[18.7,27.3],[16.2,27.3]];c(A,D,d,a);c(D,E,e,d);c(E,F,g,e);c(F,A,a,g)}
{const U=-63,V=-87.7;on('teatro','teatro');const g=range(U-22,V-22,U+10,V+22),z=g.m-.5,l=g.lo-2,N=28,p=(k,r,h)=>{const a=Math.PI/2+Math.PI*k/N;return[U+Math.cos(a)*r,V+Math.sin(a)*r,h]};
 const rs=[7.5,...Array.from({length:12},(_,i)=>8.6+i*1.03),22];
 for(let k=0;k<N;k++){for(let i=0;i<rs.length-1;i++){const h=z+.6+i*.62;quad(p(k,rs[i],h),p(k,rs[i+1],h),p(k+1,rs[i+1],h),p(k+1,rs[i],h),i%4===3?C.stone2:C.stone);
   quad(p(k,rs[i],i?h-.62:l),p(k,rs[i],h),p(k+1,rs[i],h),p(k+1,rs[i],i?h-.62:l),C.stone2)}
  const T_=z+.6+12*.62+1.2;quad(p(k,22,l),p(k+1,22,l),p(k+1,22,T_),p(k,22,T_),C.wall2);tri([U,V,z+.1],p(k,7.5,z+.1),p(k+1,7.5,z+.1),C.pave);
 }
 for(const s of[1,-1])for(let i=0;i<rs.length-1;i++){const h=z+.6+i*.62;box(U-.1,Math.min(s*rs[i],s*rs[i+1])+V,U+.4,Math.max(s*rs[i],s*rs[i+1])+V,l,h,C.stone2)}
 on('teatro','teatro',2);box(U+.4,V-20,U+7,V+20,l,z+.9,C.stone2,C.pave);box(U+7,V-20,U+12.5,V+20,l,z+8.5,C.wall2);gable(U+7,V-20,U+12.5,V+20,z+8.5,1.3,C.roof,C.wall2,'v');
 for(let i=-4;i<=4;i++)if(i)cyl(U+5.8,V+i*4,.4,z+.9,z+7,C.stone,8)}

const cercaCiudad=(u,v)=>[[0,0],[12,0],[-12,0],[0,12],[0,-12]].some(([a,b])=>dentroDe(u+a,v+b)); // en la ciudad o a menos de 12 m
// ---- vegetacion -------------------------------------------------------
on('vegetacion','arbol');for(let i=0,n=0;n<230&&i<4000;i++){const u=R(-320,320),v=R(-205,325);if(cercaCiudad(u,v)||Math.abs(v+179.8)<8||v<costaRoma(u)+30)continue;n++;const z=H(u,v),h=R(4,8);cyl(u,v,.25,z-.5,z+h,C.trunk,5);cyl(u,v,R(2,3.4),z+h-.4,z+h+R(1.2,2),C.pine,8,1)}

// alrededor de las termas: casas y tiendas de relleno (aquí, para no alterar el azar del resto de la ciudad)
on('casas','casa');for(const[v0,v1]of[[-134.7,-126.4],[-125.9,-117.3],[-177,-166.1]]){small(57.3,v0,67,v1);small(67.5,v0,77.3,v1)}

// alrededores que no se ven en el plano original
on('vegetacion','arbol');for(let i=0;i<260;i++){const s=rnd()<.5?-1:1,u=s*R(330,695),v=R(-205,330);if(Math.abs(v+179.8)<8||v<costaRoma(u)+45)continue;const z=H(u,v),h=R(4,8);cyl(u,v,.25,z-.5,z+h,C.trunk,5);cyl(u,v,R(2,3.4),z+h-.4,z+h+R(1.2,2),C.pine,8,1)}

// ---- escena -----------------------------------------------------------
const el=document.getElementById('v'),scene=new THREE.Scene();scene.background=col('#cfdde0');scene.fog=new THREE.Fog('#cfdde0',1600,4200);
const ren=new THREE.WebGLRenderer({antialias:true,canvas:el,preserveDrawingBuffer:true});ren.setPixelRatio(Math.min(2,devicePixelRatio));ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFShadowMap;
const cam=new THREE.PerspectiveCamera(38,1,.5,3000),ctl=new OrbitControls(cam,el);ctl.enableDamping=true;ctl.maxPolarAngle=1.8;ctl.minDistance=12;ctl.maxDistance=1700;
scene.add(new THREE.HemisphereLight('#e9f1f5','#a08d6c',1.5));const sun=new THREE.DirectionalLight('#fff0d8',2.7);sun.position.set(-190,260,240);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);Object.assign(sun.shadow.camera,{left:-300,right:300,top:330,bottom:-300,near:20,far:900});sun.shadow.bias=-.0006;sun.shadow.normalBias=.35;scene.add(sun);
ren.shadowMap.autoUpdate=false;ren.shadowMap.needsUpdate=true;
const hueco={value:[0,1,2].map(()=>new THREE.Vector4(1,1,0,0))}; // solares de los edificios: ahí no se dibuja el terreno
const model=new THREE.Group();model.name='Baetulo';scene.add(model);
const mat=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),meshes={};
for(const[k,b]of Object.entries(B)){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(b.pos,3));
  const nat=new THREE.Float32BufferAttribute(b.nat,3),ev=new THREE.Float32BufferAttribute(b.ev,3);g.setAttribute('color',ev);g.computeVertexNormals();
  const m=new THREE.Mesh(g,mat);m.name=k;m.castShadow=k!=='calles';m.receiveShadow=true;m.userData={};meshes[k]=m;m._=({nat,ev,id:b.id});model.add(m)}
{const g=new THREE.PlaneGeometry(1408,1036,352,259);g.rotateX(-Math.PI/2);g.translate(0,0,182);const p=g.attributes.position,c=[];
 for(let i=0;i<p.count;i++){const u=p.getX(i),v=-p.getZ(i),h=H(u,v);p.setY(i,h);const inside=dentroDe(u,v),q=new THREE.Color(inside?'#b3a888':h<1.6?'#dccda6':'#a9ab7c');const n=1+.05*Math.sin(u*.21+v*.13)*Math.sin(v*.17);c.push(q.r*n,q.g*n,q.b*n)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.computeVertexNormals();const tm=new THREE.MeshLambertMaterial({vertexColors:true});
 tm.onBeforeCompile=s=>{s.uniforms.hueco=hueco;s.vertexShader='varying vec2 vSuelo;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSuelo=vec2(position.x,-position.z);');
  s.fragmentShader='uniform vec4 hueco[3];varying vec2 vSuelo;\n'+s.fragmentShader.replace('void main() {','void main() {\nfor(int i=0;i<3;i++)if(all(greaterThan(vSuelo,hueco[i].xy))&&all(lessThan(vSuelo,hueco[i].zw)))discard;')};
 const m=new THREE.Mesh(g,tm);m.name='terreno';m.receiveShadow=true;model.add(m);meshes.terreno=m}
const sea=new THREE.Mesh(new THREE.PlaneGeometry(6000,4000),new THREE.MeshLambertMaterial({color:'#5f97a6'}));sea.rotation.x=-Math.PI/2;sea.position.set(0,.2,2205);scene.add(sea);
const lines=(ps,color,dz,o=1)=>{const a=[];for(const p of ps)for(let i=0;i<p.length-1;i++){const n=Math.max(1,Math.ceil(Math.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1])/8));for(let k=0;k<n;k++)for(const t of[k/n,(k+1)/n]){const u=p[i][0]+(p[i+1][0]-p[i][0])*t,v=p[i][1]+(p[i+1][1]-p[i][1])*t;a.push(u,H(u,v)+dz,-v)}}
  const m=new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(a,3)),new THREE.LineBasicMaterial({color,depthTest:false,transparent:true,opacity:o}));m.renderOrder=5;scene.add(m);return m};
const digs=lines(P.excavaciones.map(([a,b,c,d])=>[[a,b],[c,b],[c,d],[a,d],[a,b]]),'#7a3f00',1);digs.visible=false;
const orillas=costas(H);scene.add(orillas);

// ---- interfaz ---------------------------------------------------------
const $=s=>document.querySelector(s),info=$('#info'),labels=[];
const evn=e=>tr(['Excavat','Deduït','Inventat'],['Excavado','Deducido','Inventado'])[e],pagFuentes=()=>tr('fonts.html','fuentes.html');
// Cada fuente enlaza con su ficha en la página de fuentes, y cada lugar, con su explicación.
function citar(p,f,id,nota=''){const a=(t,h)=>{const n=document.createElement('a');n.textContent=t;n.href=pagFuentes()+'#'+h;n.target='_blank';return n};
  const q=tx(f).split(', ').flatMap((k,i)=>[i?'; ':'',P.fuentes[k[0]]&&!/^\w{2}/.test(k)?a(tx(P.fuentes[k[0]])+k.slice(1),'fuente-'+k[0]):k]);
  p.replaceChildren(q.length>2?tr('Fonts: ','Fuentes: '):tr('Font: ','Fuente: '),...q,nota?'. '+nota:'');if(!id)return;const m=document.createElement('p');m.className='src';m.append(a(tr('Com ho sabem','Cómo lo sabemos'),'lugar-'+id));p.nextElementSibling?.className==='src'||p.after(m)}
function ficha(t,e,x,f,id){info.innerHTML='';const add=(t,x,c)=>{const n=document.createElement(t);n.textContent=x;if(c)n.className=c;info.append(n);return n};
  add('h2',t);if(e!==null)add('p',evn(e),'ev').style.setProperty('--c',EV[e]);add('p',x);if(f)citar(add('p','','src'),f,id);info.hidden=false;return add}
function show(id,e){const s=P.sitios[id];if(!s)return;const add=ficha(tx(s.t),e??s.e,tx(s.x),s.f,id);if(ED[id]&&!paseo.activo)add('button',tx(ED[id].entra),'ir').onclick=()=>entrar(id)}
const mk=(t,p,id,cls='',ep='roma',alto=(id==='foro'||!id)?6:15)=>{const b=document.createElement(id?'button':'span');b.className='lb '+cls;b.textContent=tx(t);if(id)b.onclick=()=>show(id);$('#labels').append(b);labels.push({b,t,ep,id,p:new THREE.Vector3(p[0],Math.max(0,ep==='hoy'?relieve(...p):H(...p))+alto,-p[1])})};
mk(P.sitios.costa.t,[-230,costaRoma(-230)],'costa','cr','todas',2);mk(P.sitios.playa.t,[140,costaHoy(140)],'playa','ch','todas',2);mk(AVANCE.texto,AVANCE.p,null,'av','todas',2);
for(const k of['templo','teatro','termas','dofins','foro','puerta','heura','tiendas','muralla','maritimo'])mk(P.sitios[k].t,P.sitios[k].p,k);
for(const[t,p,h]of P.hoy)mk(t,p,null,'now','hoy',h);
let mode='ev';
function setMode(m){mode=m;for(const x of Object.values(meshes))if(x._)x.geometry.setAttribute('color',x._[m]);document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===m));$('#legend').hidden=m!=='ev';cargados().forEach(c=>c.modo(m));dirty=true}
let dirty=true,fly=null;
const views={aire:[[-290,350,500],[5,0,20]],mar:[[70,42,430],[8,14,20]],costa:[[-560,470,1010],[20,0,400]],foro:[[-95,85,175],[-15,17,62]],calle:[[18,H(18,-166)+2.6,166],[18.6,H(18.6,-100)+3,100]],casa:[[-34,66,8],[-1,27,-49]],termas:[[38,66,190],[68,10,151]],heura:[[4,66,8],[38,27,-50]]};
function go(k,now){if(paseo.activo)salir(true);const[a,b]=views[k],asp=cam.aspect<1&&k!=='calle'?1.7:1,t=new THREE.Vector3(...b),p=new THREE.Vector3(...a).sub(t).multiplyScalar(asp).add(t);
  if(now||matchMedia('(prefers-reduced-motion: reduce)').matches){cam.position.copy(p);ctl.target.copy(t);ctl.update();dirty=true}else fly={t0:performance.now(),a:cam.position.clone(),b:p,c:ctl.target.clone(),d:t}}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>setMode(b.dataset.mode));
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view));
const layer={casas:meshes.casas,teatro:meshes.teatro,digs,orillas},aniso=ren.capabilities.getMaxAnisotropy();
document.querySelectorAll('[data-layer]').forEach(b=>b.onchange=()=>{const k=b.dataset.layer;if(k==='labels')$('#labels').hidden=!b.checked;else{
  if(k==='calles')scene.add(layer.calles??=callesSobre(H,movil?1:2,aniso));if(k==='orillas'&&hoy)hoy.costas.visible=b.checked;layer[k].visible=b.checked;casas()}dirty=true});

// ---- Roma / hoy -------------------------------------------------------
const movil=Math.min(screen.width,screen.height)<700,mando=$('#cortina');let epoca='roma',corte=.5,hoy=null,creando=null;
const xCorte=()=>epoca==='roma'?1:epoca==='hoy'?0:corte;
async function setEpoca(k){if(k!=='roma'&&!hoy){const bs=document.querySelectorAll('[data-epoca]');bs.forEach(b=>b.disabled=true);await new Promise(r=>setTimeout(r,40));
    try{hoy=await(creando??=crearHoy({fondo:scene.background,niebla:scene.fog,escala:movil?1.5:2.5,aniso,sombra:movil?2048:4096}));hoy.sinSombra=true;hoy.costas.visible=orillas.visible}
    catch(x){creando=null;console.error(x);ficha(tr("No s'ha pogut carregar la Badalona actual",'No se ha podido cargar la Badalona actual'),null,tr('Prova de tornar a carregar la pàgina.','Prueba a recargar la página.'));return}finally{bs.forEach(b=>b.disabled=false)}}
  epoca=k;info.hidden=true;document.body.classList.toggle('comparar',k==='comparar');document.body.classList.toggle('hoy',k==='hoy');mando.hidden=k!=='comparar';document.querySelectorAll('[data-epoca]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.epoca===k));mueveCorte(corte);if(k!=='hoy')ren.shadowMap.needsUpdate=true}
function mueveCorte(x){corte=Math.min(.98,Math.max(.02,x));mando.style.left=corte*100+'%';mando.setAttribute('aria-valuenow',Math.round(corte*100));mando.setAttribute('aria-valuetext',Math.round(corte*100)+tr(' % de la vista és Baetulo',' % de la vista es Baetulo'));dirty=true}
document.querySelectorAll('[data-epoca]').forEach(b=>b.onclick=()=>setEpoca(b.dataset.epoca));
mando.addEventListener('pointerdown',e=>{mando.setPointerCapture(e.pointerId);e.preventDefault();mando.focus()});
mando.addEventListener('pointermove',e=>{if(!mando.hasPointerCapture(e.pointerId))return;const r=el.getBoundingClientRect();mueveCorte((e.clientX-r.left)/r.width)});
mando.addEventListener('keydown',e=>{const d={ArrowLeft:-.02,ArrowDown:-.02,ArrowRight:.02,ArrowUp:.02,PageDown:-.1,PageUp:.1,Home:-1,End:1}[e.key];if(!d)return;e.preventDefault();mueveCorte(corte+d)});
function dibuja(){for(const k of['orillas','calles','digs'])if(layer[k])layer[k].visible=!paseo.activo&&$(`[data-layer=${k}]`).checked; // se dibujan por encima de todo: a pie atravesarían las paredes
  const w=el.clientWidth,h=el.clientHeight,x=Math.round(xCorte()*w);ren.setScissorTest(epoca==='comparar');
  if(x>0){ren.setScissor(0,0,x,h);ren.render(scene,cam)}
  if(x<w&&hoy){ren.shadowMap.needsUpdate=hoy.sinSombra;hoy.sinSombra=false; // cada escena tiene sus sombras y se calculan una vez
    ren.setScissor(x,0,w-x,h);ren.render(hoy.escena,cam)}}
function tocarHoy(ray){const o=hoy.toca(ray);if(!o){info.hidden=true;return}ficha(o.destacado?tx(P.destacados[o.destacado-1]):tr('Edifici actual','Edificio actual'),null,`${o.plantas} ${o.plantas===1?'planta':tr('plantes','plantas')}. `+tr("L'alçària dibuixada és aproximada: 3,1 m per planta.",'La altura dibujada es aproximada: 3,1 m por planta.'),'M')}

// De lejos las tejas de un edificio son más pequeñas que un píxel y parpadean: se dibuja solo su volumen.
const cargados=()=>Object.values(ED).map(e=>e.c).filter(Boolean);
function verDetalle(todo){let k=false;for(const e of Object.values(ED)){const d=!!e.c&&(todo===e||cam.position.distanceTo(e.centro)<(e.cerca?160:150));if(d!==e.cerca){e.cerca=d;k=true}}if(k){casas();dirty=true}}
function casas(){Object.values(ED).forEach((e,i)=>{const v=!e.fases||meshes.casas.visible,d=v&&e.cerca;meshes[e.capa].visible=v&&!d;if(e.c)e.c.grupo.visible=d;
  hueco.value[i].set(...(d?e.planta.map((x,i)=>x+(i<2?.3:-.3)):[1,1,0,0]))});ren.shadowMap.needsUpdate=true}
function glb(){return new Promise((ok,no)=>new GLTFExporter().parse(model,ok,no,{binary:true,onlyVisible:false}))}
window.__glb=async()=>{const b=new Uint8Array(await glb());let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode(...b.subarray(i,i+32768));return btoa(s)};

const db=$('#glb');if(db)db.onclick=async()=>{const u=URL.createObjectURL(new Blob([await glb()],{type:'model/gltf-binary'}));const a=document.createElement('a');a.href=u;a.download='baetulo-volumenes.glb';a.click();setTimeout(()=>URL.revokeObjectURL(u),4000)};
const ray=new THREE.Raycaster();let dn=null;
el.addEventListener('pointerdown',e=>dn=paseo.activo?null:[e.clientX,e.clientY]);
el.addEventListener('pointerup',e=>{if(!dn||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>5)return;const r=el.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam);
  if((e.clientX-r.left)/r.width>=xCorte())tocarHoy(ray);else tocar(ray)});
function tocar(ray){const h=ray.intersectObjects([...Object.values(meshes).filter(m=>m.visible),...cargados().flatMap(c=>c.visibles())]).find(h=>h.object!==meshes.terreno||!enSolar(h.point));
  if(!h){info.hidden=true;return}
  const suelo=h.face.normal.clone().transformDirection(h.object.matrixWorld);if(paseo.activo&&Math.abs(suelo.y)>.8&&h.point.y<cam.position.y-.6&&!cubre(h)){info.hidden=true;return h.point}
  const oc=h.object.userData.id?objeto(h):null;if(oc){showCasa(oc);return}
  if(!h.object._){info.hidden=true;return}
  const o=h.object._,c=new THREE.Color().fromArray(o.ev.array,h.faceIndex*9);let e_=0,bd=9;EV.forEach((x,i)=>{const q=col(x),k=c.r/q.r,d=Math.abs(c.g/q.g-k)+Math.abs(c.b/q.b-k);if(d<bd){bd=d;e_=i}});show(o.id[h.faceIndex],e_)}
const enSolar=(p,m=0)=>hueco.value.some(s=>p.x>s.x+m&&p.x<s.z-m&&-p.z>s.y+m&&-p.z<s.w-m);
const objeto=h=>ED[h.object.parent.name].c.objeto(h);
const cubre=h=>h.object.userData.id&&!h.object.userData.grande; // muebles y objetos: se consultan, no se pisan

// ---- edificios que se recorren a pie ----------------------------------
const PROPIO={ca:'Dibuix propi a partir de la descripció publicada.',es:'Dibujo propio a partir de la descripción publicada.'};
const FOTO={'Mosaico de los delfines':{ca:"Dibuix calcat d'una foto d'Enric (Wikimedia Commons), CC BY-SA 4.0, modificada.",es:'Dibujo calcado de una foto de Enric (Wikimedia Commons), CC BY-SA 4.0, modificada.'},
  'Tablino (2)':{ca:"Dibuix simplificat a partir d'una foto d'Enric (Wikimedia Commons), CC BY-SA 4.0.",es:'Dibujo simplificado a partir de una foto de Enric (Wikimedia Commons), CC BY-SA 4.0.'},
  'Mosaico de la roseta':{ca:'Dibuix propi; les mides són aproximades.',es:'Dibujo propio; las medidas son aproximadas.'},'Mosaico de los delfines del labrum':{ca:"Dibuix propi; l'orientació és una deducció.",es:'Dibujo propio; la orientación es una deducción.'},
  'Umbral de las hojas de hiedra':PROPIO,'Umbral de las rosetas':PROPIO,'Umbral del meandro':PROPIO};
function showCasa(o){const s=P.sitios[o.id];show(o.id,o.e);info.querySelector('h2').textContent=nombreDe(o.nombre);info.querySelectorAll('p')[1].textContent=tx(s.t)+'. '+tr(["Documentat a l'excavació; el color i l'acabat són una interpretació.","No es conserva, però es dedueix de les restes o d'edificis semblants.","Sense restes que ho confirmin: posat per completar l'escena."],
    ['Documentado en la excavación; el color y el acabado son una interpretación.','No se conserva, pero se deduce de los restos o de edificios parecidos.','Sin restos que lo confirmen: puesto para completar la escena.'])[o.e];
  citar(info.querySelector('.src'),o.e===2?tr('cap','ninguna'):s.f,o.id,FOTO[o.nombre]&&tx(FOTO[o.nombre]));info.querySelector('.ir')?.remove()}
const ZP=-.7,ZT=-.45,ZH=-.4;
const ED={ // salas: dónde se está y hacia dónde se mira, en las coordenadas del modelo
  dofins:{entra:{ca:'Entra a la Casa dels Dofins',es:'Entrar en la Casa dels Dofins'},capa:'volumen',vista:'casa',centro:new THREE.Vector3(-1,27,-49),fases:true,salas:{
    Puerta:[[295,752,.1],[573,752,1.5]],Atrio:[[372,792,0],[573,735,1.35]],Tablino:[[684,756,0],[480,748,.9]],Triclinio:[[520,608,0],[400,520,.9]],
    Oecus:[[700,990,ZP],[600,840,ZP+1.3]],Peristilo:[[717,1335,ZP],[668,1006,.5]],Patio:[[1055,800,-.12],[860,600,.4]]}},
  heura:{entra:{ca:'Entra a la Casa de l\'Heura',es:'Entrar en la Casa de l\'Heura'},capa:'heura',vista:'heura',centro:new THREE.Vector3(37.5,27.75,-50),fases:true,salas:{
    Puerta:[[-1.4,26.07,-.1],[6,26.1,1.4]],Atrio:[[12,21.2,0],[20.5,28.6,1.2]],Hiedra:[[13.1,30.35,0],[13.1,32,.1]],'Triclinio 6':[[17.7,32.1,0],[17.7,38.5,.7]],Tablinum:[[23.4,26,0],[27.5,26,.9]],
    'Triclinio 7':[[10.3,15,ZH],[2.5,18.5,.1]],Peristilo:[[21.3,1.6,ZH],[13,14.1,.9]],Patio:[[1.9,26.6,-.1],[7,37,.1]]}},
  termas:{entra:{ca:'Entra a les termes',es:'Entrar en las termas'},capa:'termas',vista:'termas',centro:new THREE.Vector3(67.3,14,150.4),salas:{
    Puerta:[[-2,4.3,ZT],[5,4.3,1]],Palestra:[[15.5,2.6,ZT],[7,10.6,.9]],Vestuario:[[5.6,18.6,ZT],[2.6,22.6,.5]],Frigidarium:[[15.1,11.8,0],[9.6,16,.5]],
    Tepidarium:[[15.1,18.8,0],[9,21.8,1.1]],Caldarium:[[9,28.8,0],[15.6,25.2,.9]],Horno:[[18.7,18.6,ZT],[18.2,23.2,0]]}}};
for(const k in ED)Object.assign(ED[k],{id:k,planta:DATOS[k].planta,c:null,cerca:false,techo:true});
let dentro=ED.dofins,pisado=null;
const aqui=()=>$('#aqui').textContent=pisado?nombreDe(pisado.nombre)+' · '+evn(pisado.e).toLowerCase():tr('Carrer','Calle');
const paseo=crearPaseo({cam,el,suelo:(x,z)=>enSolar({x,z})?null:H(x,-z)+.42,
  // dentro del solar basta con la casa; en la calle cuenta todo
  solidos:(x,z)=>[...cargados().flatMap(c=>c.solidos()),...(enSolar({x,z},1)?[]:['casas','volumen','heura','termas','publicos','muralla','teatro']).map(k=>meshes[k]).filter(m=>m.visible)],
  obstaculos:()=>cargados().flatMap(c=>c.obstaculos()),
  alPisar:h=>{const o=h&&h.object.userData.id?objeto(h):null;if(o&&ED[o.id]!==dentro)panel(ED[o.id]);pisado=o;aqui()},alTocar:tocar});
function panel(e){dentro=e;$('#titulo').textContent=tx(P.sitios[e.id].t);$('#salas').replaceChildren(...Object.keys(e.salas).map(k=>{const b=document.createElement('button');b.textContent=nombreDe(k);b.onclick=()=>entrar(e.id,k);return b}));
  $('#fases').hidden=!e.fases;$('#tejado').checked=e.techo;if(e.fases&&e.c)fases()}
async function entrar(id='dofins',sala='Puerta'){const e=ED[id],bs=document.querySelectorAll('#entrar button');bs.forEach(b=>b.disabled=true);try{await e.lista}finally{bs.forEach(b=>b.disabled=false)}if(!e.c)return;
  if(e.fases&&!meshes.casas.visible)$('[data-layer=casas]').click();
  setEpoca('roma');fly=null;ctl.enabled=false;info.hidden=true;cam.fov=68;cam.near=.08;cam.updateProjectionMatrix();document.body.classList.add('dentro');$('#casa').hidden=false;$('#ctl').open=false;if(mode==='ev'&&!paseo.activo)setMode('nat');
  panel(e);verDetalle(e);const[a,b]=e.salas[sala],m=DATOS[id].aMundo;paseo.entrar(m(...a),m(...b));dirty=true}
function salir(quieto){paseo.salir();ctl.enabled=true;cam.fov=38;cam.near=.5;cam.updateProjectionMatrix();document.body.classList.remove('dentro');$('#casa').hidden=true;info.hidden=true;if(!quieto){go(dentro.vista,true)}dirty=true}
document.querySelectorAll('.creditos').forEach(b=>b.onclick=()=>$('#creditos').showModal());
document.querySelectorAll('[data-entrar]').forEach(b=>b.onclick=()=>entrar(b.dataset.entrar));$('#salir').onclick=()=>salir();
const fases=()=>document.querySelectorAll('[data-fase]').forEach(b=>b.setAttribute('aria-pressed',dentro.c.estado.fase===+b.dataset.fase));
document.querySelectorAll('[data-fase]').forEach(b=>b.onclick=()=>{dentro.c.poner('fase',+b.dataset.fase);fases();dirty=true});
$('#tejado').onchange=e=>{dentro.techo=e.target.checked;dentro.c.poner('techo',dentro.techo);ren.shadowMap.needsUpdate=true;dirty=true};
addEventListener('keydown',e=>{if(e.key==='Escape'&&paseo.activo&&!$('#creditos').open)salir()});
let turno=new Promise(r=>setTimeout(r,60)); // de uno en uno, para no parar la página
for(const e of Object.values(ED))turno=e.lista=turno.then(()=>cargar(e.id,EV,ren.capabilities.getMaxAnisotropy())).then(c=>{e.c=c;c.grupo.visible=false;scene.add(c.grupo);c.modo(mode);verDetalle();casas();dirty=true})
  .catch(x=>{console.error(x);const b=$(`[data-entrar=${e.id}]`);b.textContent=tr("No s'ha pogut carregar: ",'No se ha podido cargar: ')+tx(P.sitios[e.id].t)});
const lista=turno;
// ---- idioma: los textos fijos llevan los dos en page.html y el CSS esconde uno; aquí, el resto
document.querySelectorAll('[data-es]').forEach(n=>n.dataset.ca=n.getAttribute('aria-label'));
function setIdioma(k){document.documentElement.lang=k;
  document.querySelectorAll('[data-es]').forEach(n=>n.setAttribute('aria-label',n.dataset[k]));document.querySelectorAll('[data-idioma]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.idioma===k));
  document.querySelectorAll('a[href="fonts.html"],a[href="fuentes.html"]').forEach(a=>a.href=pagFuentes());labels.forEach(l=>l.b.textContent=tx(l.t));info.hidden=true;mueveCorte(corte);if(paseo.activo){panel(dentro);aqui()}}
document.querySelectorAll('[data-idioma]').forEach(b=>b.onclick=()=>{const k=b.dataset.idioma;setIdioma(k);try{history.replaceState(null,'',(k==='es'?'?lang=es':location.pathname)+location.hash)}catch{}});
setIdioma(idioma());
// Enlaces desde la página de fuentes: #ver-foro abre la ficha del lugar; #entrar-termas entra en el edificio.
async function irA(){const[,k,id]=location.hash.match(/^#(ver|entrar)-(\w+)$/)||[],s=P.sitios[id];if(k==='entrar'&&ED[id]){entrar(id);return}
  if(!s)return;if(paseo.activo)salir(true);if(id==='playa')await setEpoca('comparar');else if(epoca==='hoy')await setEpoca('roma');if(ED[id])go(ED[id].vista,true);else if(id==='foro')go('foro',true);else if(id==='calle')go('calle',true);else if(id==='costa'||id==='playa')go('costa',true);else if(s.p){const[u,v]=s.p,y=H(u,v),[a,b]=[cam.position,ctl.target];a.set(u-45,y+80,-v+125);b.set(u,y+4,-v);ctl.update();dirty=true}else go('aire',true);show(id)}
addEventListener('hashchange',irA);
window.__app={setIdioma,setEpoca,mueveCorte,get hoy(){return hoy},setMode,go,cam,ren,labels,entrar,salir,lista,paseo,ED};
function size(){const w=el.parentElement.clientWidth,h=el.parentElement.clientHeight;ren.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();dirty=true}
if(el.parentElement.clientWidth<561)$('#ctl').open=$('#casa').open=false;new ResizeObserver(size).observe(el.parentElement);size();go('aire',true);setMode('ev');ctl.addEventListener('change',()=>dirty=true);ctl.addEventListener('start',()=>fly=null);irA();
const q=new THREE.Vector3();
function place(){if(paseo.activo)return;const w=el.clientWidth,h=el.clientHeight,c=xCorte()*w,used=epoca==='comparar'?[[c-62,h/2-24,c+62,h/2+54]]:[];for(const l of labels){q.copy(l.p).project(cam);const x=(q.x+1)/2*w,y=(1-q.y)/2*h,bw=l.b.textContent.length*7.2+18;
  let on=q.z<1&&x>0&&x<w&&y>0&&y<h&&(l.ep==='todas'?orillas.visible:l.ep==='hoy'?x-bw/2>=c||c===0:(x+bw/2<=c||c===w)&&!(l.id==='teatro'&&!meshes.teatro.visible));const r=[x-bw/2,y-28,x+bw/2,y];if(on&&used.some(u=>r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]))on=false;if(on)used.push(r);
  l.b.style.visibility=on?'visible':'hidden';l.b.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`}}
let antes=performance.now();
(function loop(){requestAnimationFrame(loop);const t=performance.now(),dt=Math.min(.05,(t-antes)/1000);antes=t;verDetalle();if(paseo.activo){if(paseo.avanza(dt)||dirty){dibuja();dirty=false}return}if(fly){const k=Math.min(1,(performance.now()-fly.t0)/1100),s=k*k*(3-2*k);cam.position.lerpVectors(fly.a,fly.b,s);ctl.target.lerpVectors(fly.c,fly.d,s);if(k===1)fly=null;dirty=true}
  ctl.update();const fl=Math.max(1,H(cam.position.x,-cam.position.z)+1.6);if(cam.position.y<fl){cam.position.y=fl;cam.lookAt(ctl.target);dirty=true}if(dirty){dibuja();place();dirty=false}})();
