"""Dibuja los pavimentos y las paredes pintadas de la Casa dels Dofins.
uv run --no-project --with pillow --with numpy --with scipy python pavimentos.py"""
from PIL import Image, ImageDraw
import numpy as np, math
from scipy import ndimage as nd
rng=np.random.default_rng(7)
OUT='texturas/'
def noise(h,w,s,seed=0):
    r=np.random.default_rng(seed); n=nd.gaussian_filter(r.standard_normal((h,w)),s,mode='wrap'); return n/n.std()
def teselas(mask,cell,cols,junta,seed=1):
    """mask: 0..k por tesela (h,w) -> imagen con teselas irregulares y junta"""
    h,w=mask.shape; H,W=h*cell,w*cell
    r=np.random.default_rng(seed)
    yy,xx=np.mgrid[0:H,0:W].astype(float)
    xx+=noise(H,W,cell*1.6,seed)*cell*.09; yy+=noise(H,W,cell*1.6,seed+1)*cell*.09
    ix=np.clip((xx//cell).astype(int),0,w-1); iy=np.clip((yy//cell).astype(int),0,h-1)
    fx,fy=xx/cell-ix,yy/cell-iy
    cols=np.array(cols,float); c=cols[mask]*(1+r.normal(0,.075,(h,w,1)))
    img=c[iy,ix]; g=(np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))<.07)
    img[g]=img[g]*.25+np.array(junta)*.75
    return Image.fromarray(np.clip(img*(1+.035*noise(H,W,cell*14,seed+2)[...,None]),0,255).astype('uint8'))
def down(im,w,h): return (np.asarray(im.resize((w,h),Image.BOX),float)<128).astype(int)
BL=[[222,210,184],[52,51,54]]; J=[158,146,126]
# --- impluvium: geometría redibujada, delfines calcados de la foto rectificada
W,H=1450,1202; cx,cy=727,601
m=Image.new('L',(W,H),255); d=ImageDraw.Draw(m)
d.rectangle((0,0,W,H),fill=0); d.rectangle((20,14,W-20,H-14),fill=255)
for x0,x1 in((52,202),(1250,1400)):
    s=(1147-55)/7; xm=(x0+x1)/2
    for i in range(7):
        a,b=55+i*s,55+(i+1)*s; q=(a+b)/2
        if i%2==0:
            d.rectangle((x0,a,x1,b),fill=0); d.polygon([(xm,a),(x1,q),(xm,b),(x0,q)],fill=255)
        else:
            d.polygon([(x0,a),(xm,q),(x0,b)],fill=0); d.polygon([(x1,a),(xm,q),(x1,b)],fill=0)
d.rectangle((215,60,1237,1142),outline=0,width=11)
for i in range(0,1080,18):
    d.rectangle((206,62+i,214,70+i),fill=0); d.rectangle((1238,62+i,1246,70+i),fill=0)
for i in range(0,1020,18):
    d.rectangle((216+i,51,224+i,59),fill=0); d.rectangle((216+i,1143,224+i,1151),fill=0)
def ring(r,w): d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=0,width=w)
ring(482,13); ring(458,8)
R=[448*(165/448)**(i/10) for i in range(11)]; N=32; st=2*math.pi/N
P=lambda r,a:(cx+r*math.sin(a),cy-r*math.cos(a))
for i in range(10):
    for k in range(N):
        a=(k+(i%2)*.5)*st
        d.polygon([P(R[i],a)]+[P(R[i+1],a-st/2+st*j/6) for j in range(7)],fill=0)
ring(146,9)
sq=[]
for k in range(4):
    a0=math.pi/4+k*math.pi/2
    for j in range(12):
        t=j/12; u=-1+2*t; e=60*(1-.27*(1-u*u)); b=a0+math.pi/4
        sq.append((cx+math.cos(b)*e-math.sin(b)*60*u, cy+math.sin(b)*e+math.cos(b)*60*u))
d.polygon(sq,fill=0)
src=np.asarray(Image.open('ref/impluvium_rectificado.png').convert('L'),float); M=np.asarray(m).copy()
yy,xx=np.mgrid[0:1135,0:1450]; far=np.hypot(xx-cx,(yy-cy)*.985)>509
for (x0,y0,x1,y1) in((229,76,560,400),(980,76,1224,330),(229,900,520,1132),(990,880,1224,1110)):
    c=nd.gaussian_filter(src,1.6)[y0:y1,x0:x1]; bg=nd.percentile_filter(c[::4,::4],85,size=45)
    bg=nd.zoom(bg,(c.shape[0]/bg.shape[0],c.shape[1]/bg.shape[1]),order=1)
    k=(c<bg*.8)&far[y0:y1,x0:x1]; lab,n=nd.label(k,np.ones((3,3))); sz=nd.sum(k,lab,range(1,n+1))
    k=np.isin(lab,1+np.flatnonzero(np.array(sz)>170)); M[y0:y1,x0:x1][k]=0
