"""Piezas comunes a los edificios: materiales, geometría básica y tejados.
Se usa desde los guiones de Blender: sys.path + from piezas import *"""
import bpy, math, random, os
from mathutils import Vector, Matrix
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
TXS=[os.path.join(RAIZ,d,'texturas') for d in('casa-dofins','termas','casa-heura')]
def textura(f): return next(p for p in(os.path.join(d,f) for d in TXS) if os.path.exists(p))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
COL={}
def col(n,parent=None):
    if n not in COL:
        c=bpy.data.collections.new(n); (parent or S.collection).children.link(c); COL[n]=c
    return COL[n]
# ---------- materiales
MAT={}
def mat(n,img=None,esc=None,tint=(1,1,1),rough=.8,color=None,norm=None,bump=0,nb=.6,rimg=None,metal=0,ruido=0):
    if n in MAT: return MAT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    m['img']=img or ''; m['esc']=float(esc or 0); m['tint']=list(map(float,color or tint)) # para exportar_web.py
    b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping')
    if esc: L.new(tc.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1/esc,)*3
    else: L.new(tc.outputs['UV'],mp.inputs[0])
    def tex(f,data=False):
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(textura(f),check_existing=True)
        if data: t.image.colorspace_settings.name='Non-Color'
        if esc: t.projection='BOX'; t.projection_blend=.15
        L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    c=None
    if img:
        c=tex(img); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        L.new(c,mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); c=mx.outputs[2]
    if color: b.inputs['Base Color'].default_value=(*color,1)
    if ruido:
        ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=ruido; ns.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],ns.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.72; r.inputs[4].default_value=1.12; L.new(ns.outputs[0],r.inputs[0])
        h=N.new('ShaderNodeMix'); h.data_type='RGBA'; h.blend_type='MULTIPLY'; h.inputs[0].default_value=1; h.inputs[6].default_value=(*(color or (1,1,1)),1)
        if c: L.new(c,h.inputs[6])
        L.new(r.outputs[0],h.inputs[7]); c=h.outputs[2]
    if c: L.new(c,b.inputs['Base Color'])
    if rimg: L.new(tex(rimg,True),b.inputs['Roughness'])
    if norm:
        nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=nb; L.new(tex(norm,True),nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal'])
    elif bump:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01
        src=tex(img) if img else ns.outputs[0]; L.new(src,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    MAT[n]=m; return m
def ph(n,a,esc,tint=(1,1,1),nb=.6,ruido=0): return mat(n,a+'_Diffuse.jpg',esc,tint,norm=a+'_nor_gl.jpg',rimg=a+'_Rough.jpg',nb=nb,ruido=ruido)
CAL=ph('Enlucido de cal','plastered_wall_04',2.5,(1.95,1.74,1.42),.7,.5)
PIE=ph('Zócalo de piedra','stacked_stone_wall',1.8,(1.15,1.2,1.15),1)
TIE=ph('Tierra batida','dirt_floor',2.5,(.62,.62,.58),.8,.35)
CALLE=ph('Calle','dirt_floor',3.5,(.72,.74,.70),1,.2)
HUE=ph('Tierra de huerto','park_dirt',2.2,(.62,.5,.42),1)
MAD=ph('Madera','dark_wood',1.4,(.62,1.0,1.35),.8)
MAR=mat('Mármol',color=(.80,.78,.74),rough=.28,ruido=1.6)
PIEDRA=mat('Caliza',color=(.66,.60,.49),rough=.75,ruido=3,bump=.3)
TEJ=mat('Teja',color=(.50,.215,.115),rough=.88,ruido=2.3,bump=.4)
TEJ2=mat('Teja clara',color=(.60,.30,.17),rough=.9,ruido=3.1,bump=.4)
BAR=mat('Cerámica',color=(.56,.30,.18),rough=.8,ruido=5)
ROJO=mat('Estuco rojo',color=(.32,.045,.03),rough=.5,ruido=2)
BRO=mat('Bronce',color=(.42,.26,.11),rough=.35,metal=1)
TELA=mat('Lana roja',color=(.36,.03,.03),rough=.95,ruido=4); TELA2=mat('Lana ocre',color=(.62,.40,.14),rough=.95,ruido=4)
HOJA=[mat('Hoja %d'%i,color=c,rough=.55) for i,c in enumerate([(.055,.12,.03),(.09,.16,.04),(.04,.09,.03),(.13,.19,.07)])]
MOSTO=mat('Mosto',color=(.10,.008,.022),rough=.05); AGUA=mat('Agua',color=(.03,.07,.06),rough=.02)
BASE=mat('Peana',color=(.33,.27,.21),rough=.95,ruido=.6)
# ---------- geometría
def obj(n,V,F,m,c,ev,uv=None,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F)
    if uv:
        u=me.uv_layers.new(name='UV')
        for i,l in enumerate(me.loops): u.data[i].uv=uv[i]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(F))
    for q in(m if isinstance(m,list) else [m]): me.materials.append(q)
    o=bpy.data.objects.new(n,me); o['evidencia']=ev; o['evidencia_texto']=('excavado','deducido','inventado')[ev]
    o.color=((.80,.22,.12,1),(.90,.62,.22,1),(.62,.66,.70,1))[ev]; col(c).objects.link(o); return o
CF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def caja(n,x0,x1,y0,y1,z0,z1,m,c,ev): 
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1))
    return obj(n,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],CF,m,c,ev)
