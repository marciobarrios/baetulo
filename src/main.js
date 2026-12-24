import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import P from '../data/plan.json';
import T from '../data/terrain.json';
import M from '../data/modern.json';
import {cargar,planta,aMundo} from './casa.js';
import {crearPaseo} from './paseo.js';

const EV=['#d9982b','#3f8f95','#b9b4ab'];
const C={wall:'#eadfca',wall2:'#dcc9a8',ocre:'#c98f5a',roof:'#b5583a',roof2:'#a64d33',stone:'#cfc5b1',stone2:'#b9ae99',street:'#9b9284',court:'#8fa06a',pave:'#d8cfbd',water:'#6fa9b3',pine:'#4f6b3a',trunk:'#6d5138',city:'#a8a07a'};
const col=(()=>{const m={};return h=>m[h]??=new THREE.Color(h)})();
let seed=7;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
const R=(a,b)=>a+(b-a)*rnd();
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};

function H(u,v){
  const a=Math.min(T.nu-1.001,Math.max(0,(u-T.u0)/T.step)),b=Math.min(T.nv-1.001,Math.max(0,(v-T.v0)/T.step));
  const i=a|0,j=b|0,f=a-i,g=b-j,z=(p,q)=>T.z[q*T.nu+p];
  const h=(z(i,j)*(1-f)+z(i+1,j)*f)*(1-g)+(z(i,j+1)*(1-f)+z(i+1,j+1)*f)*g;
  return h+(-4-h)*smooth(-212,-258,v)*(v<-212?1:0);
}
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
const RU=P.recinto.u,RV=P.recinto.v,edge=(s,lo,hi,dir)=>{const o=[];let a=lo;for(const x of[...s].sort((p,q)=>p.c-q.c)){o.push([a,x.c-x.w/2]);a=x.c+x.w/2}o.push([a,hi]);return o};
const cols=edge(P.cardines,-RU+4,RU-4),rows=edge(P.decumani,-RV+4,RV-4).reverse();
const hit=(r,[a,b,c,d])=>r[0]<c&&r[2]>a&&r[1]<d&&r[3]>b;
const TH=[-88,-111,-49,-65],BA=[57,-166,77.5,-117];
cols.forEach(([u0,u1],i)=>rows.forEach(([v0,v1],j)=>{
  if(j===5&&(i===2||i===3))return;                       // foro
  const g=.25;
  if(j===3&&(i===3||i===4)){                             // casas excavadas
    const L=i===3?'volumen':'casas';on(L,i===3?'dofins':'heura');const y=v1-28;
    if(i===3)domus(u0+g,y,u1-g,v1-g,false);else domus(u0+g,y,u0+22+ (u1-u0-22),v1-g,true);
    on(L,'casa');small(u0+g,v0+g,(u0+u1)/2-g,y-g);small((u0+u1)/2+g,v0+g,u1-g,y-g);return}
  if(j<5){on('casas','casa');const m=v0+(v1-v0)*R(.42,.58);domus(u0+g,v0+g,u1-g,m-g,rnd()<.5);domus(u0+g,m+g,u1-g,v1-g,rnd()<.5);return}
  const nv=Math.max(2,Math.round((v1-v0)/13)),mu=u0+(u1-u0)*R(.42,.58);
  for(let k=0;k<nv;k++)for(const[a,b]of[[u0,mu],[mu,u1]]){
    const r=[a+g,v0+(v1-v0)*k/nv+g,b-g,v0+(v1-v0)*(k+1)/nv-g];
    if(hit(r,TH))continue;
    if(i===5&&hit(r,BA)){if(r[2]>80){r[0]=Math.max(r[0],78.2);on('casas','casa');small(...r)}continue}
    const ex=i===4&&((j===7&&r[1]>-168)||(j===6&&k===0));
    on('casas',ex?'tiendas':'casa');small(...r)}
}));

// ---- calles -----------------------------------------------------------
function strip(axis,s,a,b,site,dz){on('calles',site);const n=Math.ceil((b-a)/4),h=s.w>5?C.pave:C.street;
  for(let i=0;i<n;i++){const p=a+(b-a)*i/n,q=a+(b-a)*(i+1)/n;
    for(let k=0;k<2;k++){const l=s.c-s.w/2+s.w*k/2,r=l+s.w/2,f=(x,y)=>axis==='c'?[x,y,H(x,y)+dz]:[y,x,H(y,x)+dz];
      axis==='c'?quad(f(l,p),f(r,p),f(r,q),f(l,q),h):quad(f(l,p),f(l,q),f(r,q),f(r,p),h)}}}
