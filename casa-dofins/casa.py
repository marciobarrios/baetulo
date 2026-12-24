"""Casa dels Dofins (Baetulo), reconstrucción paramétrica.
blender -b -P casa.py                      -> casa-dofins.blend
Planta: ficha 34 de la tesis UAB «L'arquitectura domèstica de les ciutats romanes a Catalunya»
(adaptada de Comas/Juan 2002). Las cotas X/Y se leen en píxeles de esa planta (22,9 px = 1 m).
ev: 0 excavado, 1 deducido, 2 inventado."""
import bpy, math, random, os
from mathutils import Vector
AQ=os.path.dirname(os.path.abspath(__file__)); TX=os.path.join(AQ,'texturas')
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
K=22.9; X=lambda p:(p-348)/K; Y=lambda p:-(p-490)/K
G=.60          # grosor de muro: mínimo del rango publicado (0,60-0,80 m)
ZA=0.0; ZP=-.80; ZH=-.12   # atrio; peristilo (0,80 m más bajo, publicado); patio (supuesto)
COL={}
def col(n,parent=None):
    if n not in COL:
        c=bpy.data.collections.new(n); (parent or S.collection).children.link(c); COL[n]=c
    return COL[n]
for n in('Muros','Suelos','Pinturas','Cubiertas','Columnas y vigas','Fase 1','Fase 2','Mobiliario','Jardin','Entorno'): col(n)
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
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(TX,f),check_existing=True)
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
def revol(n,perfil,p,m,c,ev,seg=20,rot=None):
    V=[];F=[];k=len(perfil)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in perfil:
            v=Vector((r*math.cos(a),r*math.sin(a),z)); v=(rot@v if rot else v)+Vector(p); V.append(v)
    for i in range(seg):
        for j in range(k-1): a=i*k+j; b=((i+1)%seg)*k+j; F.append((a,b,b+1,a+1))
    return obj(n,V,F,m,c,ev,smooth=True)
def libres(lo,hi,tapas):
    """partes de [lo,hi] que no cubre ninguna tapa"""
    r=[(lo,hi)]
    for a,b in tapas: r=[q for x,y in r for q in((x,min(y,a)),(max(x,b),y)) if q[1]-q[0]>.002]
    return r
ZOC=.5; SOL=0 # SOL: solape entre piezas; con caras coplanares, solapar hornea ruido negro en la franja común
MUROS=[]
def muro(n,eje,f,a,b,z0,ta,tb,huecos=(),conocido=(),ev=1,m=None,hz=None): MUROS.append(dict(n=n,eje=eje,f=f,a=a,b=b,z0=z0,ta=ta,tb=tb,huecos=huecos,conocido=conocido,ev=ev,m=m,hz=hz))
def recorte(w,fin):
    """Muro que ocupa ya la esquina, o None. Si lo hay, este acaba al tocarlo y no lo atraviesa"""
    p,alto=(w['b'],w['tb']) if fin else (w['a'],w['ta']); f=w['f']
    for i,c in enumerate(MUROS):
        if c['eje']==w['eje'] or abs(c['f']-p)>3 or not c['a']-3<=f<=c['b']+3 or c['z0']>w['z0']+.01: continue
        if any(x-7<f<y+7 for x,y,*_ in c['huecos']): continue
        hc=c['ta']+(c['tb']-c['ta'])*min(1,max(0,(f-c['a'])/(c['b']-c['a'])))
        if min(abs(c['a']-f),abs(c['b']-f))<=3: # esquina: cede el más bajo; si empatan, el que corre en y
            if alto<hc-.02 or (abs(alto-hc)<=.02 and w['eje']=='y'): return i
        elif alto<=hc+.02: return i
    return None
def solapa(n,eje,f,a,b):
    for c in MUROS:
        if c['n']==n: return False
        if c['eje']==eje and abs(c['f']-f)<3 and min(b,c['b'])-max(a,c['a'])>3: return True
def sobre(eje,f,p): # el extremo pasa por encima de un muro más bajo que sigue a ambos lados: se mete 3 mm
    return any(c['eje']!=eje and abs(c['f']-p)<=3 and c['a']+3<f<c['b']-3 for c in MUROS)
def esquinas(i):
    """extremos del muro i en los que otro acaba contra él: [(px del extremo, altura del otro al tocarlo)]"""
    w=MUROS[i]; r=[]
    for c in MUROS:
        for fin in(False,True):
            if recorte(c,fin)!=i: continue
            for p in(w['a'],w['b']):
                if abs(c['f']-p)<=3: k=G/((c['b']-c['a'])/22.9+G); r.append((p,c['tb']+(c['ta']-c['tb'])*k if fin else c['ta']+(c['tb']-c['ta'])*k))
    return r
def sigue(i,fin):
    """altura del muro que continúa en la misma línea a partir de este extremo, si no hay otro cruzado que los separe"""
    w=MUROS[i]
    if recorte(w,fin) is not None: return None
    for c in MUROS:
        if c is not w and c['eje']==w['eje'] and abs(c['f']-w['f'])<3 and abs((c['a']-w['b']) if fin else (c['b']-w['a']))<=3 and recorte(c,not fin) is None: return c['ta'] if fin else c['tb']
