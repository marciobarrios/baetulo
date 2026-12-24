"""Termas públicas de Baetulo (s. I a. C.), reconstrucción paramétrica.
blender -b -P termas.py                    -> termas.blend
Distribución: panel «L'interior de les termes» del Museu de Badalona y plano de la ciudad (Carrer dels Arbres 3-22, fig. 1).
No hay planta acotada en línea: las medidas salen de ese plano, a más de 1 m por píxel, y de las fotos. Error de ±1 m.
Metros. x: de cardo II hacia el este; y: hacia la montaña; z=0: suelo de las salas de baño.
ev: 0 excavado, 1 deducido, 2 inventado."""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQ,'..','comun')); sys.dont_write_bytecode=True
from piezas import *
random.seed(9)
for n in('Muros','Suelos','Pinturas','Cubiertas','Columnas y vigas','Fase 1','Fase 2','Mobiliario','Jardin','Entorno'): col(n)
R=lambda a,e:Matrix.Rotation(a,3,e)
G=.6; H_=G/2; ZP=-.45                       # grosor de muro; palestra, tres peldaños más baja
X0,X1,X2,X3=.3,7.9,16.5,19.7                # ejes de los muros que van hacia la montaña
Y0,Y1,Y2,Y3,Y4=.3,10.6,17.7,23.6,29.9       # ejes de los muros paralelos a la costa
D=2.1                                       # altura de las puertas interiores
# ---------- materiales
pm=lambda n,f:mat(n,f,rough=.6)
PC,PT,PF,PP=pm('Estuco: caldarium','p_caldarium.jpg'),pm('Estuco: tepidarium','p_tepidarium.jpg'),pm('Estuco: frigidarium','p_frigidarium.jpg'),pm('Estuco: palestra','p_palestra.jpg')
BOV=mat('Bóveda estucada','boveda.jpg',rough=.8); HID=mat('Mortero hidráulico','hidraulico.jpg',3,rough=.5); SIG=mat('Opus signinum','signinum_gris.jpg',3,rough=.5)
TES=mat('Teselado blanco','teselado.jpg',2,rough=.4); FRA=mat('Franja negra','franja.jpg',1,rough=.4)
ROS=mat('Mosaico: roseta','roseta.jpg',rough=.35); DEL=mat('Mosaico: delfines','delfines.jpg',rough=.35)
EXT=mat('Mortero de la cubierta','hidraulico.jpg',3,(.92,.96,.98),rough=.9)
AG1=mat('Agua fría',color=(.10,.30,.30),rough=.02); AG2=mat('Agua caliente',color=(.16,.30,.25),rough=.02)
for m,a in((AG1,.55),(AG2,.5)): m['alfa']=a
HOL=mat('Hollín',color=(.012,.01,.01),rough=1); FUE=mat('Brasas',color=(1,.28,.05),rough=1); LLA=mat('Llama',color=(1,.72,.28),rough=1)
for m in(FUE,LLA): m['luce']=True
LINO=mat('Lino',color=(.74,.68,.56),rough=.95); BALA=mat('Cuero',color=(.34,.17,.08),rough=.8); MADC=mat('Suela de madera',color=(.45,.27,.13),rough=.8)
MARV=mat('Mármol veteado',color=(.70,.66,.58),rough=.3,ruido=2)
# ---------- superficies: solo se dibuja lo que se ve, así no quedan caras enterradas que ensucien la luz
def arco(h,t):
    """altura del hueco en t: dintel recto o medio punto"""
    if not h.get('arco'): return h['z1']
    c=(h['a']+h['b'])/2; r=(h['b']-h['a'])/2; return h['z1']-r+math.sqrt(max(0,r*r-(t-c)**2))
def hueco(a,b,z0,z1,arco=False): return dict(a=a,b=b,z0=z0,z1=z1,arco=arco)
def cortes(h,n=8):
    if not h.get('arco'): return [h['a'],h['b']]
    c=(h['a']+h['b'])/2; r=(h['b']-h['a'])/2; return [c-r*math.cos(math.pi*i/n) for i in range(n+1)]
def recorta(q,t0,t1,a0,a1,g):
    """parte del polígono q por encima (g=1) o por debajo (g=-1) de la recta que va de (t0,a0) a (t1,a1)"""
    d=[g*(z-(a0+(a1-a0)*(t-t0)/(t1-t0))) for t,z in q]; r=[]
    for i in range(len(q)):
        j=(i+1)%len(q)
        if d[i]>=-1e-7: r.append(q[i])
        if (d[i]>1e-7 and d[j]<-1e-7) or (d[i]<-1e-7 and d[j]>1e-7): k=d[i]/(d[i]-d[j]); r.append((q[i][0]+(q[j][0]-q[i][0])*k,q[i][1]+(q[j][1]-q[i][1])*k))
    return r
def pared(n,eje,f,a,b,cara,lo,hi,m,ev,huecos=(),franjas=(),extra=(),uv=None,c='Muros'):
    """Cara de un muro. eje 'x': plano y=f, t=x; 'y': plano x=f, t=y. cara: +1/-1, sentido de la normal.
    hi: altura o función de t. ev: valor, o [(hasta qué altura, valor)...]. Rejilla de vértices compartidos: sin rendijas."""
    top=hi if callable(hi) else (lambda t:hi)
    evs=ev if isinstance(ev,list) else [(99,ev)]
    ts=sorted({round(t,5) for t in [a,b,*[t for t in extra if a<t<b],*[t for h in huecos for t in cortes(h) if a<t<b]]})
    zm=max(top(t) for t in ts); zs=sorted({round(z,5) for z in [lo,zm,*franjas,*[z for z,_ in evs],*[z for h in huecos for z in(h['z0'],h['z1'],*([h['z1']-(h['b']-h['a'])/2] if h.get('arco') else []))]] if lo<=z<=zm})
    grupos={}
    for t0,t1 in zip(ts,ts[1:]):
        mt=(t0+t1)/2; h=next((h for h in huecos if h['a']<mt<h['b']),None)
        for z0,z1 in zip(zs,zs[1:]):
            mz=(z0+z1)/2; q=recorta([(t0,z0),(t1,z0),(t1,z1),(t0,z1)],t0,t1,top(t0),top(t1),-1)
            for h in(h for h in huecos if h['a']<mt<h['b'] and h['z0']<mz<h['z1']): q=recorta(q,t0,t1,arco(h,t0),arco(h,t1),1)
            q=[p for i,p in enumerate(q) if abs(p[0]-q[i-1][0])+abs(p[1]-q[i-1][1])>1e-4]
            if len(q)<3 or abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))<1e-5: continue
            grupos.setdefault(next(v for z,v in evs if mz<z),[]).append(q)
    s=cara*(1 if eje=='y' else -1)
    for v_,qs in grupos.items():
        V=[];F=[];U=[];nv={}
        for q in qs:
            if s<0: q=q[::-1]
            for t,z in q:
                k=(round(t,5),round(z,5))
                if k not in nv: nv[k]=len(V); V.append((t,f,z) if eje=='x' else (f,t,z))
            F.append([nv[(round(t,5),round(z,5))] for t,z in q]); U+=[(t/2.4,min(.995,(z-lo)/5)) for t,z in q]
        obj(n,V,F,m,c,v_,U if uv is not False else None)
