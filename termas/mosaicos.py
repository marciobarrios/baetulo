"""Dibuja los mosaicos y los estucos de las termas de Baetulo.
uv run --no-project --with pillow --with numpy --with scipy python mosaicos.py
Los dos mosaicos del caldarium están redibujados a mano a partir del motivo romano, visible en las fotos del museo;
el número de vueltas de la greca y las medidas son aproximados."""
import os, sys
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQ,'..','comun')); sys.dont_write_bytecode=True
from dibujo import *
os.makedirs(AQ+'/texturas',exist_ok=True)
rng=np.random.default_rng(11)
save=lambda a,n:Image.fromarray(np.clip(a,0,255).astype('uint8')).save(f'{AQ}/texturas/{n}',quality=90)
def lienzo(w,h,c=255): im=Image.new('L',(w,h),c); return im,ImageDraw.Draw(im)
# --- roseta de seis pétalos, greca y cenefa de olas (1,60 m de lado)
N=1600; c=N/2; im,d=lienzo(N,N)
d.rectangle((0,0,N,N),fill=0); d.rectangle((26,26,N-26,N-26),fill=255)
def olas(n=11,a=60,b=170):
    """perro corredor: una espiral por módulo sobre fondo blanco"""
    base=Image.new('L',(N,N),255); q=ImageDraw.Draw(base); L=(N-2*a)/n
    q.rectangle((0,b-16,N,b),fill=0)
    for i in range(-1,n+1):
        x=a+(i+.5)*L; pts=[]
        for t in np.linspace(0,1,60):
            an=math.pi*1.05-t*math.pi*2.15; r=(1-t*.62)*L*.40; pts.append((x+r*math.cos(an),b-50+r*.92*math.sin(an)*1.0,(1-t*.45)*17))
        for px,py,r in pts: q.ellipse((px-r,py-r,px+r,py+r),fill=0)
        q.polygon([(x-L*.62,b),(x-L*.40-14,b-55),(x-L*.40+16,b-40),(x-L*.18,b)],fill=0)
    return base
cen=olas(); A=np.asarray(im).copy()
yy,xx=np.mgrid[0:N,0:N]; lado=[(yy<xx)&(yy<N-xx),(xx>yy)&(xx>N-yy),(yy>xx)&(yy>N-xx),(xx<yy)&(xx<N-yy)]
b=np.asarray(cen)
for k in range(4):
    r=np.rot90(b,-k); m=lado[k]&(np.minimum(np.minimum(xx,N-xx),np.minimum(yy,N-yy))>40)&(np.minimum(np.minimum(xx,N-xx),np.minimum(yy,N-yy))<172); A[m]=r[m]
im=Image.fromarray(A); d=ImageDraw.Draw(im)
# greca: trama de 29x29 líneas entre la cenefa y el cuadro central, con simetría de giro
g0,g1=200,1400; n=25; u=(g1-g0)/n; G=np.zeros((n,n),int)
def tramo(p):
    for (x0,y0),(x1,y1) in zip(p,p[1:]):
        for x in range(min(x0,x1),max(x0,x1)+1):
            for y in range(min(y0,y1),max(y0,y1)+1):
                a,b_=x,y
                for _ in range(4): G[b_,a]=1; a,b_=n-1-b_,a
tramo([(0,0),(24,0)])
tramo([(2,2),(2,6),(6,6),(6,4),(4,4)]); tramo([(2,2),(8,2),(8,8)])
tramo([(10,0),(10,6),(14,6),(14,4),(12,4),(12,2)]); tramo([(16,2),(16,6),(16,8)]); tramo([(8,8),(16,8)]); tramo([(14,2),(18,2),(18,4)])
for j in range(n):
    for i in range(n):
        if G[j,i]: d.rectangle((g0+i*u,g0+j*u,g0+(i+1)*u-1,g0+(j+1)*u-1),fill=0)
s=u*4.0; d.rectangle((c-s,c-s,c+s,c+s),fill=0)
R=s*.90
for k in range(6):
    an=k*math.pi/3+math.pi/2; p=[]
    for t in np.linspace(0,1,24): w=math.sin(math.pi*t)**.85*R*.17; r=R*(.05+.95*t); p.append((r,w))
    p=[(r,w) for r,w in p]+[(r,-w) for r,w in reversed(p)]
    d.polygon([(c+r*math.cos(an)-w*math.sin(an),c+r*math.sin(an)+w*math.cos(an)) for r,w in p],fill=255)
teselas(down(im,170,170),7,BL,J,21).save(AQ+'/texturas/roseta.jpg',quality=90)
# --- recuadro del labrum: tres lados con franja negra, delfines y tridentes en las esquinas (2,00 x 1,80 m; el lado sin franja va contra el muro, abajo)
W,H=2000,1800; im,d=lienzo(W,H); f=95
d.rectangle((0,0,W,f),fill=0); d.rectangle((0,0,f,H),fill=0); d.rectangle((W-f,0,W,H),fill=0)
def delfin(x,y,e,giro,esp=1):
    ej=[(-1,.10),(-.7,-.12),(-.3,-.22),(.15,-.12),(.55,.12),(.85,.42)]; gr=[.03,.13,.17,.13,.07,.035]
    P=[];co,si=math.cos(giro),math.sin(giro); T=lambda a,b:(x+(a*esp*co-b*si)*e,y+(a*esp*si+b*co)*e)
    for t in np.linspace(0,5,60):
        i=min(4,int(t)); k=t-i; k_=k*k*(3-2*k); a=ej[i][0]*(1-k)+ej[i+1][0]*k; b=ej[i][1]*(1-k_)+ej[i+1][1]*k_; r=(gr[i]*(1-k)+gr[i+1]*k)*e; q=T(a,b); d.ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),fill=0)
    d.polygon([T(-1.0,.06),T(-1.32,.16),T(-1.0,.17)],fill=0)                       # morro
    d.polygon([T(-.35,-.32),T(-.02,-.58),T(.02,-.22)],fill=0); d.polygon([T(-.45,-.05),T(-.30,.26),T(-.12,-.02)],fill=0) # aletas
    d.polygon([T(.80,.36),T(1.18,.34),T(1.0,.50),T(1.10,.86),T(.86,.62)],fill=0)     # cola
    q=T(-.82,.0); d.ellipse((q[0]-8,q[1]-8,q[0]+8,q[1]+8),fill=255)