def levanta(n,eje,f,a,b,z0,ta,tb,huecos,conocido,ev,m,hz,ra,rb,esq=(),ja=None,jb=None):
    """eje 'x': corre en x con y=f; 'y': corre en y con x=f. ta/tb altura en a y b.
    huecos: (a,b,z_abajo,z_arriba). conocido: tramos excavados (px). El zócalo va aparte para mostrar la evidencia."""
    e=.004*solapa(n,eje,f,a,b); m=m or CAL # dos muros en la misma línea: el segundo, algo más fino
    C=(lambda p:X(p)) if eje=='x' else (lambda p:-Y(p)); fx=Y(f) if eje=='x' else X(f)
    A,B=C(a)-G/2+e,C(b)+G/2-e; h=G/2-e; A0,B0=A,B; A+=.003*sobre(eje,f,a); B-=.003*sobre(eje,f,b); A=C(a)+G/2-SOL if ra is not None else A; B=C(b)-G/2+SOL if rb is not None else B; A=A if ja is None else C(a)+G/2; H=lambda t:ta+(tb-ta)*min(1,max(0,(t-A0)/(B0-A0)))-e
    P=lambda t,s,z:(t,fx+s,z) if eje=='x' else (fx+s,-t,z)
    hu=sorted((C(p),C(q),lo,hi) for p,q,lo,hi in huecos); co=[(C(p),C(q)) for p,q in conocido]
    # el trozo de esquina va aparte: así la cara que tapa el otro muro queda oculta entera y se elimina
    es=[(C(p)-G/2,C(p)+G/2,z) for p,z in esq]
    ct=sorted({A,B,*[v for x,y,_ in es for v in(x,y) if A<v<B],*[v for q in hu for v in q[:2]],*[min(B,max(A,v)) for q in co for v in q]})
    ct=[t for i,t in enumerate(ct) if i==0 or t-ct[i-1]>=.03 or t==B]; ct=[t for i,t in enumerate(ct) if i in(0,len(ct)-1) or ct[-1]-t>=.03] # sin tramos de centímetros
    piezas=[]
    for t0,t1 in zip(ct,ct[1:]):
        mid=(t0+t1)/2; op=next((q for q in hu if q[0]<mid<q[1]),None); kn=any(q[0]<mid<q[1] for q in co)
        zz=(z0+ZOC if hz is None else hz)-e; zu=min(zz,op[2]-.012) if op else 0; alto=ev if ev==2 else 1
        part=[(z0-.35,zz,0 if kn else ev,PIE,'zócalo'),(zz,None,ev if ev==2 else 1,m,'alzado')] if not op else [(z0-.35,zu,0 if kn else ev,PIE,'umbral'),(zu,op[2] if op[2]>zz else zu,alto,m,'antepecho'),(op[3],None,alto,m,'dintel')]
        ze=[z for x,y,z in es if x-.01<mid<y+.01]
        if ze and not op:
            zs=sorted({z for z in ze if zz+.05<z<min(H(t0),H(t1))-.02}); part=part[:1]+[(p,q,alto,m,'alzado') for p,q in zip([zz]+zs,zs+[None])]
        g=.03 # el zócalo sobresale
        for lo,hi,v,mm,nn in part:
            if hi is not None and hi<=lo: continue
            s=h+(g if nn=='zócalo' else 0)
            hh=(lambda t:hi) if hi is not None else H
            if hh(t0)<=lo: continue
            piezas.append((t0,t1,lo,hh(t0),hh(t1),s,mm,v,nn))
    # carpintería: una vez por hueco (un hueco puede quedar partido en varios tramos)
    for t0,t1,b0,b1 in hu:
        def palo(q,x0,x1,k,y0,y1): obj(f'{n} · {q}',[P(x0,-k,y0),P(x1,-k,y0),P(x1,k,y0),P(x0,k,y0),P(x0,-k,y1),P(x1,-k,y1),P(x1,k,y1),P(x0,k,y1)],CF,MAD,'Columnas y vigas',2)
        if b0<=z0+.05: # jambas y dintel; las jambas acaban 1 mm bajo el cargadero para que sus vértices reciban luz
            for t in(t0,t1): palo('jamba',t-.06,t+.06,h+.045,z0,b1-.013)
            palo('cargadero',t0-.2,t1+.2,h+.05,b1-.012,b1+.18)
        else: # ventana: marco que tapa el canto entre la pintura y el muro
            k=h+.055
            for x0,x1,y0,y1 in((t0-.05,t0+.03,b0-.05,b1+.05),(t1-.03,t1+.05,b0-.05,b1+.05),(t0+.03,t1-.03,b0-.05,b0+.03),(t0+.03,t1-.03,b1-.03,b1+.05)): palo('marco',x0,x1,k,y0,y1)
    # Cada pieza va sin las caras que tapa la vecina, que asomaban como una línea negra en las juntas,
    # y se solapa unos milímetros con ella para que no quede ninguna rendija.
    for t0,t1,lo,h0,h1,s,mm,v,nn in piezas:
        u0,u1=t0-(SOL if t0!=ct[0] else 0),t1+(SOL if t1!=ct[-1] else 0)
        bis=g if s>h else 0 # el zócalo acaba en bisel contra el muro
        w0,w1=u0,u1 # borde superior del bisel
        if bis and t0==ct[0] and ra is None and ja is None: u0-=g
        if bis and t1==ct[-1] and rb is None and jb is None: u1+=g
        V=[P(u0,-s,lo),P(u1,-s,lo),P(u1,s,lo),P(u0,s,lo),P(u0,-s,h0-bis),P(u1,-s,h1-bis),P(u1,s,h1-bis),P(u0,s,h0-bis)]; F=[CF[2],CF[4]]
        if nn in('zócalo','umbral','dintel'): F.append(CF[0])
        if bis: V+=[P(w0,-h,h0),P(w1,-h,h1),P(w1,h,h1),P(w0,h,h0)]; F+=[(4,5,9,8),(6,7,11,10),(8,9,10,11)] # la tapa solo se ve si se oculta el alzado
        else: F.append(CF[1])
        for t,u,w_,ht,ini in((t0,u0,w0,h0,True),(t1,u1,w1,h1,False)):
            tapas=[(o[2],o[3] if not ini else o[4]) for o in piezas if (o[1] if ini else o[0])==t and o[5]>=s-1e-6]
            r_=ra if ini else rb
            if t==(ct[0] if ini else ct[-1]) and r_ is not None and nn!='zócalo': # lo que tapa el muro contra el que acaba
                c=MUROS[r_]; k=lambda p:c['ta']+(c['tb']-c['ta'])*min(1,max(0,(p-c['a'])/(c['b']-c['a']))); tapas.append((-9,min(k(f-7),k(f+7))-.003))
            j_=ja if ini else jb
            if t==(ct[0] if ini else ct[-1]) and j_ is not None and nn!='zócalo': tapas.append((-9,j_-.003))
            for a,b_ in libres(lo,ht-bis,tapas):
                k=len(V); V+=[P(u,-s,a),P(u,s,a),P(u,s,b_),P(u,-s,b_)]; F.append((k+3,k+2,k+1,k) if ini else (k,k+1,k+2,k+3))
                if bis and b_>=ht-bis-1e-6: k=len(V); V+=[P(u,-s,b_),P(u,s,b_),P(w_,h,ht),P(w_,-h,ht)]; F.append((k+3,k+2,k+1,k) if ini else (k,k+1,k+2,k+3))
        obj(f'{n} · {nn}',V,F,mm,'Muros',v)
