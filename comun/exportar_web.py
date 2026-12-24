"""Prepara un edificio para la página: funde la geometría, precalcula la luz con Cycles y escribe ../web/.
blender -b casa-dofins.blend -P ../comun/exportar_web.py -- [lado del mapa de luz=3072] [muestras=160] [tono]
Con «tono» no recalcula la luz: solo vuelve a codificar la última, guardada en .luz.npz junto al .blend.

Salida: casa.bin.gz (geometría), casa.json (índice), luz.webp (mapa de luz) y tex/*.webp; con otro .blend, sus nombres (ver EDIFICIOS).
Superficies grandes -> mapa de luz; tejas, plantas y objetos pequeños -> luz por vértice."""
import bpy, bmesh, json, gzip, math, os, sys, time
import numpy as np
from mathutils import Vector
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
LADO=int(arg[0]) if arg else 3072; SPP=int(arg[1]) if len(arg)>1 else 160; TONO='tono' in arg
AQ=os.path.dirname(bpy.data.filepath); RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); WEB=os.path.join(RAIZ,'web')
TXS=[os.path.join(RAIZ,d,'texturas') for d in('casa-dofins','termas','casa-heura')]; textura=lambda f:next(p for p in(os.path.join(d,f) for d in TXS) if os.path.exists(p))
# giro nulo: solo se traslada. d: edificio -> ciudad (u,v,altura); centro: origen de los vértices, para que quepan en 16 bits
EDIFICIOS={'casa-dofins':dict(sale='casa',luz='luz',d=(-17.96,70.39,28.2),centro=(16.1,-20.4)), # centrada en su manzana; el atrio, a la altura de la calle de la entrada
           'termas':dict(sale='termas',luz='termas-luz',exp=.19,d=(57.3,-165.5,12.0),centro=(10,15),planta=(0,20,0,30.2),bajo=-.45),
           'casa-heura':dict(sale='heura',luz='heura-luz',exp=.21,d=(23.2,30.15,27.75),centro=(14.3,19.85),planta=(0,28.6,0,39.7),bajo=-.4)}
NOMBRE=os.path.splitext(os.path.basename(bpy.data.filepath))[0]; ED=EDIFICIOS[NOMBRE]; CASA=NOMBRE=='casa-dofins'
WEB=os.path.normpath(WEB); os.makedirs(WEB+'/tex',exist_ok=True)
S=bpy.context.scene; VL=bpy.context.view_layer
K=22.9; X=lambda p:(p-348)/K; Y=lambda p:-(p-490)/K
DU,DV,DZ=ED['d']; CXX,CYY=ED['centro']
SOL=Vector((-190,-240,260)).normalized() # el mismo sol que src/main.js
C=bpy.data.collections
for c in C: c.hide_render=c.hide_viewport=False
fase={o.name:(1 if o.name in C['Fase 1'].objects else 2 if o.name in C['Fase 2'].objects else 0) for o in bpy.data.objects}
techo={o.name for o in bpy.data.objects if o.name in C['Cubiertas'].objects or o.name.startswith(('Viga','Brochal','Arquitrabe'))}
for o in list(C['Entorno'].objects): bpy.data.objects.remove(o)
for k in C: k.hide_render=False
# ---------- cimientos: tapan el desnivel entre la casa y la calle
PIEDRA=bpy.data.materials['Zócalo de piedra']; PIEDRA['esc']=PIEDRA['esc']
def bloque(n,x0,x1,y0,y1,z0,z1):
    V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(PIEDRA)
    o=bpy.data.objects.new(n,me); o['evidencia']=2; S.collection.objects.link(o); fase[o.name]=0; return o
if CASA:
    g=.28; w=.56; xa,xb,ya,yb=X(353)-g,X(1081)+g,Y(1419)-g,Y(495)+g; ym=Y(874)-g; yh=Y(860)-g
    bloque('Cimiento',xa,xb,yb-w,yb,-3,-.3)
    bloque('Cimiento',xa,xa+w,ym,yb-w,-3,-.3); bloque('Cimiento',xa,xa+w,ya+w,ym,-3,-1.1)
    bloque('Cimiento',xb-w,xb,yh,yb-w,-3,-.42); bloque('Cimiento',xb-w,xb,ya+w,yh,-3,-1.1)
    bloque('Cimiento',xa,xb,ya,ya+w,-3,-1.1)