P.cardines.forEach(s=>strip('c',s,-RV+1,RV-1,'calle',.3));
P.decumani.forEach((s,i)=>strip('d',s,i===7?-300:-RU+1,i===7?300:RU-1,'calle',.34));
P.tramos_excavados.forEach(t=>strip(t.eje,(t.eje==='c'?P.cardines:P.decumani)[t.i],t.a,t.b,'callex',.42));
on('calles','calle');for(let v=-64;v<70;v+=4){if(P.decumani.some(d=>Math.abs(d.c-v)<d.w/2+1.5))continue;const z=H(21,v);cyl(20.8,v,.28,z,z+3.4,C.stone,6);box(20.4,v-2,23.2,v+2,z+3.4,z+3.8,C.roof)}

// ---- muralla ----------------------------------------------------------
{const put=(x,y,w,d,h,e,site='muralla')=>{on('muralla',site,e);const g=range(x-w/2,y-d/2,x+w/2,y+d/2);box(x-w/2,y-d/2,x+w/2,y+d/2,g.lo-1.5,g.m+h,C.stone,C.stone2)};
 const G=[['v',-1,-179.8],['v',1,-179.8],['h',-1,19.1],['h',1,19.1]];
 const run=(ax,s,L,off)=>{const n=Math.round(2*L/7.5),d=2*L/n;const gt=G.find(g=>g[0]===ax&&g[1]===s)[2];let k=0;
  for(let i=0;i<n;i++){const t=-L+d*(i+.5);if(Math.abs(t-gt)<7)continue;const ex=ax==='v'&&s===1&&t<-150?0:1;
   ax==='v'?put(s*off,t,2.2,d,6,ex):put(t,s*off,d,2.2,6,1);
   if(i%5===2&&Math.abs(t-gt)>14){k++;on('muralla','muralla',2);const x=ax==='v'?s*(off+2.4):t,y=ax==='v'?t:s*(off+2.4),z=H(x,y);
     k%2?box(x-3,y-3,x+3,y+3,z-2,z+9,C.stone2,C.stone):cyl(x,y,3.2,z-2,z+9,C.stone2,14)}}
  for(const q of[-1,1]){const e=ax==='v'&&s===1&&q===1?0:2,t=gt+q*7,site=ax==='v'&&s===1?'puerta':'muralla';ax==='v'?put(s*(off+1),t,6.5,6.5,10,e,site):put(t,s*(off+1),6.5,6.5,10,e,site)}
  const z=ax==='v'?H(s*off,gt):H(gt,s*off);on('muralla',ax==='v'&&s===1?'puerta':'muralla',2);ax==='v'?box(s*off-1.6,gt-4,s*off+1.6,gt+4,z+5,z+7.5,C.stone,C.stone2):box(gt-4,s*off-1.6,gt+4,s*off+1.6,z+5,z+7.5,C.stone,C.stone2)};
 run('v',-1,RV,RU);run('v',1,RV,RU);run('h',-1,RU,RV);run('h',1,RU,RV)}