# alturas (todas hipotéticas)
HA,HW,HE,HS=5.9,5.1,3.7,4.7
D=2.3
# sector del atrio
muro('Fachada oeste, atrio','y',353,623,874,ZA,HA,HA,[(730,773,ZA,2.9)])
muro('Fachada oeste, triclinio','y',353,495,623,ZA,HE,HW)
muro('Fachada norte','x',495,353,700,ZA,HE,HE,[(420,440,2.2,2.9),(575,590,2.2,2.9)],[(390,430),(648,671)])
muro('Atrio-triclinio','x',623,353,573,ZA,HA,HA,[(427,459,ZA,D),(488,520,ZA,D)],[(368,427),(459,488),(520,573)])
muro('Hab. 3-5','x',623,573,700,ZA,HW,HW,[(580,604,ZA,D-.1)],[(604,635)])
muro('Triclinio-hab. 5','y',534,495,623,ZA,HE,HW,[(540,583,ZA,D)],[(583,623)])
muro('Hab. 5-6','y',630,495,623,ZA,HE,HW,[(502,528,ZA,D-.1)],[(528,623)])
muro('Hab. 6, cierre este','y',700,495,623,ZA,HE,HW,[(545,575,ZA,D-.1)])
muro('Atrio, lado este','y',573,623,874,ZA,HA,HA,[(640,683,ZA,2.9),(716,787,ZA,3.5)],[(629,640),(683,716),(800,874)])
muro('Tablino-hab. 3','x',700,573,695,ZA,HW,HE,[],[(573,592)])
muro('Tablino, lado sur','x',795,573,695,ZA,HW,HE)
muro('Tablino y hab. 3, lado este','y',695,623,795,ZA,HE,HE,[(735,762,1.0,2.3)],[(695,700)])
muro('Atrio, lado sur','x',874,353,573,ZP,HA,HA,[],[(358,430),(444,528)])
# sector del peristilo
muro('Hab. 7, fachada oeste','y',353,874,1006,ZP,HS,3.1)
muro('Hab. 7-8','y',473,874,1006,ZP,HS,3.1,[(940,968,ZP,ZP+D-.1)],[(880,924)])
muro('Hab. 8-9','y',573,827,1006,ZP,5.1,3.1,[],[(827,1006)])
muro('Hab. 9 y 10, lado norte','x',827,573,814,ZP,5.1,5.1,[(640,660,3.2,3.9)],[(573,609)])
muro('Hab. 9-10','y',729,827,1006,ZP,5.1,3.1,[],[(860,874)])
muro('Hab. 10, cierre este','y',814,827,1006,ZP,5.1,3.1)
muro('Frente al peristilo','x',1006,353,870,ZP,3.1,3.1,[(395,420,ZP,ZP+D-.1),(506,542,ZP,ZP+D),(594,716,ZP,ZP+2.9),(753,790,ZP,ZP+D)],[(442,506),(542,590)])
muro('Hab. 11, frente','x',1006,932,1081,ZP,3.1,3.1,[],[(932,1081)])
muro('Fachada este (cardo maximus)','y',1081,860,1068,ZP,3.1,3.1,[(911,940,ZP,ZP+D)],[(855,911),(940,1068)])
muro('Hab. 11, lado norte','x',860,932,1081,ZP,3.6,3.6,[(975,1005,ZP,ZP+D)],[(1038,1081)])
muro('Hab. 11, lado oeste','y',932,860,1006,ZP,3.6,3.1,ev=2)
# cierres del patio y del peristilo
muro('Patio, cierre norte','x',495,700,1081,ZH,2.5,2.5)
muro('Patio, cierre este','y',1081,495,860,ZH,2.5,2.5,[(700,740,ZH,2.2)])
muro('Peristilo, cierre oeste','y',353,1006,1419,ZP,2.75,2.75)
muro('Peristilo, cierre este','y',1081,1068,1419,ZP,2.75,2.75)
muro('Peristilo, cierre sur','x',1419,353,1081,ZP,2.75,2.75)
for i,w in enumerate(MUROS): levanta(**w,ra=recorte(w,False),rb=recorte(w,True),esq=esquinas(i),ja=sigue(i,False),jb=sigue(i,True))
print('muros en línea:',[(w['n'],e) for i,w in enumerate(MUROS) for e in(False,True) if sigue(i,e) is not None]); print('encuentros recortados:',sum(recorte(w,e) is not None for w in MUROS for e in(False,True)),'de',2*len(MUROS))
# ---------- pavimentos
def suelo(n,a,b,c,d,z,m,ev,t=.0,uvm=None):
    x0,x1,y0,y1=X(a),X(b),Y(d),Y(c); w=(lambda u,v:(u,v)) if not uvm else uvm
    return obj(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,'Suelos',ev,[w(0,0),w(1,0),w(1,1),w(0,1)])
I=(441,495,719,785) # impluvium
MA=mat('Atrio: opus signinum teselado','atrio.jpg',rough=.45,bump=.15)
for k,(a,b,c,d) in enumerate([(353,I[0]-9,623,874),(I[1]+9,573,623,874),(I[0]-9,I[1]+9,623,I[2]-9),(I[0]-9,I[1]+9,I[3]+9,874)]):
    f=lambda p,q:((p-353)/220,1-(q-623)/251)
    x0,x1,y0,y1=X(a),X(b),Y(d),Y(c); obj('Atrio (1)',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],MA,'Suelos',0,[f(a,d),f(b,d),f(b,c),f(a,c)])
for a,b,c,d in((I[0]-12,I[1]+12,I[2]-12,I[2]),(I[0]-12,I[1]+12,I[3],I[3]+12),(I[0]-12,I[0],I[2],I[3]),(I[1],I[1]+12,I[2],I[3])):
    caja('Brocal del impluvium',X(a),X(b),Y(c),Y(d),-.4,.07,MAR,'Suelos',1)