else: xa,xb,ya,yb=ED['planta'] # las fachadas ya bajan hasta la calle
# ---------- terreno real alrededor (solo para la luz rebotada)
T=json.load(open(os.path.join(RAIZ,'data','terrain.json')))
def H(u,v):
    a,b=(u-T['u0'])/T['step'],(v-T['v0'])/T['step']; i,j=int(a),int(b); f,h=a-i,b-j; z=lambda p,q:T['z'][q*T['nu']+p]
    return (z(i,j)*(1-f)+z(i+1,j)*f)*(1-h)+(z(i,j+1)*(1-f)+z(i+1,j+1)*f)*h
V=[];F=[]
xs=[xa-12,xa-6,xa+.1]+[xa+i*4 for i in range(1,99) if xa+i*4<xb-.1]+[xb-.1,xb+6,xb+12]; ys=[ya-12,ya-6,ya+.1]+[ya+i*4 for i in range(1,99) if ya+i*4<yb-.1]+[yb-.1,yb+6,yb+12]
for y in ys: V+=[(x,y,H(x+DU,y+DV)+.3-DZ) for x in xs]
for j in range(len(ys)-1):
    for i in range(len(xs)-1):
        if 2<=i<len(xs)-3 and 2<=j<len(ys)-3: continue
        k=j*len(xs)+i; F.append((k,k+1,k+1+len(xs),k+len(xs)))
me=bpy.data.meshes.new('calle'); me.from_pydata(V,[],F); calle=bpy.data.objects.new('calle',me); S.collection.objects.link(calle)
# ---------- texturas ligeras, con el tinte ya aplicado
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def guarda(px,w,h,f,q):
    im=bpy.data.images.new('t',w,h); im.pixels.foreach_set(np.concatenate([px,np.ones((h,w,1))],2).astype('f').ravel()); im.file_format='WEBP'; im.save(filepath=f,quality=q); bpy.data.images.remove(im)
LADOS={'impluvium.jpg':1450,'tablinum.jpg':1400,'atrio.jpg':1536,'hab5.jpg':1280,'hab3.jpg':1024,'sectile.jpg':1280,'umbral.jpg':1024,'roseta.jpg':1190,'delfines.jpg':1400,'teselado.jpg':840,'heura_5.jpg':1300,'heura_6.jpg':1300,'heura_hiedra.jpg':1072,'heura_rosetas.jpg':1024}
MATS={}
def simple(m):
    """material de cálculo: difuso puro con el mismo color"""
    n=m.name; img,esc,t=m['img'],m['esc'],list(m['tint']); arch=''
    if img:
        arch=os.path.splitext(img)[0]+('' if min(t)==max(t)==1 else '_'+''.join('%02x'%min(255,int(v*100)) for v in t))
        f=f'{WEB}/tex/{arch}.webp'
        if not any(d['tex']==arch for d in MATS.values()):
            im=bpy.data.images.load(textura(img)); w,h=im.size; k=min(1,LADOS.get(img,768)/max(w,h)); im.scale(max(1,round(w*k)),max(1,round(h*k))); w,h=im.size
            p=np.empty(w*h*4,'f'); im.pixels.foreach_get(p); guarda(srgb(np.minimum(lin(p.reshape(h,w,4)[...,:3])*t,1)),w,h,f,80); bpy.data.images.remove(im)
    N=m.node_tree.nodes; N.clear(); L=m.node_tree.links; o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); L.new(d.outputs[0],o.inputs[0]); d.inputs[0].default_value=(*t,1)
    if img: i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f,check_existing=True); u=N.new('ShaderNodeUVMap'); u.uv_map='UV'; L.new(u.outputs[0],i.inputs[0]); L.new(i.outputs[0],d.inputs[0])
    MATS[n]={'tex':arch,'color':None if img else [round(float(srgb(np.array(v))),4) for v in t]}
    if m.get('alfa'): MATS[n]['alfa']=m['alfa']
    if m.get('luce'): MATS[n]['luce']=1; d.inputs[0].default_value=(0,0,0,1)