// ---- edificios publicos -----------------------------------------------
function temple(u,v,w,d,z){const pd=2.4;box(u-w/2,v-d/2,u+w/2,v+d/2,z-1,z+pd,C.stone,C.pave);
  for(let i=0;i<6;i++)box(u-w/2+1.5,v-d/2-3+i*.5,u+w/2-1.5,v-d/2,z-1,z+.4*(i+1),C.stone);
  const c=z+pd,h=7;box(u-w/2+1.6,v-d/2+7,u+w/2-1.6,v+d/2-.8,c,c+h,C.wall);
  for(let i=0;i<4;i++)for(const y of[-d/2+1,-d/2+4])cyl(u-w/2+1.2+i*(w-2.4)/3,v+y,.5,c,c+h,C.wall,10,.42);
  box(u-w/2+.3,v-d/2+.3,u+w/2-.3,v+d/2-.3,c+h,c+h+1,C.wall);gable(u-w/2+.3,v-d/2+.3,u+w/2-.3,v+d/2-.3,c+h+1,2.4,C.roof,C.wall,'v')}
{const[u0,u1]=[cols[2][0],cols[3][1]],[v0,v1]=rows[5],g=range(u0,v0,u1,v1),z=g.m+.8;on('publicos','foro');box(u0,v0,u1,v1,g.lo-1,z,C.stone2,C.pave);
 on('publicos','foro',2);const por=(a,b,c,d)=>{box(a,b,c,d,z+4,z+4.6,C.roof);};
 por(u0,v0,u0+5,v1);por(u0+5,v1-5,-10,v1);box(u0,v0,u0+.5,v1,z,z+4,C.wall);box(u0,v1-.5,-10,v1,z,z+4,C.wall);
 for(let y=v0+1;y<v1-4;y+=3.6)cyl(u0+4.6,y,.32,z,z+4,C.stone,8);for(let x=u0+8;x<-10;x+=3.6)cyl(x,v1-4.6,.32,z,z+4,C.stone,8);
 on('publicos','templo');temple(3,-40,12,20,z)}
{on('publicos','termas');const g=range(57,-165,77,-117),z=g.m,l=g.lo-1;
 ring(57.3,-141,77.3,-118,60.5,-137.5,74,-121.5,l,z,z+4,.7,C.wall2,C.roof,C.court);
 [[57.3,-149,77.3,-141,6.5],[57.3,-157,77.3,-149,5.6],[57.3,-165,77.3,-157,6.8]].forEach(([a,b,c,d,h])=>{box(a,b,c,d,l,z+h-1.5,C.wall2);
  for(let i=0;i<8;i++){const m=(b+d)/2,r=(d-b)/2,p=k=>[m-Math.cos(k/8*Math.PI)*r,z+h-1.5+Math.sin(k/8*Math.PI)*2.2];const[y0,z0]=p(i),[y1,z1]=p(i+1);
   quad([a,y0,z0],[c,y0,z0],[c,y1,z1],[a,y1,z1],C.stone);tri([a,m,z+h-1.5],[a,y0,z0],[a,y1,z1],C.wall2);tri([c,m,z+h-1.5],[c,y1,z1],[c,y0,z0],C.wall2)}})}
{const U=-63,V=-87.7;on('teatro','teatro');const g=range(U-22,V-22,U+10,V+22),z=g.m-.5,l=g.lo-2,N=28,p=(k,r,h)=>{const a=Math.PI/2+Math.PI*k/N;return[U+Math.cos(a)*r,V+Math.sin(a)*r,h]};
 const rs=[7.5,...Array.from({length:12},(_,i)=>8.6+i*1.03),22];
 for(let k=0;k<N;k++){for(let i=0;i<rs.length-1;i++){const h=z+.6+i*.62;quad(p(k,rs[i],h),p(k,rs[i+1],h),p(k+1,rs[i+1],h),p(k+1,rs[i],h),i%4===3?C.stone2:C.stone);
   quad(p(k,rs[i],i?h-.62:l),p(k,rs[i],h),p(k+1,rs[i],h),p(k+1,rs[i],i?h-.62:l),C.stone2)}
  const T_=z+.6+12*.62+1.2;quad(p(k,22,l),p(k+1,22,l),p(k+1,22,T_),p(k,22,T_),C.wall2);tri([U,V,z+.1],p(k,7.5,z+.1),p(k+1,7.5,z+.1),C.pave);
 }
 for(const s of[1,-1])for(let i=0;i<rs.length-1;i++){const h=z+.6+i*.62;box(U-.1,Math.min(s*rs[i],s*rs[i+1])+V,U+.4,Math.max(s*rs[i],s*rs[i+1])+V,l,h,C.stone2)}
 on('teatro','teatro',2);box(U+.4,V-20,U+7,V+20,l,z+.9,C.stone2,C.pave);box(U+7,V-20,U+12.5,V+20,l,z+8.5,C.wall2);gable(U+7,V-20,U+12.5,V+20,z+8.5,1.3,C.roof,C.wall2,'v');
 for(let i=-4;i<=4;i++)if(i)cyl(U+5.8,V+i*4,.4,z+.9,z+7,C.stone,8)}

// ---- vegetacion -------------------------------------------------------
on('vegetacion','arbol');for(let i=0,n=0;n<230&&i<4000;i++){const u=R(-320,320),v=R(-205,325);if((Math.abs(u)<142&&Math.abs(v)<216)||Math.abs(v+179.8)<8)continue;n++;const z=H(u,v),h=R(4,8);cyl(u,v,.25,z-.5,z+h,C.trunk,5);cyl(u,v,R(2,3.4),z+h-.4,z+h+R(1.2,2),C.pine,8,1)}