def cara4(n,q,m,ev,c='Muros'): return obj(n,q,[tuple(range(len(q)))],m,c,ev)
def paso(n,eje,f0,f1,h,m,ev,suelo=None,fondo=None,c='Muros'):
    """Canto de un hueco entre los planos f0<f1. suelo: material del umbral; fondo: (plano, material) si es un nicho"""
    P=lambda t,f,z:(t,f,z) if eje=='x' else (f,t,z); g=1 if eje=='x' else -1
    a,b,z0=h['a'],h['b'],h['z0']; q=lambda *p:cara4(n,list(p)[::g],m,ev,c)
    ts=cortes(h); sp=arco(h,a)
    if sp-z0>1e-3: q(P(a,f0,z0),P(a,f1,z0),P(a,f1,sp),P(a,f0,sp)); q(P(b,f1,z0),P(b,f0,z0),P(b,f0,sp),P(b,f1,sp))
    V=[];F=[]
    for t in ts: V+=[P(t,f0,arco(h,t)),P(t,f1,arco(h,t))]
    for i in range(len(ts)-1): F.append((2*i,2*i+1,2*i+3,2*i+2)[::g])
    obj(n,V,F,m,c,ev,smooth=True)
    if suelo is not None: cara4(n+', umbral',[P(a,f0,z0),P(b,f0,z0),P(b,f1,z0),P(a,f1,z0)][::g],suelo,ev,c)
    if fondo:
        f,mf,s=fondo; V=[P(a,f,z0),P(b,f,z0)]+[P(t,f,arco(h,t)) for t in reversed(ts)]; obj(n,V,[tuple(range(len(V)))[::g*s]],mf,c,ev)
def suelo(n,x0,x1,y0,y1,z,m,ev,uv=None): return obj(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,'Suelos',ev,uv and [(0,0),(1,0),(1,1),(0,1)])
def losa(n,x0,x1,y0,y1,z0,z1,m,ev,c='Suelos'): return caja(n,x0,x1,y0,y1,z0,z1,m,c,ev)
def boveda(n,x0,x1,yc,r,zs,m,ev,seg=28):
    """cañón de eje x, visto desde dentro; UV en metros"""
    V=[];F=[];U=[];nx=max(1,round((x1-x0)/1.5))
    for i in range(nx+1):
        for j in range(seg+1): a=math.pi*j/seg; V.append((x0+(x1-x0)*i/nx,yc-r*math.cos(a),zs+r*math.sin(a)))
    for i in range(nx):
        for j in range(seg):
            k=i*(seg+1)+j; F.append((k,k+1,k+seg+2,k+seg+1)); s=lambda i,j:((x1-x0)*i/nx/1.5,math.pi*r*j/seg/1.5); U+=[s(i,j),s(i,j+1),s(i+1,j+1),s(i+1,j)]
    return obj(n,V,F,m,'Cubiertas',ev,U,smooth=True)
def trasdos(n,x0,x1,yc,R_,zc,zb,m,seg=20):
    """lomo exterior de la bóveda, desde la altura zb"""
    a0=math.asin(min(1,max(0,(zb-zc)/R_))); V=[];F=[]
    for x in(x0,x1):
        for j in range(seg+1): a=a0+(math.pi-2*a0)*j/seg; V.append((x,yc-R_*math.cos(a),zc+R_*math.sin(a)))
    for j in range(seg): F.append((j,seg+1+j,seg+2+j,j+1))
    obj(n,V,F,m,'Cubiertas',2,smooth=True); return R_*math.cos(a0)
circ=lambda c,r,z,n=28:[c-r*math.cos(math.pi*i/n) for i in range(n+1)]
# ---------- salas abovedadas
ex=[(1.25,0),(99,1)] # lo conservado llega a 1-1,5 m; por encima es deducción
def sala_bovedada(n,x0,x1,y0,y1,zs,m,hN,hS,hO,hE,evl=1,ev=ex):
    yc,r=(y0+y1)/2,(y1-y0)/2; lun=lambda t:zs+math.sqrt(max(0,r*r-(t-yc)**2)); cs=circ(yc,r,zs)
    zss=[z for z,_ in ev if z<90]
    pared(n+', muro norte','x',y1,x0,x1,-1,0,zs,m,ev,hN); pared(n+', muro sur','x',y0,x0,x1,1,0,zs,m,ev,hS)
    pared(n+', muro oeste','y',x0,y0,y1,1,0,lun,m,ev,hO,[zs],cs); pared(n+', muro este','y',x1,y0,y1,-1,0,lun,m,ev,hE,[zs],cs)
    boveda(n+', bóveda',x0,x1,yc,r,zs,BOV,evl)