# la foto mira al este: arriba=este, izquierda=norte -> giro de 90º
suelo('Mosaico de los delfines',*I,-.22,mat('Impluvium: opus tessellatum','impluvium.jpg',rough=.35,bump=.12),0,uvm=lambda u,v:(1-v,u))
suelo('Tablino (2)',584,690,705,790,.002,mat('Tablino: opus tessellatum','tablinum.jpg',rough=.4,bump=.12),0)
suelo('Umbral del tablino',567,581,716,787,.004,mat('Umbral: grecas','umbral.jpg',rough=.4,bump=.12),0,uvm=lambda u,v:(v,u))
suelo('Tablino, junta',578,695,700,795,.0,MAR,1)
suelo('Hab. 3',566,690,628,695,.001,mat('Hab. 3: signinum teselado','hab3.jpg',rough=.5,bump=.15),0)
suelo('Triclinio (4)',353,534,495,623,.001,mat('Triclinio: opus sectile','sectile.jpg',rough=.25,bump=.05),0)
suelo('Hab. 5',534,630,495,623,.001,mat('Hab. 5: opus tessellatum','hab5.jpg',rough=.4,bump=.12),0)
suelo('Hab. 5, zona sin pavimentar',540,592,501,527,.03,TIE,0)
SIG=mat('Opus signinum','signinum.jpg',3,rough=.5,bump=.1)
suelo('Hab. 6',630,700,495,623,.0,TIE,0)
suelo('Hab. 7',353,473,874,1006,ZP,TIE,0); suelo('Hab. 8',473,573,874,1006,ZP,TIE,0)
suelo('Hab. 9, oecus',573,729,827,1012,ZP,SIG,0); suelo('Hab. 10',729,814,827,1012,ZP,SIG,0)
suelo('Hab. 11',932,1081,860,1006,ZP,TIE,1)
suelo('Peristilo, pórtico norte',353,1081,1000,1070,ZP-.005,TIE,0)
suelo('Peristilo (14)',353,1081,1070,1419,ZP-.01,TIE,1)
# patio: a cota intermedia, baja en rampa hacia el paso
suelo('Patio (13)',695,1081,495,827,ZH,TIE,1); suelo('Patio (13), sur',814,932,827,935,ZH,TIE,1)
suelo('Paso tras el tablino',573,814,795,827,ZH-.01,TIE,1)
obj('Rampa al peristilo',[(X(814),Y(1012),ZP),(X(932),Y(1012),ZP),(X(932),Y(935),ZH),(X(814),Y(935),ZH)],[(0,1,2,3)],TIE,'Suelos',2)
caja('Bancal bajo hab. 11',X(932),X(1081),Y(860),Y(827),ZP-.3,ZH,TIE,'Suelos',1)
# ---------- pinturas: panel a 6 mm del muro, UV en metros (textura de 2,4 m x alto)
def pintura(n,m,alto,z0,cara,f,a,b,top0,top1,huecos=()):
    """cara: 'N','S','E','O' = hacia dónde mira la pintura; f,a,b en px interiores"""
    ej='x' if cara in 'NS' else 'y'; s={'N':1,'S':-1,'E':1,'O':-1}[cara]; h=G/2+.034
    C=(lambda p:X(p)) if ej=='x' else (lambda p:-Y(p)); fx=(Y(f) if ej=='x' else X(f))+s*h
    A,B=C(a)+h,C(b)-h; T=lambda t:top0+(top1-top0)*(t-A)/(B-A)
    # el hueco de las puertas se agranda para dejar sitio a jambas y cargadero
    hu=[]
    for p,q,lo,hi in huecos: k=.045 if lo<=z0+.05 else 0; hu.append((max(A,C(p)-k),min(B,C(q)+k),lo,hi+(.165 if k else .18)))
    ct=sorted({A,B,*[v for q in hu for v in q[:2]]}); zs=sorted({z0,*[v for q in hu for v in q[2:] if v>z0+.01]})
    # rejilla de vértices compartidos: una sola pieza por pared, sin rendijas ni saltos de luz
    V=[];F=[];U=[];nv={}
    def vert(t,z):
        k=(round(t,5),round(z,5))
        if k not in nv: nv[k]=len(V); V.append((t,fx,z) if ej=='x' else (fx,-t,z))
        return nv[k]
    for t0,t1 in zip(ct,ct[1:]):
        for i,lo in enumerate(zs):
            hi=zs[i+1] if i+1<len(zs) else None; h0,h1=(T(t0),T(t1)) if hi is None else (hi,hi)
            if any(q[0]<(t0+t1)/2<q[1] and q[2]<=lo+.01 and lo<q[3]-.01 for q in hu): continue
            q=[(t0,lo),(t1,lo),(t1,h1),(t0,h0)]
            if cara in 'NE': q=q[::-1] # normal hacia la habitación
            F.append([vert(t,z) for t,z in q]); U+=[(t/2.4,(z-z0)/alto) for t,z in q]
    if V: obj('Pintura '+n,V,F,m,'Pinturas',ev_p.get(n,2),U)
ev_p={'hab. 7':1,'hab. 8':1,'oecus':1,'hab. 10':1,'atrio':1}
pm=lambda n,f:mat('Pintura: '+n,f,rough=.55)
PA,PR,PN,P8,PT=pm('atrio, zócalo rojo','p_atrio.jpg'),pm('roja','p_rojo.jpg'),pm('negra','p_negro.jpg'),pm('hab. 8','p_hab8.jpg'),pm('tablino','p_tablinum.jpg')
def sala(n,m,alto,z,x0,x1,y0,y1,tn,ts,to,te,hN=(),hS=(),hO=(),hE=()):
    pintura(n,m,alto,z,'S',y0,x0,x1,tn,tn,hN); pintura(n,m,alto,z,'N',y1,x0,x1,ts,ts,hS)
    pintura(n,m,alto,z,'E',x0,y0,y1,*to,hO); pintura(n,m,alto,z,'O',x1,y0,y1,*te,hE)