// ---- escena -----------------------------------------------------------
const el=document.getElementById('v'),scene=new THREE.Scene();scene.background=col('#cfdde0');scene.fog=new THREE.Fog('#cfdde0',700,1500);
const ren=new THREE.WebGLRenderer({antialias:true,canvas:el,preserveDrawingBuffer:true});ren.setPixelRatio(Math.min(2,devicePixelRatio));ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFShadowMap;
const cam=new THREE.PerspectiveCamera(38,1,.5,3000),ctl=new OrbitControls(cam,el);ctl.enableDamping=true;ctl.maxPolarAngle=1.8;ctl.minDistance=12;ctl.maxDistance=900;
scene.add(new THREE.HemisphereLight('#e9f1f5','#a08d6c',1.5));const sun=new THREE.DirectionalLight('#fff0d8',2.7);sun.position.set(-190,260,240);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);Object.assign(sun.shadow.camera,{left:-280,right:280,top:280,bottom:-280,near:20,far:800});sun.shadow.bias=-.0006;sun.shadow.normalBias=.35;scene.add(sun);
ren.shadowMap.autoUpdate=false;ren.shadowMap.needsUpdate=true;
const hueco={value:new THREE.Vector4(1,1,0,0)}; // solar de la casa: ahí no se dibuja el terreno
const model=new THREE.Group();model.name='Baetulo';scene.add(model);
const mat=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),meshes={};
for(const[k,b]of Object.entries(B)){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(b.pos,3));
  const nat=new THREE.Float32BufferAttribute(b.nat,3),ev=new THREE.Float32BufferAttribute(b.ev,3);g.setAttribute('color',ev);g.computeVertexNormals();
  const m=new THREE.Mesh(g,mat);m.name=k;m.castShadow=k!=='calles';m.receiveShadow=true;m.userData={};meshes[k]=m;m._=({nat,ev,id:b.id});model.add(m)}
{const s=4,nu=168,nv=184,g=new THREE.PlaneGeometry(672,736,nu,nv);g.rotateX(-Math.PI/2);g.translate(0,0,32);const p=g.attributes.position,c=[];
 for(let i=0;i<p.count;i++){const u=p.getX(i),v=-p.getZ(i),h=H(u,v);p.setY(i,h);const inside=Math.abs(u)<RU&&Math.abs(v)<RV,q=new THREE.Color(inside?'#b3a888':h<1.6?'#dccda6':'#a9ab7c');const n=1+.05*Math.sin(u*.21+v*.13)*Math.sin(v*.17);c.push(q.r*n,q.g*n,q.b*n)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.computeVertexNormals();const tm=new THREE.MeshLambertMaterial({vertexColors:true});
 tm.onBeforeCompile=s=>{s.uniforms.hueco=hueco;s.vertexShader='varying vec2 vSuelo;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSuelo=vec2(position.x,-position.z);');
  s.fragmentShader='uniform vec4 hueco;varying vec2 vSuelo;\n'+s.fragmentShader.replace('void main() {','void main() {\nif(all(greaterThan(vSuelo,hueco.xy))&&all(lessThan(vSuelo,hueco.zw)))discard;')};
 const m=new THREE.Mesh(g,tm);m.name='terreno';m.receiveShadow=true;model.add(m);meshes.terreno=m}
const sea=new THREE.Mesh(new THREE.PlaneGeometry(4000,2400),new THREE.MeshLambertMaterial({color:'#5f97a6'}));sea.rotation.x=-Math.PI/2;sea.position.set(0,.2,1405);scene.add(sea);
const lines=(ps,color,dz,o=1)=>{const a=[];for(const p of ps)for(let i=0;i<p.length-1;i++){const n=Math.max(1,Math.ceil(Math.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1])/8));for(let k=0;k<n;k++)for(const t of[k/n,(k+1)/n]){const u=p[i][0]+(p[i+1][0]-p[i][0])*t,v=p[i][1]+(p[i+1][1]-p[i][1])*t;a.push(u,H(u,v)+dz,-v)}}
  const m=new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(a,3)),new THREE.LineBasicMaterial({color,depthTest:false,transparent:true,opacity:o}));m.renderOrder=5;scene.add(m);return m};