CX0,CX1,CY0,CY1=X1+H_,X3-H_,Y3+H_,Y4-H_; TX0,TX1,TY0,TY1=X1+H_,X2-H_,Y2+H_,Y3-H_; FX0,FX1,FY0,FY1=X1+H_,X2-H_,Y1+H_,Y2-H_
VC,VT=2.75,2.65                                             # arranque de las bóvedas
BX0,BX1=16.25,16.8                                          # murete de la piscina caliente
nichosC=[hueco(x,x+.52,1.15,1.95,True) for x in(9.1,10.2,11.3,12.4,13.5,14.6,17.7)]
nichosT=[hueco(y,y+.55,1.15,1.9,True) for y in(18.55,19.45,20.35,21.25,22.15)]
pCT=hueco(11.05,11.95,0,D); pTF=hueco(14.0,14.9,0,D); pFP=hueco(13.7,14.9,0,2.4)
vC=hueco(26.0,27.5,3.5,4.7,True); vCe=hueco(26.35,27.15,3.75,4.45); vT=hueco(20.15,21.15,3.5,4.4,True)
sala_bovedada('Caldarium',CX0,CX1,CY0,CY1,VC,PC,nichosC,[pCT],[vC],[vCe])
sala_bovedada('Tepidarium',TX0,TX1,TY0,TY1,VT,PT,[pCT],[pTF],nichosT+[vT],[])
# frigidarium y vestuario: sala alta con armadura de madera
ZF=4.3; yr=(FY0+FY1)/2; HR=1.75; techo=lambda t:ZF+.035+HR*(1-abs(t-yr)/((FY1-FY0)/2))
vF=hueco(13.6,14.6,3.0,3.8,True); vFo=hueco(13.45,14.85,3.4,4.75,True); vFs=[hueco(x,x+.9,3.1,3.85) for x in(9.2,11.4,13.85)]
pared('Frigidarium, muro norte','x',FY1,FX0,FX1,-1,0,ZF+.035,PF,ex,[pTF]); pared('Frigidarium, muro sur','x',FY0,FX0,FX1,1,0,ZF+.035,PF,ex,[pFP]+vFs)
pared('Frigidarium, muro oeste','y',FX0,FY0,FY1,1,0,techo,PF,ex,[vFo],[ZF],[yr]); pared('Frigidarium, muro este','y',FX1,FY0,FY1,-1,0,techo,PF,ex,[],[ZF],[yr])
# ---------- cantos de puertas, ventanas y nichos
paso('Puerta del caldarium','x',TY1,CY0,pCT,CAL,1,suelo=MARV); paso('Puerta del tepidarium','x',FY1,TY0,pTF,CAL,1,suelo=MARV); paso('Puerta del frigidarium','x',Y1-H_,FY0,pFP,CAL,1,suelo=PIEDRA)
for h in nichosC: paso('Nicho del caldarium','x',CY1,CY1+.36,h,CAL,0,suelo=HID,fondo=(CY1+.36,CAL,1))
for h in nichosT: paso('Nicho del tepidarium','y',TX0-.36,TX0,h,CAL,0,suelo=HID,fondo=(TX0-.36,CAL,-1))
paso('Ventana del caldarium','y',X1-H_,CX0,vC,CAL,2,suelo=CAL); paso('Ventana del caldarium','y',CX1,X3+H_,vCe,CAL,2,suelo=CAL); paso('Ventana del tepidarium','y',X1-H_,TX0,vT,CAL,2,suelo=CAL)
paso('Ventana del frigidarium','y',X1-H_,FX0,vFo,CAL,2,suelo=CAL)
for h in vFs: paso('Ventana del frigidarium','x',Y1-H_,FY0,h,CAL,2,suelo=CAL)
# repisa de los nichos: moldura que sobresale, como en las fotos
losa('Repisa de los nichos',CX0,CX1,CY1-.09,CY1,1.03,1.15,CAL,0,'Muros'); losa('Repisa de los nichos',TX0,TX0+.09,TY0,TY1,1.03,1.15,CAL,0,'Muros')
def reja(eje,f,h):
    c=lambda a,b,z0,z1,g=.02:caja('Celosía',*((a,b,f-g,f+g) if eje=='x' else (f-g,f+g,a,b)),z0,z1,MAD,'Columnas y vigas',2)
    n=max(2,round((h['b']-h['a'])/.35))
    for i in range(1,n): t=h['a']+(h['b']-h['a'])*i/n; c(t-.02,t+.02,h['z0'],arco(h,t))
    z=(h['z0']+h['z1'])/2; r=(h['b']-h['a'])/2; w=0 if not h['arco'] or z<h['z1']-r else r-math.sqrt(max(0,r*r-(z-h['z1']+r)**2)); c(h['a']+w,h['b']-w,z-.02,z+.02)
reja('y',X1,vC); reja('y',X3,vCe); reja('y',X1,vT); reja('y',X1,vFo)
for h in vFs: reja('x',Y1,h)
# ---------- suelos
# caldarium: campo blanco con los dos mosaicos; huecos exactos para no montar unos planos en otros
rx,ry,rl=12.45,27.0,.8; dx0,dx1,dy0,dy1=8.75,10.75,CY0,CY0+1.8
def campo(n,x0,x1,y0,y1,z,m,ev,fuera):
    xs=sorted({x0,x1,*[v for q in fuera for v in q[:2]]}); ys=sorted({y0,y1,*[v for q in fuera for v in q[2:]]})
    V=[];F=[]
    for b in ys: V+=[(a,b,z) for a in xs]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            cx,cy=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2
            if not any(q[0]<cx<q[1] and q[2]<cy<q[3] for q in fuera): k=j*len(xs)+i; F.append((k,k+1,k+1+len(xs),k+len(xs)))
    obj(n,V,F,m,'Suelos',ev)
fr=(15.75,15.95)
campo('Caldarium, pavimento de teselas',CX0,BX0-.4,CY0,CY1,0,TES,0,[(rx-rl,rx+rl,ry-rl,ry+rl),(dx0,dx1,dy0,dy1),(fr[0]-.22,fr[1]-.22,CY0+.35,CY1-.35)])
suelo('Mosaico de la roseta',rx-rl,rx+rl,ry-rl,ry+rl,0,ROS,0,True)
obj('Mosaico de los delfines del labrum',[(dx0,dy0,0),(dx1,dy0,0),(dx1,dy1,0),(dx0,dy1,0)],[(0,1,2,3)],DEL,'Suelos',0,[(0,0),(1,0),(1,1),(0,1)])
suelo('Franja negra junto a la piscina',fr[0]-.22,fr[1]-.22,CY0+.35,CY1-.35,0,FRA,0)
suelo('Tepidarium, opus signinum',TX0,TX1,TY0,TY1,0,SIG,0)
PX1,PY0=12.3,13.9; bo=.3; zf=-.8 # piscina fría: ángulo noroeste
campo('Frigidarium, opus signinum',FX0,FX1,FY0,FY1,0,SIG,0,[(FX0,PX1+bo,PY0-bo,FY1)])
# ---------- piscina de agua fría
def foso(n,x0,x1,y0,y1,zt,zb,m,ev,lados='NSEO'):
    if 'S' in lados: cara4(n,[(x0,y0,zb),(x0,y0,zt),(x1,y0,zt),(x1,y0,zb)],m,ev)
    if 'N' in lados: cara4(n,[(x1,y1,zb),(x1,y1,zt),(x0,y1,zt),(x0,y1,zb)],m,ev)
    if 'O' in lados: cara4(n,[(x0,y1,zb),(x0,y1,zt),(x0,y0,zt),(x0,y0,zb)],m,ev)
    if 'E' in lados: cara4(n,[(x1,y0,zb),(x1,y0,zt),(x1,y1,zt),(x1,y1,zb)],m,ev)
    cara4(n+', fondo',[(x0,y0,zb),(x1,y0,zb),(x1,y1,zb),(x0,y1,zb)],m,ev,'Suelos')