def tridente(x,y,e,giro):
    co,si=math.cos(giro),math.sin(giro); T=lambda a,b:(x+(a*co-b*si)*e,y+(a*si+b*co)*e); g=int(e*.07)
    d.line([T(-1,0),T(.55,0)],fill=0,width=g); d.line([T(.35,-.32),T(.35,.32)],fill=0,width=g)
    for b in(-.32,0,.32): d.line([T(.35,b),T(.85,b)],fill=0,width=g); d.polygon([T(.78,b-.09),T(1.02,b),T(.78,b+.09)],fill=0)
for s_,x in((1,0),(-1,W)):
    delfin(x+s_*520,235,165,0,-s_); delfin(x+s_*245,560,165,math.pi/2,1 if s_>0 else -1); tridente(x+s_*330,330,120,math.radians(45 if s_>0 else 135)+math.pi)
    delfin(x+s_*330,H-260,170,0,s_)
teselas(down(im,200,180),7,BL,J,22).save(AQ+'/texturas/delfines.jpg',quality=90)
# --- fondo de teselas blancas, repetible (2 m), y franja negra
g=teselas(np.zeros((120,120),int),7,[[216,206,184]],J,23); g.save(AQ+'/texturas/teselado.jpg',quality=88)
teselas(np.ones((60,60),int),8,BL,[70,68,66],24).save(AQ+'/texturas/franja.jpg',quality=88)
# --- mortero hidráulico de piscinas y zócalos
save(signinum(3,3,300,41,(186,128,102)),'hidraulico.jpg')
save(signinum(3,3,300,43,(150,140,122))*[1.04,1,.94],'signinum_gris.jpg')
# --- paredes: 2,4 m repetibles x 5 m; z=0 en el suelo
px=200
def pared(nom,capas,lineas,seed,paneles=None):
    W,H=int(2.4*px),5*px; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); Y=lambda z:H-z*px
    for z0,z1,c in capas: d.rectangle((0,Y(z1),W,Y(z0)),fill=c)
    if paneles:
        z0,z1,cs,marco,fil=paneles
        for i,c in enumerate(cs):
            x0,x1=W*i/len(cs),W*(i+1)/len(cs); d.rectangle((x0,Y(z1),x1,Y(z0)),fill=marco); d.rectangle((x0+.07*px,Y(z1-.07),x1-.07*px,Y(z0+.07)),fill=c); d.rectangle((x0+.14*px,Y(z1-.14),x1-.14*px,Y(z0+.14)),outline=fil,width=2)
    for z,c,g in lineas: d.line((0,Y(z),W,Y(z)),fill=c,width=g)
    a=np.asarray(im,float); save(a*(1+.03*noise(H,W,30,seed)[...,None]+.022*noise(H,W,2,seed+1)[...,None]),nom)
crema,rojo,ocre,verde=(226,216,194),(136,40,30),(198,146,66),(74,96,84)
pared('p_caldarium.jpg',[(0,5,crema),(0,.95,(176,112,84))],[(.95,(236,228,210),10),(1.02,rojo,6),(2.45,rojo,8),(2.53,ocre,4)],51)
pared('p_tepidarium.jpg',[(0,5,crema),(0,.95,rojo)],[(.95,(232,222,200),8),(2.35,(232,222,200),8),(2.45,verde,8)],52,(1.95,2.35,[ocre,ocre,ocre],crema,rojo))
pared('p_frigidarium.jpg',[(0,5,crema),(0,1.1,(92,118,116))],[(1.1,(236,228,210),10),(3.0,(92,118,116),6)],53,(1.2,2.9,[(214,206,186),(214,206,186)],crema,(120,150,146)))
pared('p_palestra.jpg',[(0,5,crema),(0,1.3,rojo)],[(1.3,(60,50,46),8)],54)
# --- bóveda: estuco en relieve, octógonos y cuadros (1,5 m repetible)
n=512; yy,xx=np.mgrid[0:n,0:n]/n; h=np.zeros((n,n))
def marco(cx,cy,r,oct_):
    dx,dy=np.abs((xx-cx+.5)%1-.5),np.abs((yy-cy+.5)%1-.5); m=np.maximum(dx,dy) if not oct_ else np.maximum(np.maximum(dx,dy),(dx+dy)/1.41); return m/r
for cx,cy,r,o in((0,0,.33,1),(.5,.5,.33,1)):
    m=marco(cx,cy,r,o); h+=np.exp(-((m-1)/.05)**2)+.7*np.exp(-((m-.8)/.035)**2); q=np.hypot(np.abs((xx-cx+.5)%1-.5),np.abs((yy-cy+.5)%1-.5)); an=np.arctan2((yy-cy+.5)%1-.5,(xx-cx+.5)%1-.5); h+=.8*(q<.12*(1+.35*np.cos(8*an)))
luz=np.roll(h,2,0)-np.roll(h,-2,0); a=np.array(crema)*np.ones((n,n,1)); a*=(1-.17*np.clip(luz,-1,1)+.03*noise(n,n,20,61))[...,None]
save(a,'boveda.jpg')