const clip=M.map(s=>({...s,p:s.p}));
const modern=new THREE.Group();modern.add(lines(clip.filter(s=>!s.b).map(s=>s.p.filter(p=>Math.abs(p[0])<335&&p[1]>-395&&p[1]<335)),'#1d4ed8',1,.75),lines(clip.filter(s=>s.b).map(s=>s.p),'#b91c4b',1));modern.children.forEach(c=>modern.add(c));scene.add(modern);modern.visible=false;
const digs=lines(P.excavaciones.map(([a,b,c,d])=>[[a,b],[c,b],[c,d],[a,d],[a,b]]),'#7a3f00',1);digs.visible=false;

// ---- interfaz ---------------------------------------------------------
const $=s=>document.querySelector(s),info=$('#info'),labels=[];
const evn=['Excavado','Deducido','Inventado'];
function show(id,e){const s=P.sitios[id];if(!s)return;info.innerHTML='';const add=(t,x,c)=>{const n=document.createElement(t);n.textContent=x;if(c)n.className=c;info.append(n);return n};
  add('h2',s.t);const b=add('p',evn[e??s.e],'ev');b.style.setProperty('--c',EV[e??s.e]);add('p',s.x);add('p','Fuente: '+s.f.split(', ').map(k=>P.fuentes[k]??k).join('; '),'src');if(id==='dofins'&&!paseo.activo){const n=add('button','Entrar en la casa','ir');n.onclick=()=>entrar()}info.hidden=false}
const mk=(t,p,id,cls='')=>{const b=document.createElement(id?'button':'span');b.className='lb '+cls;b.textContent=t;if(id)b.onclick=()=>show(id);$('#labels').append(b);const h=(id==='foro'||!id)?6:15;labels.push({b,cls,id,p:new THREE.Vector3(p[0],H(...p)+h,-p[1])})};
for(const k of['templo','teatro','termas','dofins','foro','puerta','heura','tiendas','muralla'])mk(P.sitios[k].t,P.sitios[k].p,k);
mk('Hoy: Santa Maria',[5,-40],null,'now');mk('Hoy: Museu de Badalona',[72,-152],null,'now');
let mode='ev',casa=null;
function setMode(m){mode=m;for(const x of Object.values(meshes))if(x._)x.geometry.setAttribute('color',x._[m]);document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===m));$('#legend').hidden=m!=='ev';casa?.modo(m);dirty=true}
let dirty=true,fly=null;
const views={aire:[[-250,300,430],[0,8,10]],mar:[[70,42,430],[8,14,20]],foro:[[-75,62,130],[-15,17,42]],calle:[[18,H(18,-166)+2.6,166],[18.6,H(18.6,-100)+3,100]],casa:[[-34,66,8],[-1,27,-49]]};
function go(k,now){if(paseo.activo)salir(true);const[a,b]=views[k],asp=cam.aspect<1&&k!=='calle'?1.7:1,t=new THREE.Vector3(...b),p=new THREE.Vector3(...a).sub(t).multiplyScalar(asp).add(t);
  if(now||matchMedia('(prefers-reduced-motion: reduce)').matches){cam.position.copy(p);ctl.target.copy(t);ctl.update();dirty=true}else fly={t0:performance.now(),a:cam.position.clone(),b:p,c:ctl.target.clone(),d:t}}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>setMode(b.dataset.mode));
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view));
const layer={casas:meshes.casas,teatro:meshes.teatro,moderno:modern,digs};
document.querySelectorAll('[data-layer]').forEach(b=>b.onchange=()=>{if(b.dataset.layer!=='labels')layer[b.dataset.layer].visible=b.checked,casas();else $('#labels').hidden=!b.checked;dirty=true});
// De lejos las tejas de la casa son más pequeñas que un píxel y parpadean: se dibuja solo su volumen.
let detalle=false;const centro=new THREE.Vector3(-1,27,-49);
function verDetalle(d=paseo.activo||cam.position.distanceTo(centro)<(detalle?160:150)){d=!!casa&&d;if(d!==detalle){detalle=d;casas();dirty=true}}
function casas(){const v=meshes.casas.visible;meshes.volumen.visible=v&&!detalle;if(casa)casa.grupo.visible=v&&detalle;hueco.value.set(...(detalle&&v?planta.map((x,i)=>x+(i<2?.3:-.3)):[1,1,0,0]));ren.shadowMap.needsUpdate=true}
function glb(){return new Promise((ok,no)=>new GLTFExporter().parse(model,ok,no,{binary:true,onlyVisible:false}))}
window.__glb=async()=>{const b=new Uint8Array(await glb());let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode(...b.subarray(i,i+32768));return btoa(s)};