zb_=.2 # brocal
foso('Piscina fría',FX0,PX1,PY0,FY1,zb_,zf,HID,0,'SE')
cara4('Piscina fría',[(PX1,FY1,zf),(PX1,FY1,0),(FX0,FY1,0),(FX0,FY1,zf)],HID,0); cara4('Piscina fría',[(FX0,FY1,zf),(FX0,FY1,0),(FX0,PY0,0),(FX0,PY0,zf)],HID,0)
def brocal(n,L,z,m,ev):
    """borde en L de la piscina: tapa y cara exterior"""
    x0,x1,x2,y0,y1,y2=L; obj(n,[(x0,y0,z),(x2,y0,z),(x2,y2,z),(x1,y2,z),(x1,y1,z),(x0,y1,z)],[(0,1,4,5),(1,2,3,4)],m,'Suelos',ev)
    cara4(n,[(x0,y0,0),(x2,y0,0),(x2,y0,z),(x0,y0,z)],m,ev); cara4(n,[(x2,y0,0),(x2,y2,0),(x2,y2,z),(x2,y0,z)],m,ev)
brocal('Piscina fría, brocal',(FX0,PX1,PX1+bo,PY0-bo,PY0,FY1),zb_,HID,0)
losa('Piscina fría, peldaño',PX1-.7,PX1-.35,PY0,PY0+1.3,zf,-.5,HID,1); losa('Piscina fría, peldaño',PX1-.35,PX1,PY0,PY0+1.3,zf,-.15,HID,1)
def agua(n,x0,x1,y0,y1,z,m):
    """en cuadros de medio metro: la página guarda su luz en los vértices"""
    a,b=round((x1-x0)/.5),round((y1-y0)/.5); obj(n,[(x0+(x1-x0)*i/a,y0+(y1-y0)*j/b,z) for j in range(b+1) for i in range(a+1)],[(k:=j*(a+1)+i,k+1,k+a+2,k+a+1) for j in range(b) for i in range(a)],m,'Jardin',1,smooth=True)
agua('Agua de la piscina fría',FX0,PX1,PY0,FY1,-.02,AG1)
# ---------- piscina caliente (alveus): murete con escalón, banco interior y fondo sobre el hipocausto
losa('Alveus, escalón',BX0-.4,BX0,CY0,CY1,0,.24,HID,0); losa('Alveus, murete',BX0,BX1,CY0,CY1,0,.5,HID,0)
losa('Alveus, banco para sentarse',BX1,BX1+.4,CY0,CY1,0,.2,HID,0)
suelo('Alveus, fondo',BX1+.4,CX1,CY0,CY1,0,HID,0)
agua('Agua de la piscina caliente',BX1,CX1,CY0,CY1,.38,AG2)
# ---------- labrum: pila de agua fresca sobre el recuadro de los delfines
lx,ly=(dx0+dx1)/2,dy0+.82
revol('Labrum',[(0,0),(.26,0),(.26,.07),(.18,.11),(.13,.2),(.12,.6),(.16,.72),(.3,.78),(.56,.9),(.62,1.0),(.62,1.04),(.55,1.04),(.5,.95),(.2,.86),(0,.85)],(lx,ly,0),MAR,'Mobiliario',1,36)
revol('Agua del labrum',[(0,0),(.53,0)],(lx,ly,.985),AG1,'Jardin',1,28); revol('Labrum, surtidor',[(.03,.85),(.035,1.2),(.055,1.24),(.03,1.28),(0,1.29)],(lx,ly,0),BRO,'Mobiliario',2,12)
# ---------- exterior de las salas de baño
ZW=4.15 # coronación de los muros
def fuera(n,eje,f,a,b,cara,lo,hi,ev=1,huecos=(),extra=()): pared(n,eje,f,a,b,cara,lo,hi,CAL,ev,huecos,(),extra,uv=False)
yT,yC=(TY0+TY1)/2,(CY0+CY1)/2; RT,RC=(TY1-TY0)/2+.42,(CY1-CY0)/2+.42
wT=trasdos('Tepidarium, trasdós',X1-H_,X2+H_,yT,RT,VT,ZW,EXT); wC=trasdos('Caldarium, trasdós',X1-H_,X3+H_,yC,RC,VC,ZW,EXT)
lomo=lambda t:max(ZW,VT+math.sqrt(max(0,RT*RT-(t-yT)**2)) if abs(t-yT)<wT else ZW,VC+math.sqrt(max(0,RC*RC-(t-yC)**2)) if abs(t-yC)<wC else ZW)
cl=[yT-wT*math.cos(math.pi*i/20) for i in range(21)]+[yC-wC*math.cos(math.pi*i/20) for i in range(21)]
ZV=3.35 # cubierta del vestuario y del almacén contra las salas
fuera('Salas de baño, fachada oeste','y',X1-H_,Y2+H_,Y4+H_,-1,-.6,lomo,1,[vT,vC],cl); fuera('Caldarium, fachada este','y',X3+H_,Y3-H_,Y4+H_,1,-1,lomo,1,[vCe],cl)
fuera('Tepidarium, lado este','y',X2+H_,Y2-H_,Y3-H_,1,-.6,lomo,1,(),cl); fuera('Caldarium, fachada norte','x',Y4+H_,X1-H_,X3+H_,1,-.6,ZW)
fuera('Caldarium, lado sur','x',Y3-H_,X2+H_,X3+H_,-1,-.6,ZW,1,[hueco(17.75,18.65,-.45,.55,True)])
def tapa(x0,x1,y0,y1,z,n='Coronación del muro'):
    if y1-y0>.005 and x1-x0>.005: obj(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],EXT,'Cubiertas',2)