objs=[o for o in bpy.data.objects if o.type=='MESH' and o is not calle]
esc={m.name:m['esc'] for m in bpy.data.materials if 'esc' in m}
usados={s.material for o in objs for s in o.material_slots}
for m in sorted(usados,key=lambda m:m.name): simple(m)
# ---------- obstáculos para el paseo: cajas de muebles, columnas y objetos con los que se tropieza
CAJAS=[]
FUERA=('Rollo','Jarra','Cuenco','Lucerna','Barra','Cojín','Asa','Copa','Mata','Ábaco','Arquitrabe','Prensa, cuerda','Hortaliza','Bancal','Parterre','Sendero','Agua','Llama','Brasas','Celosía','Cercha','Taquillas, balda','Lienzo','Mango','Estrígil','Pátera','Sandalias','Halterio','Pelota','Ungüentario','Solera','Olla','Trébede','Lar de bronce','Hiedra','Viga','Banco, pie')
for o in objs:
    if not any(o.name in C[c].objects for c in('Mobiliario','Columnas y vigas','Jardin','Fase 1','Fase 2')) or o.name.startswith(FUERA) or '· ' in o.name or o.name in techo: continue
    p=np.array([v.co for v in o.data.vertices]); base=(-.7 if p[:,2].min()<-.45 else 0) if CASA else (ED['bajo'] if p[:,2].min()<-.2 else 0)
    q=p[p[:,2]<base+1.8]
    if o.name.startswith('Cortina'): q=p[p[:,2]<1.6]
    if len(q)<3: continue
    a,b_=q.min(0),q.max(0)
    if b_[2]-base<.25 or (o.name.startswith('Tablazón')): continue
    CAJAS.append([*(round(float(v),2) for v in(a[0]+DU,-(b_[1]+DV),a[2]+DZ,b_[0]+DU,-(a[1]+DV),b_[2]+DZ)),fase[o.name]]) # x0,z0,y0,x1,z1,y1,fase en la escena
CAJAS=[list(t) for t in sorted({tuple(c) for c in CAJAS})]; print(len(CAJAS),'obstáculos')
# ---------- UV, identificador y reparto en grupos
IDS=[]; idx={}; gr={}
GRANDE=lambda o:not o.name.startswith(('Pavimento de opus','Cortina','Corte del muro')) and (any(o.name in C[c].objects for c in('Muros','Suelos','Pinturas')) or o.name.startswith(('Tablazón','Parterre','Sendero','Lacus','Depósito','Cimiento','Mosto','Prensa, plataforma','Calcatorium','Patio, sitio')) or (not CASA and o.name.startswith(('Solera','Cercha','Tepidarium, tra','Caldarium, tra','Caldarium, bóv','Tepidarium, bóv','Coronación','Macizo'))))
PATIO=('Patio (13)','Paso tras el tablino','Patio de la entrada','Hab. 2, muro norte','Fachada de las fauces'); limpio=lambda n:n.rsplit('.',1)[0] if n[-3:].isdigit() and n[-4:-3]=='.' else n
extra=[]
for o in list(objs):
    if o.name.startswith(PATIO):
        c=o.copy(); c.data=o.data.copy(); C['Suelos'].objects.link(c); fase[c.name]=2; extra.append(c); fase[o.name]=1
for o in objs+extra:
    me=o.data; fino=not GRANDE(o); caja=fino and not me.polygons[0].use_smooth and len(me.polygons)<=400
    k=(limpio(o.name),o['evidencia']); 
    if k not in idx: idx[k]=len(IDS); IDS.append(list(k))
    bm=bmesh.new(); bm.from_mesh(me); 
    if caja: bmesh.ops.split_edges(bm,edges=bm.edges)
    bmesh.ops.triangulate(bm,faces=bm.faces); tenia=bm.loops.layers.uv.get('UV'); uv=tenia or bm.loops.layers.uv.new('UV')
    ms=[s.material.name for s in o.material_slots]
    if not tenia:
        for f in bm.faces:
            e=esc[ms[f.material_index]] or 1; n=f.normal; a=max(range(3),key=lambda i:abs(n[i]))
            for l in f.loops: p=l.vert.co; l[uv].uv=((p.y,p.z),(p.x,p.z),(p.x,p.y))[a]; l[uv].uv/=e
    bm.to_mesh(me); bm.free(); me.uv_layers.new(name='LM')
    at=me.attributes.new('ident','INT','FACE'); at.data.foreach_set('value',[idx[k]]*len(me.polygons))
    at=me.attributes.new('techo','INT','FACE'); at.data.foreach_set('value',[int(limpio(o.name) in {limpio(t) for t in techo} and o.name in techo or (o in extra and False))]*len(me.polygons))
    gr.setdefault(('C' if ms[0] in MATS and 'alfa' in MATS[ms[0]] else 'B' if fino else 'A')+str(fase[o.name]),[]).append(o)
