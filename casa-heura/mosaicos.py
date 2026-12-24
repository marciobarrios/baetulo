"""Dibuja los pavimentos y las paredes pintadas de la Casa de l'Heura.
uv run --no-project --with pillow --with numpy --with scipy python mosaicos.py
Los mosaicos siguen la descripción de la ficha 35 de la tesis UAB; no hay dibujo publicado en línea, así que el trazo exacto es propio.
De las paredes solo quedan restos de estuco: los esquemas pintados son inventados."""
import os, sys
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQ,'..','comun')); sys.dont_write_bytecode=True
from dibujo import *
os.makedirs(AQ+'/texturas',exist_ok=True)
rng=np.random.default_rng(35)
SAL=AQ+'/texturas/'
save=lambda a,n:Image.fromarray(np.clip(a,0,255).astype('uint8')).save(SAL+n,quality=90)
def lienzo(w,h,c=255): im=Image.new('L',(int(w),int(h)),c); return im,ImageDraw.Draw(im)
S=400 # px de dibujo por metro
def mosaico(im,w,h,nom,t=100,cell=8,seed=1): teselas(down(im,round(w*t),round(h*t)),cell,BL,J,seed).save(SAL+nom,quality=90)
# --- habitación 5 (3,55 x 7,25 m): fondo blanco con una orla negra
def orlas(w,h,bandas):
    im,d=lienzo(w*S/2,h*S/2); s=S/2
    for o,g in bandas: d.rectangle((o*s,o*s,im.width-1-o*s,im.height-1-o*s),outline=0,width=round(g*s))
    return im,d
im,_=orlas(3.55,7.25,[(.28,.10)]); mosaico(im,3.55,7.25,'heura_5.jpg',90,4,1)
# --- habitación 6 (4,67 x 7,25 m): la orla rodea la sala y marca el sitio de los lechos, al norte (arriba)
im,d=orlas(4.67,7.25,[(.22,.10)]); s=S/2; g=round(.06*s)
d.line([(1.32*s,.32*s+3.35*s),(1.32*s,1.42*s),((4.67-1.32)*s,1.42*s),((4.67-1.32)*s,3.67*s)],fill=0,width=g,joint='curve'); d.line([(.22*s,3.67*s),(1.35*s,3.67*s)],fill=0,width=g); d.line([((4.67-1.35)*s,3.67*s),((4.67-.22)*s,3.67*s)],fill=0,width=g)
mosaico(im,4.67,7.25,'heura_6.jpg',90,4,2)
# --- umbral de la habitación 5: hojas de hiedra dentro de un marco de dos filas de teselas alternas
w,h=1.34,.50; T=.0125; im,d=lienzo(w*S,h*S); c=T*S
for k in(2,3): # dos filas, en damero
    nx,ny=round(w/T),round(h/T)
    for i in range(nx):
        for j in range(ny):
            if min(i,nx-1-i,j,ny-1-j)==k and (i+j)%2==0: d.rectangle((i*c,j*c,(i+1)*c-1,(j+1)*c-1),fill=0)
def hoja(x,y,e,giro):
    """hoja de hiedra acorazonada, con la punta hacia el giro"""
    p=[]
    for t in np.linspace(0,2*math.pi,60,endpoint=False):
        a=16*math.sin(t)**3/17; b=(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17; p.append((x+e*(-b*math.cos(giro)-a*math.sin(giro)),y+e*(-b*math.sin(giro)+a*math.cos(giro))))
    d.polygon(p,fill=0)
y0=h*S/2; tallo=lambda x:y0+math.sin((x/S-.1)/(w-.2)*3*2*math.pi)*.055*S
xs=np.arange(.10*S,(w-.10)*S,3); d.line([(x,tallo(x)) for x in xs],fill=0,width=round(.013*S))
for i in range(6):
    x=(.1+(w-.2)*(i+.5)/6)*S; s_=1 if math.sin((x/S-.1)/(w-.2)*3*2*math.pi)>0 else -1; yh=y0-s_*.065*S
    d.line([(x,tallo(x)),(x+.02*S,yh)],fill=0,width=round(.012*S)); hoja(x+.02*S,yh-s_*.02*S,.062*S,-s_*math.pi/2)
mosaico(im,w,h,'heura_hiedra.jpg',80,12,3)
# --- umbral de la habitación 6: rosetas de seis pétalos en círculos, alternadas con rombos, dentro de un rectángulo
w,h=2.23,.50; im,d=lienzo(w*S,h*S); d.rectangle((.05*S,.05*S,(w-.05)*S,(h-.05)*S),outline=0,width=round(.026*S))
n=7; L=(w-.2)/n
for i in range(n):
    x=(.1+(i+.5)*L)*S; y=h*S/2; r=.135*S
    if i%2==0:
        d.ellipse((x-r,y-r,x+r,y+r),outline=0,width=round(.014*S))
        for k in range(6):
            a=k*math.pi/3+math.pi/6; q=[]
            for sg in(1,-1):
                for t in(np.linspace(0,1,12) if sg>0 else np.linspace(1,0,12)): u=r*.86*t; v=sg*math.sin(math.pi*t)*r*.17; q.append((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)))
            d.polygon(q,fill=0)
    else:
        for e,c_ in((1,0),(.70,255),(.42,0)): d.polygon([(x,y-r*1.12*e),(x+r*.86*e,y),(x,y+r*1.12*e),(x-r*.86*e,y)],fill=c_)
