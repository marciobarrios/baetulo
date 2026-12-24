"""Columnas, muebles, ánforas y plantas que comparten las casas.
Se usa desde los guiones de Blender, después de piezas.py: from muebles import *"""
from piezas import *
R=lambda a,e:Matrix.Rotation(a,3,e)
def columna(x,y,z0,z1,k=1,anillos=()):
    """k: escala del grosor; anillos: alturas con vértices de más en la parte roja, para que la página guarde ahí la luz"""
    h=z1-z0; r=.17*k; a,b=.24*k,.25*k
    caja('Plinto',x-a,x+a,y-a,y+a,z0-.1,z0+.08,PIEDRA,'Columnas y vigas',1)
    revol('Columna',[(.23*k,.08),(.24*k,.13),(.2*k,.17),(r,.2),*[(r,z) for z in anillos],(r*.99,h*.34)],(x,y,z0),ROJO,'Columnas y vigas',1)
    revol('Columna',[(r,h*.34),(r*.98,h*.36),(r*.84,h-.24),(r*.84,h-.22),(r*.98,h-.2),(r*.88,h-.17),(.23*k,h-.08),(.23*k,h-.07)],(x,y,z0),CAL,'Columnas y vigas',1)
    caja('Ábaco',x-b,x+b,y-b,y+b,z1-.07,z1,CAL,'Columnas y vigas',1)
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
def mesa(x,y,z,w,d,h,m=MAD):
    caja('Mesa',x-w/2,x+w/2,y-d/2,y+d/2,z+h-.06,z+h,m,'Mobiliario',2)
    for s in(-1,1): caja('Pata',x+s*(w/2-.14),x+s*(w/2-.06),y-d/2+.06,y+d/2-.06,z,z+h-.06,m,'Mobiliario',2)
def silla(x,y,z):
    caja('Taburete',x-.25,x+.25,y-.25,y+.25,z+.42,z+.47,TELA,'Mobiliario',2)
    for a in(-1,1):
        for b in(-1,1): caja('Taburete, pata',x+a*.23-.02,x+a*.23+.02,y+b*.23-.02,y+b*.23+.02,z,z+.42,BRO,'Mobiliario',2)
def lampadario(x,y,z):
    revol('Candelabro',[(.0,.02),(.16,0),(.16,.03),(.03,.06),(.016,.12),(.014,1.3),(.03,1.34),(.1,1.36),(.1,1.39),(0,1.39)],(x,y,z),BRO,'Mobiliario',2,12)
    revol('Lucerna',[(0,0),(.05,0),(.06,.03),(.03,.05),(0,.05)],(x,y,z+1.39),BAR,'Mobiliario',2,12)
def lecho(x,y,z,l,w,giro):
    x0_,x1_,y0_,y1_=(x-l/2,x+l/2,y-w/2,y+w/2) if not giro else (x-w/2,x+w/2,y-l/2,y+l/2)
    caja('Lecho',x0_,x1_,y0_,y1_,z+.28,z+.4,MAD,'Mobiliario',2); caja('Colchón',x0_+.03,x1_-.03,y0_+.03,y1_-.03,z+.4,z+.55,TELA,'Mobiliario',2)
    for a in(x0_+.05,x1_-.13):
        for b in(y0_+.05,y1_-.13): caja('Lecho, pata',a,a+.08,b,b+.08,z,z+.28,BRO,'Mobiliario',2)
    for k in(-.3,.3): xx,yy=(x+k*l,y) if not giro else (x,y+k*l); caja('Cojín',xx-.2,xx+.2,yy-.2,yy+.2,z+.55,z+.68,TELA2,'Mobiliario',2)
def prensa(px0,py0,ZH):
    """prensa de viga, con la viga a lo largo de x; ocupa de px0-2,2 a px0+4,8"""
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