Image.fromarray(M).save('ref/impluvium_calco.png')
teselas(down(Image.fromarray(M),362,300),8,BL,J,3).save(OUT+'impluvium.jpg',quality=92)
# --- tablinum: octógonos con cuadrado girado y flor, cuadrados pequeños alternos
def tablinum(w,h,px=100):
    im=Image.new('L',(int(w*px*2),int(h*px*2)),255); d=ImageDraw.Draw(im); S=px*2; T=.62*S
    n=int(w*S//T)+2; k=int(h*S//T)+2
    for i in range(-1,n):
        for j in range(-1,k):
            x,y=(i+.5)*T,(j+.5)*T; r=T*.5; c=r*math.tan(math.pi/8)
            oc=[(x-c,y-r),(x+c,y-r),(x+r,y-c),(x+r,y+c),(x+c,y+r),(x-c,y+r),(x-r,y+c),(x-r,y-c)]
            d.line(oc+[oc[0]],fill=0,width=7)
            q=r*.84
            f=lambda a,z:(x+z*math.cos(a),y+z*math.sin(a))
            g=[f(math.pi/4+math.pi/2*t,q) for t in range(4)]; d.polygon(g,fill=0)
            d.polygon([f(math.pi/2*t,q*.69) for t in range(4)],fill=255)
            for t in range(6):
                a=t*math.pi/3; d.polygon([f(a,2),f(a+.36,q*.27),f(a,q*.5),f(a-.36,q*.27)],fill=0)
            X,Y=(i+1)*T,(j+1)*T; z=(r-c)*.62
            dm=lambda e:[(X,Y-e),(X+e,Y),(X,Y+e),(X-e,Y)]
            d.polygon(dm(z),fill=0); d.polygon(dm(z*.62),fill=255); d.polygon(dm(z*.3),fill=0)
    b=S
    d.rectangle((0,0,im.width,im.height),outline=255,width=int(.16*b)); d.rectangle((0,0,im.width-1,im.height-1),outline=0,width=int(.11*b))
    d.rectangle((int(.16*b),int(.16*b),im.width-int(.16*b),im.height-int(.16*b)),outline=0,width=5)
    return down(im,int(w*110),int(h*110))
def meandro(L,w):
    U=.047; n=round(L/U); g=np.zeros((round(w/U),n),int); h=g.shape[0]
    key=["11111111111111","00000000000001","11111111110001".replace('0001','0101'),"10000000010101","10111110010101","10100010010101","10101110010101","10100000010001","10111111110111","10000000000000","11111111111111"]
    K=np.array([[int(c) for c in r] for r in key]); o=(h-len(key))//2
    for x in range(n): g[o:o+len(key),x]=K[:,x%14]
    return np.kron(g,np.ones((5,5),int))
dims=dict(tab=(4.65,3.15),r5=(3.6,5.0),r3=(4.65,2.75),atr=(9.0,10.35),r4=(7.3,5.0),r9=(6.2,7.2),r10=(3.1,7.2))
teselas(tablinum(*dims['tab']),6,BL,J,5).save(OUT+'tablinum.jpg',quality=90)
teselas(meandro(3.1,.62),8,BL,J,6).save(OUT+'umbral.jpg',quality=92)
# --- habitación 5: fondo blanco, orla de hiedra
w,h=dims['r5']; S=200; im=Image.new('L',(int(w*S),int(h*S)),255); d=ImageDraw.Draw(im)
for o in(.18,.72): d.rectangle((o*S,o*S,im.width-o*S,im.height-o*S),outline=0,width=9)
def orla(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; pts=[]
    for i in range(int(L/6)+1):
        t=i*6; s=math.sin(t/S*2*math.pi/.8)*.1*S; pts.append((x0+ux*t-uy*s,y0+uy*t+ux*s))
    d.line(pts,fill=0,width=5)
    for i in range(int(L/(.4*S))):
        t=(i+.5)*.4*S; s=(-1)**i*-.05*S; x,y=x0+ux*t-uy*s,y0+uy*t+ux*s; r=.07*S
        d.ellipse((x-r,y-r*.8,x,y+r*.4),fill=0); d.ellipse((x,y-r*.8,x+r,y+r*.4),fill=0); d.polygon([(x-r*.95,y),(x+r*.95,y),(x,y+r*1.2)],fill=0)
o=.45*S; X,Y=im.width-o,im.height-o
orla(o,o,X,o); orla(X,o,X,Y); orla(X,Y,o,Y); orla(o,Y,o,o)
teselas(down(im,int(w*100),int(h*100)),7,BL,J,8).save(OUT+'hab5.jpg',quality=90)
# --- opus signinum (mortero con cerámica molida) y versiones con teselas
def signinum(w,h,px,seed,base=(176,112,84)):
    H,W=int(h*px),int(w*px); a=np.ones((H,W,3))*np.array(base,float)
    a*=1+.05*noise(H,W,px*.35,seed)[...,None]+.03*noise(H,W,2,seed+1)[...,None]
    n=noise(H,W,1.5,seed+2); a[n>1.75]=[198,122,88]; a[n<-2.0]=[214,196,170]; a[noise(H,W,1.4,seed+3)>2.3]=[112,66,50]
    return a
def puntos(a,pts,col,r):
    H,W=a.shape[:2]
    for x,y in pts:
        x,y=int(x+rng.normal(0,.6)),int(y+rng.normal(0,.6))
        if r<=x<W-r and r<=y<H-r: a[y-r:y+r,x-r:x+r]=np.array(col)*(1+rng.normal(0,.06))
def linea(p,q,s): 
    n=max(1,int(math.hypot(q[0]-p[0],q[1]-p[1])/s)); return [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(n+1)]
save=lambda a,n:Image.fromarray(np.clip(a,0,255).astype('uint8')).save(OUT+n,quality=90)
WH,BK=(232,222,198),(48,46,48)
w,h=dims['atr']; px=330; a=signinum(w,h,px,11); s=.045*px; r=4
B=1.7*px; T=.42*px  # franjas de rombos en los lados NO (arriba) y SO (izquierda)
for k in range(-60,60):
    for sg in(1,-1):
        for i in range(0,int(a.shape[0]/s)):
            y=i*s; x=k*T+sg*y*.62
            if 0<=x<a.shape[1] and (y<B or x<B): puntos(a,[(x,y)],WH,r)
puntos(a,linea((B,B),(a.shape[1],B),s),BK,5); puntos(a,linea((B,B),(B,a.shape[0]),s),BK,5)
O=.9*px
for i in range(9):
    for j in range(11):
        x,y=B+(i+.5)*O,B+(j+.5)*O; R=O/2; c=R*math.tan(math.pi/8)
        if x+R>a.shape[1]+2 or y+R>a.shape[0]+2: continue
        oc=[(x-c,y-R),(x+c,y-R),(x+R,y-c),(x+R,y+c),(x+c,y+R),(x-c,y+R),(x-R,y+c),(x-R,y-c),(x-c,y-R)]
        for p,q in zip(oc,oc[1:]): puntos(a,linea(p,q,s),WH,r)
        t=(i+2*j)%4
        if t==0:
            for g in range(8): puntos(a,linea((x,y),(x+R*.6*math.cos(g*math.pi/4),y+R*.6*math.sin(g*math.pi/4)),s),BK if g%2 else WH,r)
        elif t==1:
            for e in(.62,.32):
                q=[(x,y-R*e),(x+R*e,y),(x,y+R*e),(x-R*e,y),(x,y-R*e)]
                for u,v in zip(q,q[1:]): puntos(a,linea(u,v,s),BK if e>.5 else WH,r)
        elif t==2:
            puntos(a,[(x+R*.55*math.cos(g*math.pi/12),y+R*.55*math.sin(g*math.pi/12)) for g in range(24)],WH,r); puntos(a,linea((x-R*.3,y),(x+R*.3,y),s)+linea((x,y-R*.3),(x,y+R*.3),s),BK,r)
        else:
            q=[(x-R*.42,y-R*.42),(x+R*.42,y-R*.42),(x+R*.42,y+R*.42),(x-R*.42,y+R*.42),(x-R*.42,y-R*.42)]
            for u,v in zip(q,q[1:]): puntos(a,linea(u,v,s),WH,r)
            puntos(a,linea(q[0],q[2],s)+linea(q[1],q[3],s),BK,r)
save(a,'atrio.jpg')
w,h=dims['r3']; px=300; a=signinum(w,h,px,21); s=.045*px; W_,H_=a.shape[1],a.shape[0]
for e in(.12,.4): 
    q=[(e*px,e*px),(W_-e*px,e*px),(W_-e*px,H_-e*px),(e*px,H_-e*px),(e*px,e*px)]
    for u,v in zip(q,q[1:]): puntos(a,linea(u,v,s),WH,4)
for e in(1,.72,.44,.2):
    X,Y=(W_/2-.5*px)*e,(H_/2-.5*px)*e; q=[(W_/2,H_/2-Y),(W_/2+X,H_/2),(W_/2,H_/2+Y),(W_/2-X,H_/2),(W_/2,H_/2-Y)]
    for u,v in zip(q,q[1:]): puntos(a,linea(u,v,s),WH,4)
save(a,'hab3.jpg')
save(signinum(3,3,400,31),'signinum.jpg')
# --- triclinium: opus sectile, módulos cuadrados con cuadrado o círculo inscrito
w,h=dims['r4']; px=260; Wp,Hp=int(w*px),int(h*px); im=Image.new('RGB',(Wp,Hp),(196,186,168)); d=ImageDraw.Draw(im)
piz,pav,cip,afr,gia,bla=(52,54,58),(214,200,196),(168,182,160),(112,62,60),(214,170,92),(226,220,206)
n,mq=round(w/.3),round(h/.3); sx,sy=Wp/n,Hp/mq
for i in range(n):
    for j in range(mq):
        x,y=i*sx,j*sy; bd=min(i,n-1-i,j,mq-1-j); k=(i+j)%2
        c1,c2=((piz,gia) if k else (pav,afr)) if bd<3 else ((cip,pav) if k else (bla,piz))
        d.rectangle((x+1,y+1,x+sx-2,y+sy-2),fill=c1)
        if bd<3 and k==0 or bd>=3 and k==1:
            X,Y,R=x+sx/2,y+sy/2,sx*.36
            if (i//2+j)%2: d.ellipse((X-R,Y-R,X+R,Y+R),fill=c2)
            else: d.polygon([(X,Y-R*1.2),(X+R*1.2,Y),(X,Y+R*1.2),(X-R*1.2,Y)],fill=c2)
a=np.asarray(im,float); ve=np.abs(noise(Hp,Wp,9,41)+.6*noise(Hp,Wp,3,42))
a=a*(1+.06*noise(Hp,Wp,14,43)[...,None]); a[ve<.05]=a[ve<.05]*.6+90; save(a,'sectile.jpg')
# --- paredes pintadas: 2,4 m de ancho repetible x 5 m de alto
def pared(nom,zoc,panel,marco,alto=5.0,salpic=False,arriba=(226,214,190),zt=.75,pt=2.45,seed=50):
    px=220; W,H=int(2.4*px),int(alto*px); im=Image.new('RGB',(W,H),arriba); d=ImageDraw.Draw(im); Y=lambda z:H-z*px
    d.rectangle((0,Y(zt),W,H),fill=zoc)
    for i,c in enumerate(panel):
        x0,x1=W*i/len(panel),W*(i+1)/len(panel); d.rectangle((x0,Y(pt),x1,Y(zt)),fill=marco)
        d.rectangle((x0+.09*px,Y(pt-.09),x1-.09*px,Y(zt+.09)),fill=c)
        d.rectangle((x0+.17*px,Y(pt-.17),x1-.17*px,Y(zt+.17)),outline=(232,214,170),width=2)
    for z,c,g in((zt,(232,222,200),7),(pt,(232,222,200),9),(pt+.13,(120,44,34),14),(pt+.24,(60,80,70),4)): d.line((0,Y(z),W,Y(z)),fill=c,width=g)
    a=np.asarray(im,float)
    if salpic:
        s=noise(H,W,1.3,seed+5)>2.0; s[:int(Y(zt))]=False; a[s]=[40,38,40]
    a=a*(1+.022*noise(H,W,26,seed)[...,None]+.025*noise(H,W,2,seed+1)[...,None]); save(a,nom)
rojo,ocre,negro,crema=(138,38,28),(204,150,62),(38,35,37),(226,216,194)
pared('p_atrio.jpg',rojo,[crema,crema],(150,52,38),6.0,seed=60)
pared('p_rojo.jpg',rojo,[rojo,rojo],(100,26,22),seed=61)
pared('p_negro.jpg',negro,[negro,negro],rojo,seed=62)
pared('p_hab8.jpg',(228,220,204),[rojo,ocre],(236,226,204),salpic=True,seed=63)
pared('p_tablinum.jpg',negro,[rojo,ocre],negro,5.0,seed=64)