mosaico(im,w,h,'heura_rosetas.jpg',90,10,4)
# --- umbral entre la 5 y la 6: cuadro con un meandro doble en esvástica
G=np.zeros((13,13),int); G[[0,-1],:]=G[:,[0,-1]]=1
for x0,y0,x1,y1 in((6,2,6,6),(6,2,10,2),(10,2,10,4)): # un brazo; los otros tres, girados
    q=np.zeros((13,13),int); q[y0:y1+1,x0:x1+1]=1
    for k in range(4): G=np.maximum(G,np.rot90(q,k))
G=np.pad(G,1)
teselas(np.kron(G,np.ones((3,3),int)),16,BL,J,5).save(SAL+'heura_meandro.jpg',quality=90)
# --- opus signinum con teselas: puntos al azar (2), filas de cruces (7 y 8) y cantos rodados (9). Repetibles
WH=(232,222,198)
def tes(a,x,y,r=4,c=WH):
    H,W=a.shape[:2]; k=1+rng.normal(0,.06); xs=(np.arange(int(x)-r,int(x)+r))%W; ys=(np.arange(int(y)-r,int(y)+r))%H; a[np.ix_(ys,xs)]=np.array(c)*k
a=signinum(2,2,400,71)
for _ in range(430): tes(a,rng.uniform(0,800),rng.uniform(0,800))
save(a,'heura_azar.jpg')
a=signinum(1.2,1.2,640,72); p=768/8; q=10
for i in range(8):
    for j in range(8):
        x,y=(i+.5)*p,(j+.5)*p
        for u,v in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
            if j%2 : u,v=u*1.25+rng.normal(0,.16),v*1.25+rng.normal(0,.16) # la fila alterna lleva teselas de corte irregular
            tes(a,x+u*q,y+v*q,int(rng.integers(3,6)) if j%2 else 4)
save(a,'heura_cruces.jpg')
a=signinum(1.5,1.5,480,73); H=a.shape[0]; yy,xx=np.mgrid[0:H,0:H]
for _ in range(330):
    x,y,r,e,g=rng.uniform(0,H),rng.uniform(0,H),rng.uniform(5,13),rng.uniform(.6,1),rng.uniform(0,math.pi); dx,dy=(xx-x+H/2)%H-H/2,(yy-y+H/2)%H-H/2
    k=np.hypot(dx*math.cos(g)+dy*math.sin(g),(-dx*math.sin(g)+dy*math.cos(g))/e)/r; m=k<1; a[m]=(np.array([(176,170,158),(142,138,132),(206,198,182),(150,128,108)][rng.integers(4)])*(1.08-.25*k[...,None]))[m]
save(a,'heura_cantos.jpg')
a=signinum(1,.06,500,74)
for i in range(28): tes(a,(i+.5)*500/28,8,4); tes(a,(i+.5)*500/28,22,4)
save(a,'heura_linea.jpg')
# --- paredes: 2,4 m repetibles; z=0 en el suelo
px=220; crema,rojo,ocre,negro,verde=(228,219,198),(134,38,28),(206,154,66),(40,37,39),(72,98,66)
def pared(nom,alto,zoc,zt,pt,paneles,marco,filete,seed,guirnalda=False):
    W,H=int(2.4*px),int(alto*px); im=Image.new('RGB',(W,H),crema); d=ImageDraw.Draw(im); Y=lambda z:H-z*px
    d.rectangle((0,Y(zt),W,H),fill=zoc); n=len(paneles)
    for i,c in enumerate(paneles):
        x0,x1=W*i/n,W*(i+1)/n; d.rectangle((x0,Y(pt),x1,Y(zt)),fill=marco); d.rectangle((x0+.08*px,Y(pt-.08),x1-.08*px,Y(zt+.08)),fill=c); d.rectangle((x0+.15*px,Y(pt-.15),x1-.15*px,Y(zt+.15)),outline=filete,width=2)
        if guirnalda: # rama de hiedra colgada en lo alto de cada panel
            xa,xb=x0+.2*px,x1-.2*px; f=lambda t:(xa+(xb-xa)*t,Y(pt-.24)+.20*px*4*t*(1-t)); d.line([f(t) for t in np.linspace(0,1,40)],fill=verde,width=3)
            for k in range(13):
                x,y=f((k+.5)/13); r=.030*px; s=(-1)**k; y+=s*.032*px; d.ellipse((x-r,y-r*.8,x,y+r*.3),fill=verde); d.ellipse((x,y-r*.8,x+r,y+r*.3),fill=verde); d.polygon([(x-r*.95,y),(x+r*.95,y),(x,y+r*1.3)],fill=verde)
    for z,c,g in((zt,(234,226,206),7),(pt,(234,226,206),8),(pt+.12,rojo,10),(pt+.22,verde,4)): d.line((0,Y(z),W,Y(z)),fill=c,width=g)
    a=np.asarray(im,float); save(a*(1+.024*noise(H,W,26,seed)[...,None]+.024*noise(H,W,2,seed+1)[...,None]),nom)
pared('p_heura_atrio.jpg',6,rojo,.85,2.6,[crema,crema],(96,30,24),verde,81,True)
pared('p_heura_comedor.jpg',5,negro,.8,2.4,[ocre,rojo],negro,(236,220,180),83,False)
pared('p_heura_alcoba.jpg',5,(120,52,40),.7,2.2,[crema,crema,crema],(214,196,160),rojo,85,False)