q=.12
sala('atrio',PA,6,0,353,573,623,874,HA-q,HA-q,(HA-q,)*2,(HA-q,)*2,[(427,459,0,D),(488,520,0,D)],(),[(730,773,0,2.9)],[(640,683,0,2.9),(716,787,0,3.5)])
pintura('tablino',PT,5,0,'S',700,573,695,HW-q,HE-q); pintura('tablino',PT,5,0,'N',795,573,695,HW-q,HE-q); pintura('tablino',PT,5,0,'O',695,700,795,HE-q,HE-q,[(735,762,1.0,2.12)])
pintura('hab. 3',PR,5,0,'S',623,573,695,HW-q,HE-q,[(580,604,0,D-.1)]); pintura('hab. 3',PR,5,0,'N',700,573,695,HW-q,HE-q); pintura('hab. 3',PR,5,0,'O',695,623,700,HE-q,HE-q)
sala('triclinio',PR,5,0,353,534,495,623,HE-q,HW-q,(HE-q,HW-q),(HE-q,HW-q),[(420,440,2.2,2.72)],[(427,459,0,D),(488,520,0,D)],(),[(540,583,0,D)])
sala('hab. 5',PT,5,0,534,630,495,623,HE-q,HW-q,(HE-q,HW-q),(HE-q,HW-q),[(575,590,2.2,2.72)],[(580,604,0,D-.1)],[(540,583,0,D)],[(502,528,0,D-.1)])
sala('hab. 7',PR,5,ZP,353,473,874,1006,HS-q,3.1-q,(HS-q,3.1-q),(HS-q,3.1-q),(),[(395,420,ZP,ZP+D-.1)],(),[(940,968,ZP,ZP+D-.1)])
sala('hab. 8',P8,5,ZP,473,573,874,1006,HS-q,3.1-q,(HS-q,3.1-q),(HS-q,3.1-q),(),[(506,542,ZP,ZP+D)],[(940,968,ZP,ZP+D-.1)])
sala('oecus',PN,5,ZP,573,729,827,1006,5.1-q,3.1-q,(5.1-q,3.1-q),(5.1-q,3.1-q),[(640,660,3.2,3.72)],[(594,716,ZP,ZP+2.9)])
sala('hab. 10',PN,5,ZP,729,814,827,1006,5.1-q,3.1-q,(5.1-q,3.1-q),(5.1-q,3.1-q),(),[(753,790,ZP,ZP+D)])
pintura('pórtico',PN,5,ZP,'S',1006,353,866,2.6,2.6,[(395,420,ZP,ZP+D-.1),(506,542,ZP,ZP+D),(594,716,ZP,ZP+2.9),(753,790,ZP,ZP+D)])
# ---------- cubiertas: tegulae + imbrices modeladas una a una
def faldon(n,poly,vigas=True,vuelo=0):
    """poly: contorno 3D [alero0, alero1, cumbre1, cumbre0]; plano. Sentido: alero0->alero1"""
    P=[Vector(p) for p in poly]; ex=(P[1]-P[0]).normalized(); nn=ex.cross(P[3]-P[0]).normalized()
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
g=G/2
# atrio toscano: cuatro faldones hacia el compluvium
x0,x1,y0,y1=X(353)+g,X(573)-g,Y(874)+g,Y(623)-g; cx0,cx1,cy0,cy1=X(I[0]),X(I[1]),Y(I[3]),Y(I[2]); zb,zt=4.55,5.75
faldon('atrio norte',[(cx0,cy1,zb),(cx1,cy1,zb),(x1,y1,zt),(x0,y1,zt)])
faldon('atrio sur',[(cx0,cy0,zb),(cx1,cy0,zb),(x1,y0,zt),(x0,y0,zt)])
faldon('atrio oeste',[(cx0,cy0,zb),(cx0,cy1,zb),(x0,y1,zt),(x0,y0,zt)])
faldon('atrio este',[(cx1,cy0,zb),(cx1,cy1,zb),(x1,y1,zt),(x1,y0,zt)])
for a,b,c,d in((x0-g,x1+g,cy1+.02,cy1+.34),(x0-g,x1+g,cy0-.34,cy0-.02)): caja('Viga toscana',a,b,c,d,zb-.62,zb-.2,MAD,'Columnas y vigas',2)
for a,b in((cx0-.3,cx0-.02),(cx1+.02,cx1+.3)): caja('Brochal',a,b,cy0-.02,cy1+.02,zb-.56,zb-.2,MAD,'Columnas y vigas',2)
for (a,b),(c,d) in(((x0-g,y0-g),(x1+g,y0-g)),((x0-g,y1+g),(x1+g,y1+g)),((x0-g,y0-g),(x0-g,y1+g)),((x1+g,y0-g),(x1+g,y1+g))): cumb('atrio',(a,b,HA),(c,d,HA))
o=.35
faldon('ala norte',[(X(353)-o,Y(495)+g+o,HE-.10),(X(700)+o,Y(495)+g+o,HE-.10),(X(700)+o,Y(623)+g,HW),(X(353)-o,Y(623)+g,HW)])
faldon('tablino',[(X(695)+g+o,Y(795)-g-.1,HE-.1),(X(695)+g+o,Y(623)-g,HE-.1),(X(573)+g,Y(623)-g,HW),(X(573)+g,Y(795)-g-.1,HW)])
faldon('hab. 7 y 8',[(X(353)-o,Y(1006)-g,3.13),(X(573)+g,Y(1006)-g,3.13),(X(573)+g,Y(874)-g,HS),(X(353)-o,Y(874)-g,HS)])
faldon('hab. 9 y 10',[(X(573)+g,Y(1006)-g,3.15),(X(814)+g+o,Y(1006)-g,3.15),(X(814)+g+o,Y(827)+g+.1,5.2),(X(573)+g,Y(827)+g+.1,5.2)])
cumb('hab. 9 y 10',(X(573)+g,Y(827)+g+.1,5.2),(X(814)+g+o,Y(827)+g+.1,5.2)); cumb('hab. 5-6',(X(573)+g,Y(623)+.02,HW),(X(700)+o,Y(623)+.02,HW))
faldon('hab. 11',[(X(932)-g-.1,Y(1006)-g,3.13),(X(1081)+g+o,Y(1006)-g,3.13),(X(1081)+g+o,Y(860)+g+o,3.75),(X(932)-g-.1,Y(860)+g+o,3.75)])
# pórtico del peristilo (cuatro lados, hipotético)
a0,a1,b0,b1=X(353)+g,X(1081)-g,Y(1419)+g,Y(1006)-g; pr=2.55; zi,ze=1.72,2.55; ii=(a0+pr,a1-pr,b0+pr,b1-pr)
faldon('pórtico norte',[(ii[0],ii[3],zi),(ii[1],ii[3],zi),(a1,b1,ze),(a0,b1,ze)],vuelo=.2)
faldon('pórtico sur',[(ii[0],ii[2],zi),(ii[1],ii[2],zi),(a1,b0,ze),(a0,b0,ze)],vuelo=.2)
faldon('pórtico oeste',[(ii[0],ii[2],zi),(ii[0],ii[3],zi),(a0,b1,ze),(a0,b0,ze)],vuelo=.2)
faldon('pórtico este',[(ii[1],ii[2],zi),(ii[1],ii[3],zi),(a1,b1,ze),(a1,b0,ze)],vuelo=.2)
for p0,p1 in(((X(700),Y(495)),(X(1081),Y(495))),((X(1081),Y(495)),(X(1081),Y(860)))): cumb('tapia',(*p0,2.5),(*p1,2.5))
for p0,p1 in(((X(353),Y(1006)-.5),(X(353),Y(1419))),((X(1081),Y(1068)),(X(1081),Y(1419))),((X(353),Y(1419)),(X(1081),Y(1419)))): cumb('peristilo',(*p0,2.75),(*p1,2.75))
# columnas
def columna(x,y,z0,z1):
    h=z1-z0; r=.17
    caja('Plinto',x-.24,x+.24,y-.24,y+.24,z0-.1,z0+.08,PIEDRA,'Columnas y vigas',1)
    revol('Columna',[(.23,.08),(.24,.13),(.2,.17),(r,.2),(r*.99,h*.34)],(x,y,z0),ROJO,'Columnas y vigas',1)
    revol('Columna',[(r,h*.34),(r*.98,h*.36),(r*.84,h-.24),(r*.84,h-.22),(r*.98,h-.2),(r*.88,h-.17),(.23,h-.08),(.23,h-.07)],(x,y,z0),CAL,'Columnas y vigas',1)
    caja('Ábaco',x-.25,x+.25,y-.25,y+.25,z1-.07,z1,CAL,'Columnas y vigas',1)
c0,c1,d0,d1=ii[0]-.15,ii[1]+.15,ii[2]-.15,ii[3]+.15; zc=zi-.42; nx,ny=9,4
for i in range(nx+1):
    x=c0+(c1-c0)*i/nx; columna(x,d1,ZP,zc); columna(x,d0,ZP,zc)