tapa(X1-H_,X2+H_,Y2+H_,yT-wT,ZW); tapa(X1-H_,X2+H_,yT+wT,yC-wC,ZW); tapa(X2+H_,X3+H_,Y3-H_,yC-wC,ZW); tapa(X1-H_,X3+H_,yC+wC,Y4+H_,ZW)
# frigidarium por fuera: hastiales y aleros
tj=lambda t:ZF+.05+HR*(1-abs(t-yr)/((FY1-FY0)/2))+.02
za=tj(Y1-H_)
fuera('Frigidarium, fachada sur','x',Y1-H_,X1-H_,X2+H_,-1,-.6,za,1,[pFP]+vFs); fuera('Frigidarium, hastial oeste','y',X1-H_,Y1-H_,Y2+H_,-1,-.6,lambda t:tj(t),1,[vFo],[yr]); fuera('Frigidarium, hastial este','y',X2+H_,Y1-H_,Y2+H_,1,-.6,lambda t:tj(t),1,(),[yr])
fuera('Frigidarium, lado norte','x',Y2+H_,X1-H_,X2+H_,1,VT,ZW,1)
zc=tj(yr)
faldon('frigidarium sur',[(X1-H_-.25,Y1-H_-.02,za),(X2+H_+.25,Y1-H_-.02,za),(X2+H_+.25,yr,zc),(X1-H_-.25,yr,zc)],vigas=False,vuelo=.35)
faldon('frigidarium norte',[(X2+H_+.25,Y2+H_+.02,za),(X1-H_-.25,Y2+H_+.02,za),(X1-H_-.25,yr,zc),(X2+H_+.25,yr,zc)],vigas=False,vuelo=.1)
for a,b in((FY0,FY0+.16),(FY1-.16,FY1)): caja('Solera',FX0,FX1,a,b,ZF-.16,ZF+.06,MAD,'Cubiertas',2)
cumb('frigidarium',(X1-H_-.25,yr,zc+.02),(X2+H_+.25,yr,zc+.02))
for i in range(4): # cerchas
    x=FX0+1.1+(FX1-FX0-2.2)*i/3; caja('Cercha, tirante',x-.11,x+.11,FY0,FY1,ZF-.2,ZF+.03,MAD,'Cubiertas',2); caja('Cercha, pendolón',x-.08,x+.08,yr-.08,yr+.08,ZF+.03,ZF+HR-.1,MAD,'Cubiertas',2)
    for s in(-1,1):
        L=(FY1-FY0)/2; V=[]
        for z in(-.2,-.03): V+=[(x-.09,yr,ZF+HR+z),(x+.09,yr,ZF+HR+z),(x+.09,yr+s*L,ZF+z),(x-.09,yr+s*L,ZF+z)]
        obj('Cercha, par',V,CF,MAD,'Cubiertas',2)
# ---------- cierre de la palestra y dependencias
ZM=2.75; P0,P1,Q0,Q1=X0-H_,X3+H_,Y0-H_,Y4+H_
calle=hueco(3.6,5.0,ZP,2.0); ser=hueco(17.6,18.6,ZP,ZP+D)
fuera('Palestra, fachada al cardo II','y',P0,Q0,Y2-H_,-1,-1.3,ZM,1,[calle]); fuera('Palestra, cierre sur','x',Q0,P0,P1,-1,-1.6,ZM,2); fuera('Palestra, cierre este','y',P1,Q0,Y3-H_,1,-1.6,ZM,2)
pin=lambda n,eje,f,a,b,c,hi,h=(),ev=1:pared(n,eje,f,a,b,c,ZP,hi,PP,ev,h)
pin('Palestra, muro oeste','y',X0+H_,Y0+H_,Y2-H_,1,ZM,[calle]); pin('Palestra, muro sur','x',Y0+H_,X0+H_,X3-H_,1,ZM,(),2); pin('Palestra, muro este','y',X3-H_,Y0+H_,Y1-H_,-1,ZM,(),2)
paso('Puerta de la calle','y',P0,X0+H_,calle,CAL,1,suelo=PIEDRA)
for q in((P0,X0+H_,Q0,Y2-H_),(X0+H_,P1,Q0,Y0+H_),(X3-H_,P1,Y0+H_,Y3-H_)): obj('Coronación de la tapia',[(q[0],q[2],ZM),(q[1],q[2],ZM),(q[1],q[3],ZM),(q[0],q[3],ZM)],[(0,1,2,3)],EXT,'Muros',2)
# las fachadas del frigidarium que dan a la palestra llevan zócalo rojo
pared('Palestra, zócalo','x',Y1-H_-.015,X1-H_,X2+H_,-1,ZP,ZP+1.3,PP,2,[hueco(pFP['a'],pFP['b'],ZP,ZP+1.3)]); pared('Palestra, zócalo','y',X1-H_-.015,Y1-H_-.015,Y2-H_,-1,ZP,ZP+1.3,PP,2)
# vestuario: parte de la palestra, cerrada más tarde
vp=hueco(4.2,5.3,ZP,ZP+D); VX0,VX1,VY0,VY1=X0+H_,X1-H_,Y2+H_,Y3-H_; ladera=lambda t:2.35+(ZV-2.35)*(t-P0)/(VX1-P0)
pared('Vestuario, muro sur','x',Y2-H_,X0+H_,X1-H_,-1,ZP,ladera,PP,[(.8,0),(99,1)],[vp]); pared('Vestuario, muro sur','x',VY0,VX0,VX1,1,ZP,ladera,PP,[(.8,0),(99,1)],[vp])
pared('Vestuario, muro norte','x',VY1,VX0,VX1,-1,ZP,ladera,PP,[(.8,0),(99,1)]); pared('Vestuario, muro oeste','y',VX0,VY0,VY1,1,ZP,ladera(VX0),PP,[(.8,0),(99,1)],[hueco(20.2,20.9,1.2,1.8)]); pared('Vestuario, muro este','y',VX1-.012,VY0,VY1,-1,ZP,ZV,PP,[(.8,0),(99,1)])
paso('Puerta del vestuario','x',Y2-H_,VY0,vp,CAL,1,suelo=PIEDRA); paso('Ventana del vestuario','y',P0,VX0,hueco(20.2,20.9,1.2,1.8),CAL,2,suelo=CAL)
fuera('Vestuario y almacén, fachada al cardo II','y',P0,Y2-H_,Q1,-1,-1,2.35,1,[hueco(20.2,20.9,1.2,1.8)]); fuera('Almacén, fachada norte','x',Q1,P0,X1-H_,1,-.6,ladera,2)
faldon('vestuario',[(P0-.05,Q1+.1,2.37),(P0-.05,Y2-H_-.1,2.37),(VX1-.02,Y2-H_-.1,ZV+.02),(VX1-.02,Q1+.1,ZV+.02)],vuelo=.3)
# ---------- corte de los muros: solo se ve al quitar la cubierta
def corte(eje,f0,f1,z0,z1,a,b,extra=()):
    F_=lambda z:z if callable(z) else (lambda t:z)
    z0,z1=F_(z0),F_(z1); ts=sorted({a,b,*[t for t in extra if a<t<b]}); P=(lambda t,f,z:(t,f,z)) if eje=='x' else (lambda t,f,z:(f,t,z)); V=[]
    for t in ts: V+=[P(t,f0,z0(t)),P(t,f1,z1(t))]
    obj('Corte del muro',V,[(2*i,2*i+2,2*i+3,2*i+1)[::1 if eje=='x' else -1] for i in range(len(ts)-1)],CAL,'Muros',2)