def muretes(n,xs,ys,ev,z0,z1,m,c,dentro=None):
    """Muretes de una pila o de varias seguidas, sin caras montadas ni juntas. xs, ys: cortes de la cuadrícula.
    ev: una fila por tramo de ys, de sur a norte, con la evidencia de cada celda; None es hueco. dentro: material de las caras que dan a un hueco"""
    nx,ny=len(xs)-1,len(ys)-1; lleno=lambda i,j:0<=i<nx and 0<=j<ny and ev[j][i] is not None
    for e in sorted({v for f in ev for v in f if v is not None}):
        V=[];F=[];M=[]
        def cara(q,k): d=len(V); V.extend(q); F.append((d,d+1,d+2,d+3)); M.append(k)
        for j in range(ny):
            for i in range(nx):
                if ev[j][i]!=e: continue
                a,b,s,t=xs[i],xs[i+1],ys[j],ys[j+1]; cara([(a,s,z1),(b,s,z1),(b,t,z1),(a,t,z1)],0)
                for di,dj,p,q in((0,-1,(a,s),(b,s)),(1,0,(b,s),(b,t)),(0,1,(b,t),(a,t)),(-1,0,(a,t),(a,s))):
                    if not lleno(i+di,j+dj): cara([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],int(bool(dentro) and 0<=i+di<nx and 0<=j+dj<ny))
        o=obj(n,V,F,[m,dentro] if dentro else m,c,e); o.data.polygons.foreach_set('material_index',M)
def revol(n,perfil,p,m,c,ev,seg=20,rot=None):
    V=[];F=[];k=len(perfil)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in perfil:
            v=Vector((r*math.cos(a),r*math.sin(a),z)); v=(rot@v if rot else v)+Vector(p); V.append(v)
    for i in range(seg):
        for j in range(k-1): a=i*k+j; b=((i+1)%seg)*k+j; F.append((a,b,b+1,a+1))
    return obj(n,V,F,m,c,ev,smooth=True)