for j in range(1,ny): y=d0+(d1-d0)*j/ny; columna(c0,y,ZP,zc); columna(c1,y,ZP,zc)
for a,b,c,d in((c0-.14,c1+.14,d1-.14,d1+.14),(c0-.14,c1+.14,d0-.14,d0+.14),(c0-.14,c0+.14,d0,d1),(c1-.14,c1+.14,d0,d1)): caja('Arquitrabe',a,b,c,d,zc,zc+.26,MAD,'Columnas y vigas',2)
# lacus: 1,55 m de ancho; 7,72 m de largo conocidos
lx=X(722); ly=(Y(1084)+Y(1120))/2; LW=1.55/2
def lacus(a,b,ev,n):
    for s in(1,-1): caja(n+', muro',a,b,ly+s*LW,ly+s*(LW-.28),ZP-.55,ZP+.32,PIEDRA,'Jardin',ev); caja(n+', estuco rojo',a,b,ly+s*(LW-.28),ly+s*(LW-.295),ZP-.5,ZP+.31,ROJO,'Jardin',ev)
    caja(n+', agua',a,b,ly-LW+.29,ly+LW-.29,ZP-.5,ZP+.12,AGUA,'Jardin',ev)
lacus(lx-3.86,lx+3.86,0,'Lacus'); lacus(lx-5.6,lx-3.86,1,'Lacus restituido'); lacus(lx+3.86,lx+5.6,1,'Lacus restituido')
for s in(-1,1): caja('Lacus, cierre',lx+s*5.6,lx+s*5.85,ly-LW,ly+LW,ZP-.5,ZP+.32,PIEDRA,'Jardin',2)
# ---------- patio
esp=[];ef=[]
cxs,cys=X(795),Y(569)
for i in range(-34,35):
    for j in range(-26,27):
        px_,py_=i*.105,j*.105
        if (px_/1.5)**2+(py_/2.05)**2>1+random.uniform(-.12,.12): continue
        if (i+j)%2 : continue
        an=math.pi/4 if (i//2+j)%2 else -math.pi/4; c_,s_=math.cos(an),math.sin(an); k=len(esp); zz=ZH+.035+random.uniform(-.006,.006)
        for z in(ZH-.02,zz):
            for u,v in((-.095,-.03),(.095,-.03),(.095,.03),(-.095,.03)): esp.append((cxs+px_+u*c_-v*s_,cys+py_+u*s_+v*c_,z))
        ef+=[tuple(k+q_ for q_ in f) for f in CF]
obj('Pavimento de opus spicatum',esp,ef,BAR,'Suelos',0)
hx,hy=X(1052),Y(614)
revol('Horno',[(.95,-.3),(.95,.55),(.88,.85),(.66,1.15),(.34,1.33),(.16,1.36),(.16,1.2)],(hx,hy,ZH),CAL,'Fase 1',1,28)
caja('Boca del horno',hx-1.0,hx-.8,hy-.28,hy+.28,ZH+.35,ZH+.8,mat('Hollín',color=(.012,.01,.01),rough=1),'Fase 1',2)
def anfora(p,rot,c,ev,e=1,m=BAR):
    revol('Ánfora Pascual 1',[(0,0),(.035,.02),(.05,.12),(.1,.24),(.145,.45),(.15,.62),(.12,.74),(.065,.8),(.055,.95),(.07,.96),(.075,1.06),(.06,1.06),(.05,.9)],p,m,c,ev,14,rot)
    for s in(-1,1):
        V=[];F=[];pts=[(.06,.93),(.115,.95),(.13,.88),(.125,.78),(.115,.72)]
        for r,z in pts:
            for u,v in((-.014,-.012),(.014,-.012),(.014,.012),(-.014,.012)):
                w=Vector((s*r+u,v,z)); V.append((rot@w if rot else w)+Vector(p))
        for i in range(len(pts)-1):
            for j in range(4): F.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
        obj('Asa',V,F,m,c,ev)
from mathutils import Matrix
R=lambda a,e:Matrix.Rotation(a,3,e)
for i in range(7): anfora((X(905)+i*.36,Y(520),ZH+1.04),R(math.pi,'X')@R(random.random()*3,'Z'),'Fase 1',1)
# fase 2: tres depósitos, prensa, filas de ánforas
tx0,tx1,ty0,ty1=X(828),X(1054),Y(612),Y(530); gm=.45; w3=(tx1-tx0-gm)/3; hd=.75
for i in range(4):
    a=tx0+i*w3; caja('Depósito, muro',a,a+gm,ty0,ty1,ZH-1.0,ZH+hd-.001*i,CAL,'Fase 2',1)
for k,yy in enumerate((ty0,ty1-gm)): 
    caja('Depósito, muro',tx0+.002,tx1-.002,yy+.002,yy+gm-.002,ZH-1.0,ZH+hd-.01,CAL,'Fase 2',0 if k==0 else 1)
for i in range(3):
    a=tx0+i*w3+gm; caja('Depósito, fondo',a-.01,a+w3-gm+.01,ty0+gm-.01,ty1-gm+.01,ZH-1.0,ZH-.9,SIG,'Fase 2',0)
    if i<2: caja('Mosto',a,a+w3-gm,ty0+gm,ty1-gm,ZH-.9,ZH+.35-.35*i,MOSTO,'Fase 2',2)
px0,py0=X(905),Y(715)
caja('Prensa, plataforma',px0-1.1,px0+1.1,py0-1.1,py0+1.1,ZH-.2,ZH+.22,PIEDRA,'Fase 2',1)
revol('Prensa, cestos',[(0,.22),(.62,.22),(.66,.3),(.62,.38),(.66,.46),(.62,.54),(.66,.62),(.62,.7),(0,.7)],(px0,py0,ZH),mat('Esparto',color=(.42,.31,.15),rough=1,ruido=20,bump=.6),'Fase 2',2,28)
caja('Prensa, tablero',px0-.6,px0+.6,py0-.6,py0+.6,ZH+.7,ZH+.86,MAD,'Fase 2',2)
xL,xR=px0-2.2,px0+4.6; dz=lambda x:ZH+1.35-.09*(x-px0)
V=[(xL,py0-.19,dz(xL)-.4),(xR,py0-.15,dz(xR)-.3),(xR,py0+.15,dz(xR)-.3),(xL,py0+.19,dz(xL)-.4),(xL,py0-.19,dz(xL)),(xR,py0-.15,dz(xR)),(xR,py0+.15,dz(xR)),(xL,py0+.19,dz(xL))]
obj('Prensa, viga',V,CF,MAD,'Fase 2',1)
for s in(-1,1): caja('Prensa, virgen',xL+.1,xL+.42,py0+s*.2,py0+s*.5,ZH-.3,ZH+2.3,MAD,'Fase 2',1); caja('Prensa, guía',xR-.75,xR-.5,py0+s*.2,py0+s*.42,ZH-.3,ZH+2.0,MAD,'Fase 2',2)
caja('Prensa, travesaño',xL+.07,xL+.45,py0-.6,py0+.6,ZH+2.05,ZH+2.33,MAD,'Fase 2',2); caja('Prensa, travesaño',xR-.78,xR-.47,py0-.5,py0+.5,ZH+1.8,ZH+2.03,MAD,'Fase 2',2)
revol('Prensa, contrapeso',[(0,0),(.42,0),(.45,.05),(.45,.6),(.4,.66),(0,.66)],(xR-.25,py0-.0,ZH),PIEDRA,'Fase 2',2,24)
revol('Prensa, cuerda',[(.03,.6),(.03,1.0)],(xR-.25,py0,ZH),TELA2,'Fase 2',2,8)
for j in range(3):
    for i in range(9): anfora((X(735)+i*.36+.18*(j%2),Y(790)+j*.33,ZH-.22),R(random.uniform(-.05,.05),'X')@R(random.random()*3,'Z'),'Fase 2',1)
# ---------- vegetación (inventada)
def mata(n,p,rx,ry,rz,nh,c='Jardin',t=.075,lleno=False):
    V=[];F=[];M=[]
    for _ in range(nh):
        if lleno: d=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))); k_=max(abs(d.x),abs(d.y),abs(d.z)); d/=k_; 
        else: d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()
        d*=random.uniform(.72,1.04); q_=Vector(p)+Vector((d.x*rx,d.y*ry,d.z*rz)); a=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); b=a.cross(d if d.length>0 else Vector((0,0,1))).normalized(); s=t*random.uniform(.6,1.25); k=len(V)
        V+=[q_-a*s,q_+b*s*.42,q_+a*s,q_-b*s*.42]; F.append((k,k+1,k+2,k+3)); M.append(random.randrange(4))
    ob=obj(n,V,F,HOJA,c,2); ob.data.polygons.foreach_set('material_index',M)
    if not lleno: revol(n+' (interior)',[(0,-rz*.75),(rx*.55,-rz*.45),(rx*.72,0),(rx*.55,rz*.45),(0,rz*.75)],p,HOJA[2],c,2,10)