E0,E1=X1-H_,X2+H_; lunC=lambda t:VC+math.sqrt(max(0,(CY1-CY0)**2/4-(t-yC)**2)); lunT=lambda t:VT+math.sqrt(max(0,(TY1-TY0)**2/4-(t-yT)**2)); zi_=ZF+.035
corte('x',CY1,Q1,VC,ZW,E0,P1); corte('x',TY1,CY0,VT,VC,E0,E1); corte('x',Y3-H_,CY0,ZW,VC,E1,P1); corte('x',FY1,TY0,zi_,VT,E0,E1); corte('x',Y1-H_,FY0,za,zi_,E0,E1)
for q,l,h,a,b,cx in((CX0,lomo,lunC,CY0,CY1,cl+circ(yC,(CY1-CY0)/2,0)),(TX0,lomo,lunT,TY0,TY1,cl+circ(yT,(TY1-TY0)/2,0)),(FX0,tj,techo,FY0,FY1,[yr])): corte('y',E0,q,l,h,a,b,cx)
for q,l,h,a,b,cx in((CX1,lomo,lunC,CY0,CY1,cl+circ(yC,(CY1-CY0)/2,0)),(TX1,lomo,lunT,TY0,TY1,cl+circ(yT,(TY1-TY0)/2,0)),(FX1,tj,techo,FY0,FY1,[yr])): corte('y',q,P1 if q==CX1 else E1,h,l,a,b,cx)
corte('x',Y2-H_,VY0,ladera,ladera,P0,VX1); corte('x',VY1,Q1,ladera,ladera,P0,VX1); corte('y',P0,VX0,2.35,ladera(VX0),VY0,VY1) # el almacén, sin recrear, queda macizo
# ---------- palestra: patio de arena con pórtico al norte y al oeste
AR=mat('Arena batida','dirt_floor_Diffuse.jpg',2.8,(.95,.90,.78))
xa,ya=3.3,7.6 # línea de columnas
suelo('Palestra, patio de arena',xa+.2,X3-H_,Y0+H_,ya-.2,ZP-.06,AR,1)
for q in((X0+H_,xa+.2,Y0+H_,ya-.2),(X0+H_,X3-H_,ya-.2,Y1-H_),(X0+H_,X1-H_,Y1-H_,Y2-H_)): suelo('Palestra, suelo del pórtico',*q,ZP,SIG,1)
cara4('Palestra, bordillo',[(xa+.2,ya-.2,ZP-.06),(xa+.2,ya-.2,ZP),(xa+.2,Y0+H_,ZP),(xa+.2,Y0+H_,ZP-.06)][::-1],PIEDRA,1,'Suelos'); cara4('Palestra, bordillo',[(xa+.2,ya-.2,ZP-.06),(X3-H_,ya-.2,ZP-.06),(X3-H_,ya-.2,ZP),(xa+.2,ya-.2,ZP)],PIEDRA,1,'Suelos')
suelo('Vestuario, suelo',VX0,VX1,VY0,VY1,ZP,SIG,0)
for i in range(2): losa('Peldaño del frigidarium',pFP['a']-.25,pFP['b']+.25,Y1-H_-.35*(2-i),Y1-H_-.02,ZP,ZP+.15*(i+1),PIEDRA,2)
def columna(x,y,z0,z1,r=.19):
    h=z1-z0; caja('Plinto',x-.25,x+.25,y-.25,y+.25,z0,z0+.08,PIEDRA,'Columnas y vigas',1)
    revol('Columna',[(.24,.08),(.25,.13),(.21,.17),(r,.2),(r*.99,1.1)],(x,y,z0),ROJO,'Columnas y vigas',1); revol('Columna',[(r,1.1),(r*.98,1.12),(r*.84,h-.24),(r*.98,h-.2),(r*.88,h-.17),(.23,h-.08),(.23,h-.07)],(x,y,z0),CAL,'Columnas y vigas',1)
    caja('Ábaco',x-.25,x+.25,y-.25,y+.25,z1-.07,z1,CAL,'Columnas y vigas',1)
zc_=2.05
for x in(xa,5.9,8.5,11.1,13.7,16.3,18.7): columna(x,ya,ZP,zc_)
for y in(2.9,5.4): columna(xa,y,ZP,zc_)
columna(xa,10.8,ZP,zc_); columna(xa,14.0,ZP,zc_)
caja('Arquitrabe',xa-.14,X3-H_,ya-.14,ya+.14,zc_,zc_+.25,MAD,'Columnas y vigas',2); caja('Arquitrabe',xa-.14,xa+.14,Y0+H_,ya-.14,zc_,zc_+.25,MAD,'Columnas y vigas',2); caja('Arquitrabe',xa-.14,xa+.14,ya+.14,Y2-H_,zc_,zc_+.25,MAD,'Columnas y vigas',2)
zi,ze=2.34,3.1; zw=ZM+.02
faldon('pórtico norte',[(xa,ya-.1,zi),(X3-H_,ya-.1,zi),(X3-H_,Y1-H_-.02,2.98),(xa,Y1-H_-.02,2.98)],vuelo=.3)
faldon('pórtico oeste',[(xa+.1,Y0+H_,zi),(xa+.1,Y2-H_-.02,zi),(X0+H_-.02,Y2-H_-.02,2.95),(X0+H_-.02,Y0+H_,2.95)],vuelo=.3)
# ---------- horno (praefurnium) y paso de servicio
SX0,SX1=X2+H_,X3-H_; pared('Paso de servicio, frente','x',Y1-H_,SX0,SX1,-1,ZP,ZM,PP,2,[ser]); fuera('Paso de servicio, frente','x',Y1+H_,SX0,SX1,1,ZP,ZM,2,[ser]); paso('Puerta de servicio','x',Y1-H_,Y1+H_,ser,CAL,2,suelo=TIE)
obj('Coronación de la tapia',[(SX0,Y1-H_,ZM),(SX1,Y1-H_,ZM),(SX1,Y1+H_,ZM),(SX0,Y1+H_,ZM)],[(0,1,2,3)],EXT,'Muros',2)
suelo('Paso de servicio y horno',SX0,SX1,Y1+H_,Y3-H_,ZP,TIE,1); fuera('Paso de servicio, muro este','y',SX1,Y1+H_,Y3-H_,-1,ZP,ZM,2)
bh=hueco(17.75,18.65,-.45,.55,True); paso('Boca del horno (praefurnium)','x',Y3-H_,CY0-.03,bh,HOL,1,suelo=HOL,fondo=(CY0-.03,HOL,1))
revol('Brasas',[(0,.16),(.2,.13),(.34,.02)],(18.2,Y3-.1,ZP),FUE,'Mobiliario',2,14)
for i in range(6): a=i*1.05; revol('Llama',[(0,0),(.045,.05),(.03,.16),(0,.27+.06*(i%3))],(18.2+.17*math.cos(a),Y3-.1+.13*math.sin(a),ZP+.1),LLA,'Mobiliario',2,8)
caja('Macizo de la caldera',SX0,17.55,Y3-H_-1.1,Y3-H_,ZP,.55,PIE,'Fase 1',2); revol('Caldera de bronce',[(0,0),(.36,0),(.4,.1),(.38,.85),(.3,1.05),(.12,1.12),(.12,1.18),(0,1.18)],(SX0+.4,Y3-H_-.55,.55),BRO,'Mobiliario',2,24)
for j in range(5):
    for i in range(7-j%2): revol('Leña',[(0,-.5),(.075,-.5),(.07,.5),(0,.5)],(SX0+.6,Y1+2.0+(i+.5*(j%2))*.155,ZP+.08+j*.135),MAD,'Mobiliario',2,7,R(math.pi/2,'Y')@R(random.uniform(-.05,.05),'X'))