const db=$('#glb');if(db)db.onclick=async()=>{const u=URL.createObjectURL(new Blob([await glb()],{type:'model/gltf-binary'}));const a=document.createElement('a');a.href=u;a.download='baetulo-volumenes.glb';a.click();setTimeout(()=>URL.revokeObjectURL(u),4000)};
const ray=new THREE.Raycaster();let dn=null;
el.addEventListener('pointerdown',e=>dn=paseo.activo?null:[e.clientX,e.clientY]);
el.addEventListener('pointerup',e=>{if(!dn||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>5)return;const r=el.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam);
  tocar(ray)});
function tocar(ray){const h=ray.intersectObjects([...Object.values(meshes).filter(m=>m.visible),...(casa?.visibles()??[])]).find(h=>h.object!==meshes.terreno||!enSolar(h.point));
  if(!h){info.hidden=true;return}
  const suelo=h.face.normal.clone().transformDirection(h.object.matrixWorld);if(paseo.activo&&Math.abs(suelo.y)>.8&&h.point.y<cam.position.y-.6&&!cubre(h)){info.hidden=true;return h.point}
  const oc=casa&&h.object.userData.id?casa.objeto(h):null;if(oc){showCasa(oc);return}
  if(!h.object._){info.hidden=true;return}
  const o=h.object._,c=new THREE.Color().fromArray(o.ev.array,h.faceIndex*9);let e_=0,bd=9;EV.forEach((x,i)=>{const q=col(x),k=c.r/q.r,d=Math.abs(c.g/q.g-k)+Math.abs(c.b/q.b-k);if(d<bd){bd=d;e_=i}});show(o.id[h.faceIndex],e_)}
const enSolar=(p,m=0)=>{const s=hueco.value;return p.x>s.x+m&&p.x<s.z-m&&-p.z>s.y+m&&-p.z<s.w-m};
const cubre=h=>h.object.userData.id&&!h.object.userData.grande; // muebles y objetos: se consultan, no se pisan

// ---- la Casa dels Dofins ----------------------------------------------
const FOTO={'Mosaico de los delfines':'Dibujo calcado de una foto de Enric (Wikimedia Commons), CC BY-SA 4.0, modificada.','Tablino (2)':'Dibujo simplificado a partir de una foto de Enric (Wikimedia Commons), CC BY-SA 4.0.'};
function showCasa(o){const s=P.sitios.dofins;show('dofins',o.e);info.querySelector('h2').textContent=o.nombre;info.querySelectorAll('p')[1].textContent='Casa dels Dofins. '+['Documentado en la excavación; el color y el acabado son una interpretación.','No se conserva, pero se deduce de los restos o de casas parecidas.','Sin restos que lo confirmen: puesto para completar la escena.'][o.e];
  info.querySelector('.src').textContent='Fuente: '+(o.e===2?'ninguna':P.fuentes[s.f])+(FOTO[o.nombre]?'. '+FOTO[o.nombre]:'');info.querySelector('.ir')?.remove()}
const ZP=-.8,SALAS={ // píxeles de la planta publicada: dónde se está y hacia dónde se mira
  puerta:[[295,752,.1],[573,752,1.5]],atrio:[[372,792,0],[573,735,1.35]],tablino:[[684,756,0],[480,748,.9]],triclinio:[[520,608,0],[400,520,.9]],
  oecus:[[700,990,ZP],[600,840,ZP+1.3]],peristilo:[[717,1335,ZP],[668,1006,.5]],patio:[[1055,800,-.12],[860,600,.4]]};
const paseo=crearPaseo({cam,el,suelo:(x,z)=>enSolar({x,z})?null:H(x,-z)+.42,
  // dentro del solar basta con la casa; en la calle cuenta todo
  solidos:(x,z)=>[...(casa?.solidos()??[]),...(enSolar({x,z},1)?[]:['casas','volumen','publicos','muralla','teatro']).map(k=>meshes[k]).filter(m=>m.visible)],
  obstaculos:()=>casa?.obstaculos()??[],
  alPisar:h=>{const o=h&&casa?.objeto(h);$('#aqui').textContent=o?o.nombre+' · '+evn[o.e].toLowerCase():'Calle'},alTocar:tocar});