G={}
for k,l in gr.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in l: o.hide_set(False); o.select_set(True)
    VL.objects.active=l[0]; bpy.ops.object.join(); G[k]=VL.objects.active; G[k].name=k; print(k,len(G[k].data.polygons),'tri')
# ---------- fuera las caras que nunca se ven: enterradas en otro muro o pegadas a otra superficie
from mathutils.bvhtree import BVHTree
def bvh(ks):
    V=[];F=[]
    for k in ks: d=len(V); V+=[v.co.copy() for v in G[k].data.vertices]; F+=[tuple(i+d for i in p.vertices) for p in G[k].data.polygons]
    return BVHTree.FromPolygons(V,F)
RAYOS=[Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))) for e in(.4,.75,1.15,1.5) for a in(i*math.pi/4+e for i in range(8))]
PUNTOS=[(a+.3,b+.3,5.4-a-b) for a in range(6) for b in range(6-a)]
arbol=bvh(['A0'])
# 'C': superficies transparentes (agua). Reciben luz, pero ni la tapan ni la reflejan
for k in G:
    if k[0]=='C': G[k].visible_diffuse=G[k].visible_shadow=False
for k in [k for k in G if k[0]=='A']:
    me=G[k].data; fuera=[]
    for p in me.polygons:
        v=[me.vertices[i].co for i in p.vertices]; q=p.normal.to_track_quat('Z','Y'); ds=[q@r for r in RAYOS]
        def tapado(o,d):
            c,n,_,l=arbol.ray_cast(o,d); return c is not None and (l<.2 or n.dot(d)>0)
        if all(tapado((v[0]*a+v[1]*b+v[2]*c)/6+p.normal*.0004,d) for a,b,c in PUNTOS for d in ds): fuera.append(p.index)
    print(k,'caras ocultas:',len(fuera),'de',len(me.polygons)); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in fuera],context='FACES'); bm.to_mesh(me); bm.free()
# ---------- mapa de luz
bpy.ops.object.select_all(action='DESELECT')
for k in G:
    if k[0]=='A': G[k].select_set(True); G[k].data.uv_layers['LM'].active=True; VL.objects.active=G[k]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
t=time.time(); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=20/LADO,margin_method='FRACTION',area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print('UV %.0fs'%(time.time()-t))
for k in G:
    if k[0]=='A': u=np.empty(len(G[k].data.loops)*2,'f'); G[k].data.uv_layers['LM'].uv.foreach_get('vector',u); print('LM',k,u.min(),u.max(),G[k].data.uv_layers.active.name,[l.name for l in G[k].data.uv_layers],[l.active_render for l in G[k].data.uv_layers])