# ---------- mobiliario (inventado)
def banco(x0,x1,y0,y1,z,h=.46,m=MAD,n='Banco'):
    caja(n,x0,x1,y0,y1,z+h-.06,z+h,m,'Mobiliario',2)
    largo=x1-x0>y1-y0
    for k in((x0+.1,x0+.18),(x1-.18,x1-.1)) if largo else ((y0+.1,y0+.18),(y1-.18,y1-.1)): caja(n+', pata',*((*k,y0+.04,y1-.04) if largo else (x0+.04,x1-.04,*k)),z,z+h-.06,m,'Mobiliario',2)
losa('Tepidarium, banco corrido',TX1-.42,TX1,TY0+.02,TY1-.02,0,.44,HID,1)
def unguentario(x,y,z,m=BAR,e=1): revol('Ungüentario',[(0,0),(.03*e,0),(.045*e,.04*e),(.035*e,.08*e),(.012*e,.11*e),(.012*e,.17*e),(.022*e,.18*e)],(x,y,z),m,'Mobiliario',2,12)
def toalla(x,y,z,w=.32,d=.24): caja('Lienzo de baño',x-w/2,x+w/2,y-d/2,y+d/2,z,z+.07,LINO,'Mobiliario',2); caja('Lienzo de baño',x-w/2+.01,x+w/2-.01,y-d/2+.01,y+d/2-.01,z+.075,z+.13,LINO,'Mobiliario',2)
def patera(x,y,z): revol('Pátera de bronce',[(0,.004),(.05,0),(.1,.03),(.11,.05),(.1,.045),(.045,.012),(0,.012)],(x,y,z),BRO,'Mobiliario',2,20); caja('Mango de la pátera',x+.1,x+.26,y-.012,y+.012,z+.035,z+.047,BRO,'Mobiliario',2)
def estrigilo(x,y,z): caja('Estrígil',x,x+.13,y-.01,y+.01,z,z+.012,BRO,'Mobiliario',2); revol('Estrígil',[(.012,0),(.016,.06),(.01,.13)],(x+.13,y,z+.012),BRO,'Mobiliario',2,6,R(math.pi/2,'Y'))
def lucerna(x,y,z,luz=6):
    revol('Lucerna',[(0,0),(.045,0),(.06,.025),(.045,.045),(.015,.04),(0,.04)],(x,y,z),BAR,'Mobiliario',2,14); revol('Llama',[(0,0),(.012,.012),(.008,.035),(0,.055)],(x+.045,y,z+.04),LLA,'Mobiliario',2,8)
    l=bpy.data.lights.new('Lucerna','POINT'); l.energy=luz*.12; l.color=(1,.68,.38); l.shadow_soft_size=.05; o=bpy.data.objects.new('Luz de lucerna',l); o.location=(x+.05,y,z+.14); S.collection.objects.link(o)
for i,h in enumerate(nichosC):
    x,y,z=(h['a']+h['b'])/2,CY1+.17,h['z0']
    (lambda:lucerna(x,y-.05,z,5),lambda:toalla(x,y,z),lambda:(unguentario(x-.1,y,z,BAR,1.2),unguentario(x+.08,y-.04,z,BRO)),lambda:lucerna(x,y-.05,z,5),lambda:patera(x-.08,y,z),lambda:toalla(x,y,z),lambda:lucerna(x,y-.05,z,5))[i]()
for i,h in enumerate(nichosT):
    x,y,z=TX0-.17,(h['a']+h['b'])/2,h['z0']
    (lambda:toalla(x,y,z,.24,.34),lambda:lucerna(x+.02,y,z,6),lambda:(unguentario(x,y-.12,z),unguentario(x+.03,y+.03,z,BRO,1.2),unguentario(x-.02,y+.15,z,BAR,1.3)),lambda:lucerna(x+.02,y,z,6),lambda:toalla(x,y,z,.24,.34))[i]()
for x,y in((BX0-.75,CY1-.7),(BX0-.62,CY1-.78)): caja('Sandalias de madera',x-.045,x+.045,y-.13,y+.13,.035,.055,MADC,'Mobiliario',2); caja('Sandalias de madera',x-.045,x+.045,y-.06,y-.02,0,.035,MADC,'Mobiliario',2); caja('Sandalias de madera',x-.045,x+.045,y+.03,y+.07,0,.035,MADC,'Mobiliario',2)
patera(BX0+.2,25.2,.5); toalla(BX0+.27,28.6,.5,.3,.4)
# braserillo del tepidarium, camilla de masaje y mesa de ungüentos
bx,by=11.6,20.6
revol('Brasero',[(0,.5),(.3,.5),(.4,.62),(.42,.68),(.36,.68),(.28,.58),(0,.56)],(bx,by,0),BRO,'Mobiliario',2,28); revol('Brasas',[(0,.655),(.2,.64),(.35,.6)],(bx,by,0),FUE,'Mobiliario',2,16)
for k in range(3): a=k*2.094+.4; caja('Brasero, pata',bx+.3*math.cos(a)-.025,bx+.3*math.cos(a)+.025,by+.3*math.sin(a)-.025,by+.3*math.sin(a)+.025,0,.55,BRO,'Mobiliario',2)
l=bpy.data.lights.new('Brasero','POINT'); l.energy=2.5; l.color=(1,.52,.24); l.shadow_soft_size=.3; o=bpy.data.objects.new('Luz de brasero',l); o.location=(bx,by,.95); S.collection.objects.link(o)
l=bpy.data.lights.new('Horno','POINT'); l.energy=25; l.color=(1,.42,.14); l.shadow_soft_size=.15; o=bpy.data.objects.new('Luz de horno',l); o.location=(18.2,Y3-.2,ZP+.55); S.collection.objects.link(o)
banco(9.0,10.95,18.35,19.05,0,.72,MAD,'Camilla de masaje'); caja('Camilla de masaje, lienzo',9.05,10.9,18.32,19.08,.72,.76,LINO,'Mobiliario',2)
caja('Mesa de ungüentos',11.4,11.95,18.2,18.65,0,.66,MAD,'Mobiliario',2); 
for x,y,m,e in((11.5,18.3,BAR,1.4),(11.62,18.45,BRO,1.2),(11.78,18.32,BAR,1.6)): unguentario(x,y,.66,m,e)
revol('Cuenco',[(0,.01),(.05,0),(.05,.03),(.12,.08),(.11,.08),(.04,.05)],(11.82,18.52,.66),BRO,'Mobiliario',2)
# frigidarium: hace de vestuario
def estante(x0,x1,y0,y1,z,n=5,prof='y'):
    L=(x1-x0) if prof=='y' else (y1-y0)
    for k in(0,1,2): caja('Taquillas, balda',x0,x1,y0,y1,z+.9+k*.42,z+.93+k*.42,MAD,'Mobiliario',2)
    for i in range(n+1):
        t=L*i/n; w=.015 if 0<i<n else .02
        caja('Taquillas, montante',*((max(x0,x0+t-w),min(x1,x0+t+w),y0,y1) if prof=='y' else (x0,x1,max(y0,y0+t-w),min(y1,y0+t+w))),z+.93,z+1.74,MAD,'Mobiliario',2)
    for i in range(n):
        for k in(0,1):
            if random.random()<.55: t=L*(i+.5)/n; w=L/n*.6; toalla(*((x0+t,(y0+y1)/2) if prof=='y' else ((x0+x1)/2,y0+t)),z+.93+k*.42,*((w,(y1-y0)*.7) if prof=='y' else ((x1-x0)*.7,w)))