def arbol(x,y,z,h,r,nh=5200):
    revol('Tronco',[(.13,-.1),(.09,.4),(.075,h*.6),(.04,h)],(x,y,z),MAD,'Jardin',2,9)
    for k in range(5): a=k*1.257; mata('Copa',(x+math.cos(a)*r*.45,y+math.sin(a)*r*.45,z+h+random.uniform(-.15,.45)),r*.68,r*.68,r*.6,nh//5,t=.085)
    mata('Copa',(x,y,z+h+r*.55),r*.7,r*.7,r*.55,nh//5,t=.085)
gx0,gx1,gy0,gy1=ii[0]+.9,ii[1]-.9,ii[2]+.9,ly-LW-.9
xm=(gx0+gx1)/2; cam=.75
caja('Parterre',gx0,gx1,gy0,gy1,ZP-.1,ZP+.03,HUE,'Jardin',2); caja('Sendero',xm-cam,xm+cam,gy0-.02,gy1+.02,ZP-.1,ZP+.04,TIE,'Jardin',2)
for a,b in((gx0,xm-cam),(xm+cam,gx1)):
    for yy in(gy0,gy1): 
        caja('Seto (interior)',a+.05,b-.05,yy-.12,yy+.12,ZP,ZP+.42,HOJA[2],'Jardin',2); mata('Seto',((a+b)/2,yy,ZP+.27),(b-a)/2,.2,.24,3200,t=.05,lleno=True)
    for xx in(a,b): caja('Seto (interior)',xx-.12,xx+.12,gy0,gy1,ZP,ZP+.42,HOJA[2],'Jardin',2); mata('Seto',(xx,(gy0+gy1)/2,ZP+.27),.2,(gy1-gy0)/2,.24,1800,t=.05,lleno=True)
    m_=(a+b)/2; arbol(m_,(gy0+gy1)/2,ZP,2.3,1.35)
    for _ in range(12): 
        r=random.uniform(.2,.38); mata('Mata',(random.uniform(a+.6,b-.6),random.uniform(gy0+.6,gy1-.6),ZP+r*.8),r,r,r,420,t=.06)
for i in range(4):
    yy=Y(690)-i*1.25; xx0,xx1=X(955),X(1060); caja('Bancal de huerto',xx0,xx1,yy,yy+.8,ZH-.1,ZH+.08,HUE,'Fase 1',2)
    for j in range(9): mata('Hortaliza',(xx0+.3+j*.5,yy+.4,ZH+.17),.16,.16,.14,70,'Fase 1',.06)
arbol(X(735),Y(655),ZH,1.9,1.2)
# ---------- mobiliario (inventado)
def mesa(x,y,z,w,d,h,m=MAD):
    caja('Mesa',x-w/2,x+w/2,y-d/2,y+d/2,z+h-.06,z+h,m,'Mobiliario',2)
    for s in(-1,1): caja('Pata',x+s*(w/2-.14),x+s*(w/2-.06),y-d/2+.06,y+d/2-.06,z,z+h-.06,m,'Mobiliario',2)
mesa(X(507)+.35,Y(752),0,.62,1.35,.82,MAR)
revol('Jarra de bronce',[(0,0),(.05,0),(.09,.1),(.1,.17),(.05,.26),(.045,.3),(.065,.33)],(X(507)+.35,Y(752)+.35,.82),BRO,'Mobiliario',2)
revol('Cuenco',[(0,.01),(.05,0),(.05,.03),(.15,.1),(.14,.1),(.04,.05)],(X(507)+.35,Y(752)-.25,.82),BRO,'Mobiliario',2)
mesa(X(645),Y(750),0,.7,1.5,.78)
for dy in(-.3,.05,.32): revol('Rollo',[(0,-.16),(.028,-.16),(.028,.16),(0,.16)],(X(645)+dy*.2,Y(750)+dy,.81),mat('Papiro',color=(.72,.60,.40),rough=.9),'Mobiliario',2,10,R(math.pi/2,'Y')@R(dy,'X'))
def silla(x,y,z):
    caja('Taburete',x-.25,x+.25,y-.25,y+.25,z+.42,z+.47,TELA,'Mobiliario',2)
    for a in(-1,1):
        for b in(-1,1): caja('Taburete, pata',x+a*.23-.02,x+a*.23+.02,y+b*.23-.02,y+b*.23+.02,z,z+.42,BRO,'Mobiliario',2)
silla(X(622)-.1,Y(735),0); silla(X(668),Y(752),0)
def lampadario(x,y,z):
    revol('Candelabro',[(.0,.02),(.16,0),(.16,.03),(.03,.06),(.016,.12),(.014,1.3),(.03,1.34),(.1,1.36),(.1,1.39),(0,1.39)],(x,y,z),BRO,'Mobiliario',2,12)
    revol('Lucerna',[(0,0),(.05,0),(.06,.03),(.03,.05),(0,.05)],(x,y,z+1.39),BAR,'Mobiliario',2,12)
lampadario(X(594),Y(712),0); lampadario(X(594),Y(786),0)
def lecho(x,y,z,l,w,giro):
    x0_,x1_,y0_,y1_=(x-l/2,x+l/2,y-w/2,y+w/2) if not giro else (x-w/2,x+w/2,y-l/2,y+l/2)
    caja('Lecho',x0_,x1_,y0_,y1_,z+.28,z+.4,MAD,'Mobiliario',2); caja('Colchón',x0_+.03,x1_-.03,y0_+.03,y1_-.03,z+.4,z+.55,TELA,'Mobiliario',2)
    for a in(x0_+.05,x1_-.13):
        for b in(y0_+.05,y1_-.13): caja('Lecho, pata',a,a+.08,b,b+.08,z,z+.28,BRO,'Mobiliario',2)
    for k in(-.3,.3): xx,yy=(x+k*l,y) if not giro else (x,y+k*l); caja('Cojín',xx-.2,xx+.2,yy-.2,yy+.2,z+.55,z+.68,TELA2,'Mobiliario',2)
lecho(X(440),Y(512),0,2.6,1.05,False); lecho(X(382),Y(560),0,2.4,1.05,True); lecho(X(498),Y(545),0,2.2,1.0,True); mesa(X(440),Y(562),0,.8,.8,.5)
lecho(X(566),Y(515),.03,1.9,.95,False)
mesa(X(650),Y(905),ZP,1.1,.7,.6); lecho(X(650),Y(860),ZP,2.4,1.05,False); lecho(X(602),Y(905),ZP,2.2,1.05,True)
for i in range(4): anfora((X(655)+.0,Y(520)-i*.36,-.02),R(-.12,'Y'),'Mobiliario',2)
for s,m_ in((1,TELA),(-1,TELA)): # cortinas recogidas del tablino
    V=[];F=[];n=26; yb=Y(716)-.1 if s>0 else Y(787)+.1
    for i in range(n+1):
        for z,w_ in((3.42,.62),(1.5,.24),(.05,.4)): V.append((X(573)-.40+.05*math.sin(i*1.5),yb-s*w_*i/n,z))
    for i in range(n):
        for j in range(2): a=i*3+j; F.append((a,a+3,a+4,a+1))
    obj('Cortina',V,F,m_,'Mobiliario',2,smooth=True)
revol('Barra de cortina',[(.025,-2.0),(.025,2.0)],(X(573)-.40,Y(752),3.45),BRO,'Mobiliario',2,10,R(math.pi/2,'X'))
# ---------- entorno: peana
bx0,bx1,by0,by1=X(353)-4.2,X(1081)+6.8,Y(1419)-4.0,Y(495)+4.2
def terreno(n,x0,x1,y0,y1,za,zb_,m,ev): return obj(n,[(x0,y0,-2.6),(x1,y0,-2.6),(x1,y1,-2.6),(x0,y1,-2.6),(x0,y0,za),(x1,y0,za),(x1,y1,zb_),(x0,y1,zb_)],CF,m,'Entorno',ev)
zs,zn=ZP-.12,-.1; ex0,ex1,ey0,ey1=X(353)-g,X(1081)+g,Y(1419)-g,Y(495)+g
terreno('Decumanus norte',bx0,bx1,ey1,by1,zn,zn,CALLE,1); terreno('Decumanus sur',bx0,bx1,by0,ey0,zs-.05,zs,CALLE,1)
terreno('Cardo oeste',bx0,ex0,ey0,ey1,zs,zn,CALLE,1); terreno('Cardo maximus',ex1,bx1,ey0,ey1,zs,zn,CALLE,0)
for a,b,c,d,z in((353,573,495,874,-.06),(573,700,495,795,-.06),(700,1081,495,820,ZH-.06),(353,1081,874,1419,ZP-.06)): caja('Relleno',X(a),X(b),Y(d),Y(c),-2.6,z-.5,BASE,'Entorno',2)
caja('Fondo',-400,400,-400,400,-2.8,-2.6,mat('Fondo',color=(.42,.38,.32),rough=1),'Entorno',2)
# ---------- luz y cámaras
w=bpy.data.worlds.new('Cielo'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
sk=nt.nodes.new('ShaderNodeTexSky'); tipos=[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items]; print('cielo',tipos)
sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in tipos else tipos[0]
az=math.radians(195); el=math.radians(70); giro=math.radians(33) # el norte real queda 33º a la derecha del «arriba» de la planta
sk.sun_disc=False; sk.sun_elevation=el; sk.sun_rotation=az+giro; nt.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.17
sd=Vector((math.sin(az+giro)*math.cos(el),math.cos(az+giro)*math.cos(el),math.sin(el)))
l=bpy.data.lights.new('Sol','SUN'); l.energy=4.2; l.angle=.0093; l.color=(1,.94,.84); so=bpy.data.objects.new('Sol',l); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
def camara(n,p,t,f,ex=.2): 
    c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=400; o=bpy.data.objects.new(n,c); o['exposicion']=ex; o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
cc=Vector((X(717),Y(957),0))
S.camera=camara('1 Atrio',(X(353)+.75,Y(790),1.62),(X(573),Y(733),1.5),18,2.3)
camara('2 Planta abierta',cc+Vector((7,-30,54)),cc+Vector((1.5,-1.2,0)),33,.1)
camara('3 Peristilo',(X(738),Y(1330),ZP+1.75),(X(668),Y(1006),.55),24,.5)
camara('4 Exterior',cc+Vector((30,-38,24)),cc+Vector((.5,-1,0)),33,.1)
camara('5 Patio de vino',(X(1070),Y(822),2.7),(X(860),Y(610),.0),21)
camara('6 Mosaico',(X(400),Y(752),2.7),(X(472),Y(752),-.2),24,1.7)
o=camara('0 Planta',(X(717),Y(957),60),(X(717),Y(957),0),35); o.rotation_euler=(0,0,0); o.data.type='ORTHO'; o.data.ortho_scale=1000/K
S.render.engine='CYCLES'; S.cycles.samples=96; S.cycles.use_denoising=True; S.cycles.max_bounces=7; S.render.resolution_x,S.render.resolution_y=1600,1000
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=2.3
S.unit_settings.system='METRIC'
col('Fase 2').hide_render=True; col('Fase 2').hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQ,'casa-dofins.blend'),relative_remap=True)
print('OK',len(bpy.data.objects),'objetos',sum(len(m.polygons) for m in bpy.data.meshes),'caras')