def empaqueta(hueco=20):
    """coloca las islas por filas, de más alta a más baja. El empaquetado de Blender dejaba algunas montadas unas en otras"""
    isl=[]
    for k in [k for k in G if k[0]=='A']:
        me=G[k].data; lu=me.uv_layers['LM'].uv; u=np.empty(len(me.loops)*2,'f'); lu.foreach_get('vector',u); u=u.reshape(-1,2); pad=list(range(len(me.polygons))); vis={}
        def raiz(i):
            while pad[i]!=i: pad[i]=pad[pad[i]]; i=pad[i]
            return i
        for p in me.polygons:
            for l in p.loop_indices: c=(me.loops[l].vertex_index,*(round(float(x),5) for x in u[l])); pad[raiz(p.index)]=raiz(vis.setdefault(c,p.index))
        g={}
        for p in me.polygons: g.setdefault(raiz(p.index),[]).extend(p.loop_indices)
        for l in g.values():
            q=u[l]-u[l].min(0); q=q[:,::-1]*[1,-1]+[0,q[:,0].max()] if q[:,0].max()>q[:,1].max() else q; isl.append((k,l,q,q.max(0)))
    isl.sort(key=lambda t:-t[3][1])
    def filas(e):
        x=y=hueco/2; alto=0; r=[]
        for *_,d in isl:
            w,h=d*e
            if x+w+hueco/2>LADO: x=hueco/2; y+=alto+hueco; alto=0
            r.append((x,y)); x+=w+hueco; alto=max(alto,h)
        return r if y+alto+hueco/2<=LADO and max(t[3][0] for t in isl)*e+hueco<=LADO else None
    a,b=1.,LADO*20.
    for _ in range(40): m=(a+b)/2; a,b=(m,b) if filas(m) else (a,m)
    U={k:np.empty((len(G[k].data.loops),2),'f') for k in G if k[0]=='A'}
    for (k,l,q,_),o in zip(isl,filas(a)): U[k][l]=(q*a+o)/LADO
    for k,u in U.items(): G[k].data.uv_layers['LM'].uv.foreach_set('vector',u.ravel())
    k,l,q,_=isl[0]; c=[G[k].data.vertices[G[k].data.loops[i].vertex_index].co for i in l[:2]]; print(len(isl),'islas, %.1f px por metro'%(np.linalg.norm(q[0]-q[1])*a/(c[0]-c[1]).length))
empaqueta()
# el bisel del zócalo es demasiado fino para el mapa: toma la luz del borde de la cara que tiene debajo
# (los tres vértices, de un mismo triángulo: si saltan de isla, el bisel se hornea en diagonal encima de otras)
from mathutils.geometry import closest_point_on_tri, barycentric_transform
me=G['A0'].data; lu=me.uv_layers['LM'].uv; zoc={i for i,(n,_) in enumerate(IDS) if n.endswith('· zócalo')}; ids=me.attributes['ident'].data
lados=[(p.normal.copy(),[me.vertices[v].co.copy() for v in p.vertices],[lu[l].vector.to_3d() for l in p.loop_indices]) for p in me.polygons if ids[p.index].value in zoc and abs(p.normal.z)<.1]; hechos=0
for p in me.polygons:
    if ids[p.index].value not in zoc or not .5<p.normal.z<.9: continue
    fuera=Vector((p.normal.x,p.normal.y,0)).normalized(); co=[me.vertices[v].co for v in p.vertices]; zm=min(c.z for c in co); arr=max(c.z for c in co)
    bs=[c if c.z<(zm+arr)/2 else c+fuera*.03-Vector((0,0,.03)) for c in co]; med=sum(bs,Vector())/3
    d,t,u=min((((closest_point_on_tri(med,*t)-med).length,t,u) for n,t,u in lados if n.dot(fuera)>.9),key=lambda q:q[0])
    for l,b in zip(p.loop_indices,bs): lu[l].vector=barycentric_transform(closest_point_on_tri(b,*t),*t,*u).to_2d(); hechos+=1