estante(FX1-.36,FX1-.02,FY0+.6,FY0+4.6,0,8,'x'); banco(FX1-.5,FX1-.05,FY0+.5,FY0+4.7,0)
banco(9.0,12.4,FY0+.08,FY0+.5,0); toalla(10.3,FY0+.29,.46); 
revol('Cubo de madera',[(0,.02),(.15,0),(.18,.3),(.165,.3),(.14,.04)],(13.1,13.2,0),MAD,'Mobiliario',2,18)
# vestuario
estante(VX0+.02,VX0+.36,VY0+2.6,VY0+4.9,ZP,5,'x'); estante(VX0+.7,VX1-.3,VY1-.36,VY1-.02,ZP,9); banco(VX0+.7,VX1-.3,VY1-.8,VY1-.4,ZP); banco(VX1-.5,VX1-.06,VY0+.9,VY0+3.6,ZP); lucerna(VX1-.28,VY0+3.4,ZP+.46,4)
# palestra
def pesa(x,y,a): 
    r=R(a,'Z')@R(math.pi/2,'Y'); revol('Halterio',[(0,-.13),(.06,-.12),(.065,-.05),(.022,-.04),(.022,.04),(.065,.05),(.06,.12),(0,.13)],(x,y,ZP+.005),PIEDRA,'Mobiliario',2,14,r)
for x,y,a in((9.0,3.2,.3),(9.25,3.5,.5),(9.9,2.9,1.4)): pesa(x,y,a)
for x,y,r in((12.4,4.4,.14),(12.9,3.9,.09)): revol('Pelota de cuero',[(r*math.sin(math.pi*i/10),r-r*math.cos(math.pi*i/10)) for i in range(11)],(x,y,ZP-.06),BALA,'Mobiliario',2,18)
banco(9.4,11.6,Y1-H_-.55,Y1-H_-.12,ZP); banco(1.0,1.45,8.2,10.4,ZP)
revol('Tinaja de agua',[(0,0),(.16,0),(.34,.3),(.42,.65),(.36,.95),(.24,1.08),(.28,1.14),(.22,1.14),(.2,1.0)],(17.3,Y1-H_-.6,ZP),BAR,'Mobiliario',2,26)
caja('Mesa del cobrador',1.15,1.75,5.6,6.6,ZP+.72,ZP+.78,MAD,'Mobiliario',2)
for a in(1.2,1.62):
    for b in(5.66,6.46): caja('Mesa del cobrador, pata',a,a+.07,b,b+.07,ZP,ZP+.72,MAD,'Mobiliario',2)
lucerna(1.4,6.4,ZP+.78,3); revol('Caja de monedas',[(0,0),(.09,0),(.1,.09),(0,.09)],(1.42,5.95,ZP+.78),BRO,'Mobiliario',2,16)
# ---------- entorno, cielo y cámaras
bx0,bx1,by0,by1=P0-5.2,P1+5,Q0-5,Q1+5
caja('Calle',bx0,P0,by0,by1,-3,ZP-.05,CALLE,'Entorno',1); caja('Calle',P0,bx1,by0,Q0,-3,ZP-.2,CALLE,'Entorno',2); caja('Calle',P1,bx1,Q0,by1,-3,ZP-.1,CALLE,'Entorno',2); caja('Calle',P0,P1,Q1,by1,-3,-.05,CALLE,'Entorno',2)
w=bpy.data.worlds.new('Cielo'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); sk=nt.nodes.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'
sd=Vector((-190,-240,260)).normalized(); sk.sun_disc=False; sk.sun_elevation=math.asin(sd.z); sk.sun_rotation=math.atan2(sd.x,sd.y); nt.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.17
l=bpy.data.lights.new('Sol','SUN'); l.energy=4.2; l.angle=.0093; l.color=(1,.94,.84); so=bpy.data.objects.new('Sol',l); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
def camara(n,p,t,f,ex=.2):
    c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=300; o=bpy.data.objects.new(n,c); o['exposicion']=ex; o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
S.camera=camara('1 Caldarium',(9.0,28.9,1.62),(15.6,25.0,1.25),17,4.4)
camara('2 Planta abierta',(3.5,-12.5,31),(10.4,14.2,0),31,.1); camara('3 Tepidarium',(15.2,18.6,1.62),(9.0,22.0,1.2),17,4.6); camara('4 Exterior',(-15,-14,17),(9.5,14,1),31,.1)
camara('5 Frigidarium',(15.4,11.6,1.62),(9.2,16.2,.7),17,4.3); camara('6 Mosaicos',(14.6,24.5,2.3),(10.6,26.3,0),19,4.6); camara('7 Palestra',(16.5,2.0,1.2),(6.5,10.4,1.0),20,.4)
S.render.engine='CYCLES'; S.cycles.samples=64; S.cycles.use_denoising=True; S.cycles.max_bounces=8; S.cycles.sample_clamp_indirect=6; S.render.resolution_x,S.render.resolution_y=1600,1000
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.unit_settings.system='METRIC'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQ,'termas.blend'),relative_remap=True)
print('OK',len(bpy.data.objects),'objetos',sum(len(m.polygons) for m in bpy.data.meshes),'caras')