# ---------- cubiertas: tegulae + imbrices modeladas una a una
def faldon(n,poly,vigas=True,vuelo=0):
    """poly: contorno 3D [alero0, alero1, cumbre1, cumbre0]; plano. Sentido: alero0->alero1"""
    P=[Vector(p) for p in poly]
    if (P[1]-P[0]).cross(P[2]-P[0]).z<0: P=[P[1],P[0],P[3],P[2]] # antihorario visto desde arriba: la página solo dibuja la cara buena
    ex=(P[1]-P[0]).normalized(); nn=ex.cross(P[3]-P[0]).normalized()
    if nn.z<0: nn=-nn
    ey=nn.cross(ex); 
    if ey.z<0: ey=-ey
    o=P[0]; Q=[((p-o).dot(ex),(p-o).dot(ey)) for p in P]
    def rango(s):
        t=[]
        for (a,b),(c,d) in zip(Q,Q[1:]+Q[:1]):
            if (a-s)*(c-s)<=0 and abs(a-c)>1e-6: t.append(b+(d-b)*(s-a)/(c-a))
        return (min(t),max(t)) if len(t)>1 else None
    W=lambda s,t,h:o+ex*s+ey*t+nn*h
    s0,s1=min(q[0] for q in Q),max(q[0] for q in Q); n1=max(1,round((s1-s0)/.44)); w=(s1-s0)/n1
    V=[];F=[];M=[];L=.52
    for i in range(n1+1):
        s=min(max(s0+i*w,s0+.01),s1-.01); r=rango(s)
        if r and r[1]-r[0]>.05: # imbrex
            t=r[0]-vuelo-.03
            while t<r[1]-.02:
                e=min(t+L+.06,r[1]); k=len(V); j=random.uniform(-.008,.008); mi=random.random()<.3
                for tt,ra,hh in((t,.098,.05),(e,.078,.035)):
                    for a in range(7): an=math.pi*a/6; V.append(W(s+j+ra*math.cos(an),tt,hh+ra*math.sin(an)))
                for a in range(6): F.append((k+a,k+a+1,k+a+8,k+a+7)); M.append(int(mi))
                F.append(tuple(k+a for a in range(6,-1,-1))); M.append(int(mi)); t+=L
        if i<n1: # tegula
            s_=s0+i*w; r=rango(s_+w/2); ra=rango(s_+.02); rb=rango(s_+w-.02)
            if r:
                ra=ra or r; rb=rb or r; t=min(ra[0],rb[0],r[0])-vuelo
                top=max(ra[1],rb[1])
                while t<top-.02:
                    e=t+L+.04; k=len(V); mi=random.random()<.3; c=lambda v,q:max(q[0]-vuelo,min(q[1],v))
                    a0,a1,b0,b1=c(t,ra),c(e,ra),c(t,rb),c(e,rb)
                    if max(a1-a0,b1-b0)>.01:
                        V+=[W(s_,a0,.045),W(s_+w,b0,.045),W(s_+w,b1,.02),W(s_,a1,.02),W(s_,a0,.01),W(s_+w,b0,.01)]
                        F+=[(k,k+1,k+2,k+3),(k+4,k+5,k+1,k)]; M+=[int(mi)]*2
                    t+=L
    ob=obj('Tejas '+n,V,F,[TEJ,TEJ2],'Cubiertas',2); ob.data.polygons.foreach_set('material_index',M)
    # tablazón y pares
    b=[p-nn*.0 for p in P]; c=[p-nn*.04 for p in P]; obj('Tablazón '+n,b+c,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],MAD,'Cubiertas',2)
    if vigas:
        V=[];F=[]; m=max(1,round((s1-s0)/.62))
        for i in range(m+1):
            s=s0+.06+(s1-s0-.12)*i/m; r=rango(s)
            if not r or r[1]-r[0]<.2: continue
            k=len(V); V+=[W(s+u,t,h) for h in(-.18,-.04) for u,t in((-.05,r[0]-vuelo*.8),(.05,r[0]-vuelo*.8),(.05,r[1]),(-.05,r[1]))]; F+=[tuple(k+j for j in f) for f in CF]
        obj('Pares '+n,V,F,MAD,'Cubiertas',2)
def cumb(n,p,q,m=None):
    p,q=Vector(p),Vector(q); d=(q-p); L=d.length; d.normalize(); s=d.cross(Vector((0,0,1))).normalized(); u=s.cross(d); V=[];F=[]; k=int(L/.45)+1
    for i in range(k):
        a=len(V)
        for t,r in((i*L/k,.14),((i+1)*L/k+.04,.12)):
            for j in range(7): an=math.pi*j/6; V.append(p+d*t+s*r*math.cos(an)+u*(r*math.sin(an)+.02))
        F+=[(a+j,a+j+1,a+j+8,a+j+7) for j in range(6)]+[tuple(range(a,a+7))]
    obj('Caballete '+n,V,F,m or TEJ,'Cubiertas',2)