print('vértices de bisel:',hechos)
CACHE=os.path.join(AQ,'.luz.npz')
if not TONO:
    im=bpy.data.images.new('luz',LADO,LADO,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in usados:
        N=m.node_tree.nodes; i=N.new('ShaderNodeTexImage'); i.image=im; u=N.new('ShaderNodeUVMap'); u.uv_map='LM'; m.node_tree.links.new(u.outputs[0],i.inputs[0]); N.active=i
    s=bpy.data.objects['Sol']; s.rotation_euler=SOL.to_track_quat('Z','Y').to_euler()
    sk=next(n for n in S.world.node_tree.nodes if n.type=='TEX_SKY'); sk.sun_elevation=math.asin(SOL.z); sk.sun_rotation=math.atan2(SOL.x,SOL.y)
    S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_adaptive_sampling=False; S.cycles.max_bounces=8; S.cycles.diffuse_bounces=6; S.cycles.sample_clamp_indirect=6 # el muestreo adaptativo da por negros los rincones a los que tarda en llegar la luz
    b=S.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=9; b.margin_type='EXTEND' # el otro modo copia la luz de la cara vecina: negra en las juntas
    b.use_clear=False
    res={}
    for f in(1,2):
        if not any(k[1]==str(f) for k in G) and f==2: continue
        for k in G: G[k].hide_render=k[1] not in('0',str(f))
        for k in [k for k in G if k[1]==str(f) or (f==1 and k[1]=='0')]:
            o=G[k]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); VL.objects.active=o; t=time.time()
            if k[0]!='A': a=o.data.color_attributes.new('Luz','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a; b.target='VERTEX_COLORS'
            else: b.target='IMAGE_TEXTURES'
            bpy.ops.object.bake(type='DIFFUSE'); print(k,'%.0fs'%(time.time()-t),flush=True)
            if k[0]!='A': v=np.empty(len(o.data.vertices)*4,'f'); o.data.color_attributes['Luz'].data.foreach_get('color',v); res[k]=v.reshape(-1,4)[:,:3]
    v=np.empty(LADO*LADO*4,'f'); im.pixels.foreach_get(v); print('px',v.reshape(-1,4).max(0)); res['lm']=v.reshape(LADO,LADO,4)[...,:3].astype('f2'); np.savez(CACHE,**res)
R=np.load(CACHE)
def limpia(a):
    """quita el ruido con OpenImageDenoise, a través del compositor"""
    h,w=a.shape[:2]; f=os.path.join(bpy.app.tempdir,'luz'); im=bpy.data.images.new('ruido',w,h,float_buffer=True); im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1),'f')],2).ravel()); im.file_format='OPEN_EXR'; im.filepath_raw=f+'_in.exr'; im.save()
    s=bpy.data.scenes.new('limpia'); s.camera=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(s.camera); s.render.engine='BLENDER_WORKBENCH'; s.render.resolution_x,s.render.resolution_y=w,h
    t=bpy.data.node_groups.new('limpia','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); s.compositing_node_group=t; s.render.use_compositing=True
    i=t.nodes.new('CompositorNodeImage'); i.image=bpy.data.images.load(f+'_in.exr'); i.image.colorspace_settings.name='Non-Color'; d=t.nodes.new('CompositorNodeDenoise'); o=t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0],d.inputs['Image']); t.links.new(d.outputs[0],o.inputs[0])
    s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'; s.render.filepath=f+'_out.exr'
    bpy.ops.render.render(write_still=True,scene='limpia'); r=bpy.data.images.load(f+'_out.exr'); r.colorspace_settings.name='Non-Color'; v=np.empty(w*h*4,'f'); r.pixels.foreach_get(v); return v.reshape(h,w,4)[...,:3]
# ---------- tono: comprime la diferencia entre sol e interior, como hace el ojo al entrar
REF,EXP=3.2,ED.get('exp',.25)
def tono(c):
    c=np.maximum(c.astype('f'),0); l=c@np.array([.2126,.7152,.0722],'f')+1e-6
    return srgb(np.clip((c/l[...,None]*.5+.5)*((l/REF)**EXP)[...,None],0,1))
crudo=R['lm'].astype('f'); lm=limpia(np.sqrt(np.maximum(crudo,0)))**2 # en raíz: así una isla soleada no contagia a la oscura de al lado
print('limpieza, media antes y después',crudo.mean(),lm.mean()); print('luz p1/p50/p99',np.percentile(lm[lm.sum(-1)>0],(1,50,99)))
q=tono(lm); 
guarda(q,q.shape[1],q.shape[0],f"{WEB}/{ED['luz']}.webp",82)
# ---------- geometría
P=[]; D=[]; off=0; CORTE=[i for i,(n,_) in enumerate(IDS) if n=='Corte del muro'] # nunca les da la luz: tono fijo
def mete(a):
    global off
    b=a.tobytes(); b+=b'\0'*(-len(b)%4); D.append(b); o=off; off+=len(b); return o