async function entrar(sala='puerta'){const b=$('#entrar');b.disabled=true;try{await lista}finally{b.disabled=false}if(!casa)return;verDetalle(true);
  if(!meshes.casas.visible)$('[data-layer=casas]').click();
  fly=null;ctl.enabled=false;info.hidden=true;cam.fov=68;cam.near=.08;cam.updateProjectionMatrix();document.body.classList.add('dentro');$('#casa').hidden=false;$('#ctl').open=false;if(mode==='ev')setMode('nat');
  const[a,b_]=SALAS[sala];paseo.entrar(aMundo(...a),aMundo(...b_));dirty=true}
function salir(quieto){paseo.salir();ctl.enabled=true;cam.fov=38;cam.near=.5;cam.updateProjectionMatrix();document.body.classList.remove('dentro');$('#casa').hidden=true;info.hidden=true;if(!quieto){go('casa',true)}dirty=true}
document.querySelectorAll('.creditos').forEach(b=>b.onclick=()=>$('#creditos').showModal());
$('#entrar').onclick=()=>entrar();$('#salir').onclick=()=>salir();
document.querySelectorAll('[data-sala]').forEach(b=>b.onclick=()=>entrar(b.dataset.sala));
const fases=()=>document.querySelectorAll('[data-fase]').forEach(b=>b.setAttribute('aria-pressed',casa.estado.fase===+b.dataset.fase));
document.querySelectorAll('[data-fase]').forEach(b=>b.onclick=()=>lista.then(()=>{if(!casa)return;casa.poner('fase',+b.dataset.fase);fases();dirty=true}));
$('#tejado').onchange=e=>lista.then(()=>{if(!casa)return;casa.poner('techo',e.target.checked);ren.shadowMap.needsUpdate=true;dirty=true});
addEventListener('keydown',e=>{if(e.key==='Escape'&&paseo.activo&&!$('#creditos').open)salir()});
const lista=new Promise(r=>setTimeout(r,60)).then(()=>cargar(EV,ren.capabilities.getMaxAnisotropy())).then(c=>{casa=c;scene.add(c.grupo);c.modo(mode);c.poner('techo',$('#tejado').checked);casas();fases();dirty=true})
  .catch(e=>{console.error(e);$('#entrar').textContent='No se ha podido cargar la casa'});
window.__app={setMode,go,cam,ren,labels,entrar,salir,lista,paseo};
function size(){const w=el.parentElement.clientWidth,h=el.parentElement.clientHeight;ren.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();dirty=true}
if(el.parentElement.clientWidth<561)$('#ctl').open=$('#casa').open=false;new ResizeObserver(size).observe(el.parentElement);size();go('aire',true);setMode('ev');ctl.addEventListener('change',()=>dirty=true);ctl.addEventListener('start',()=>fly=null);
const q=new THREE.Vector3();
function place(){if(paseo.activo)return;const w=el.clientWidth,h=el.clientHeight,used=[];for(const l of labels){q.copy(l.p).project(cam);const x=(q.x+1)/2*w,y=(1-q.y)/2*h,bw=l.b.textContent.length*7.2+18;
  let on=q.z<1&&x>0&&x<w&&y>0&&y<h&&(l.cls==='now'?modern.visible:!(l.id==='teatro'&&!meshes.teatro.visible));const r=[x-bw/2,y-28,x+bw/2,y];if(on&&used.some(u=>r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]))on=false;if(on)used.push(r);
  l.b.style.visibility=on?'visible':'hidden';l.b.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`}}
let antes=performance.now();
(function loop(){requestAnimationFrame(loop);const t=performance.now(),dt=Math.min(.05,(t-antes)/1000);antes=t;verDetalle();if(paseo.activo){if(paseo.avanza(dt)||dirty){ren.render(scene,cam);dirty=false}return}if(fly){const k=Math.min(1,(performance.now()-fly.t0)/1100),s=k*k*(3-2*k);cam.position.lerpVectors(fly.a,fly.b,s);ctl.target.lerpVectors(fly.c,fly.d,s);if(k===1)fly=null;dirty=true}
  ctl.update();const fl=Math.max(1,H(cam.position.x,-cam.position.z)+1.6);if(cam.position.y<fl){cam.position.y=fl;cam.lookAt(ctl.target);dirty=true}if(dirty){ren.render(scene,cam);place();dirty=false}})();