def planos(a): return a
for k in sorted(G):
    me=G[k].data; n=len(me.polygons); L=np.empty(n*3,'i'); me.loops.foreach_get('vertex_index',L); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    uv=np.empty(n*6,'f'); me.uv_layers['UV'].uv.foreach_get('vector',uv); uv=uv.reshape(-1,2); l2=np.empty(n*6,'f'); me.uv_layers['LM'].uv.foreach_get('vector',l2); l2=l2.reshape(-1,2)
    ide,te,mi=(np.empty(n,'i') for _ in range(3)); me.attributes['ident'].data.foreach_get('value',ide); me.attributes['techo'].data.foreach_get('value',te); me.polygons.foreach_get('material_index',mi)
    vis=np.ones(n,bool)
    if k[0]=='A': # fuera las caras a las que no llega nada de luz: están enterradas o tapadas
        t3=l2.reshape(-1,3,2); mx=np.zeros(n)
        for a in range(8):
            for b in range(8-a): w=np.array([a+.33,b+.33,7.34-a-b])/8; q=np.clip((np.einsum('fij,i->fj',t3,w)*len(crudo)).astype(int),0,len(crudo)-1); mx=np.maximum(mx,crudo[q[:,1],q[:,0]].max(-1))
        a3=np.empty(n,'f'); me.polygons.foreach_get('area',a3); lado=np.stack([np.linalg.norm(co[L.reshape(-1,3)[:,i]]-co[L.reshape(-1,3)[:,i-1]],axis=1) for i in range(3)],1).max(1)
        vis=(mx>1e-5)|(2*a3/lado<.08) # las muy finas pueden no tener ni un píxel: no se tocan
        print(k,'caras ocultas quitadas:',int((~vis).sum()),'de',n)
    for m in np.unique(mi):
        for h in(0,1):
            f=np.where((mi==m)&(te==h)&vis)[0]
            if not len(f): continue
            c=(f[:,None]*3+np.arange(3)).ravel(); M=MATS[me.materials[m].name]; p=co[L[c]]
            q3=np.stack([(p[:,0]-CXX)*1000,p[:,2]*1000,-(p[:,1]-CYY)*1000],1).round().astype('<i2') # mm, ejes de three.js
            cols=[q3.astype('i4'),np.repeat(ide[f],3)[:,None].astype('i4')]; e=1
            if M['tex']: u=uv[c]; e=float(np.abs(u).max())/32000 or 1; cols.append((u/e).round().astype('i4'))
            else: cols.append(np.zeros((len(c),0),'i4'))
            cols.append((np.clip(l2[c],0,1)*65535).round().astype('i4') if k[0]=='A' else (np.where(np.isin(ide[f],CORTE).repeat(3)[:,None],.8,tono(R[k][L[c]]))*255).round().astype('i4'))
            U,inv=np.unique(np.concatenate(cols,1),axis=0,return_inverse=True); inv=inv.ravel()
            # orden de primera aparición: comprime mejor
            pr=np.full(len(U),len(inv)); np.minimum.at(pr,inv,np.arange(len(inv))); o=np.argsort(pr); rk=np.empty_like(o); rk[o]=np.arange(len(o)); U=U[o]; inv=rk[inv]
            nt=cols[2].shape[1]; r={'f':int(k[1]),'techo':h,'mat':me.materials[m].name,'nv':len(U),'ni':len(inv),'pos':mete(U[:,:3].astype('<i2')),'id':mete(U[:,3].astype('<u2'))}
            if nt: r['uv']=mete(U[:,4:6].astype('<i2')); r['uvk']=e
            if k[0]=='A': r['lm']=mete(U[:,4+nt:].astype('<u2'))
            else: r['luz']=mete(U[:,4+nt:].astype('u1'))
            r['idx']=mete(inv.astype('<u4')); P.append(r)
raw=b''.join(D); z=gzip.compress(raw,9,mtime=0); open(f"{WEB}/{ED['sale']}.bin.gz",'wb').write(z)
json.dump({'origen':[DU+CXX,DZ,-(DV+CYY)],'planta':[xa+DU,ya+DV,xb+DU,yb+DV],'obstaculos':CAJAS,'objetos':IDS,'materiales':MATS,'partes':P},open(f"{WEB}/{ED['sale']}.json",'w'),ensure_ascii=False,separators=(',',':'))
print('OK',len(P),'partes',sum(p['nv'] for p in P),'vértices',sum(p['ni'] for p in P)//3,'triángulos',len(raw)>>10,'KB ->',len(z)>>10,'KB')
