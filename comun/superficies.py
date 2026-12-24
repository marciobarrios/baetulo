"""Paredes, suelos y piscinas hechos solo con las caras que se ven. Todo en metros.
Se usa desde los guiones de Blender, después de piezas.py: from superficies import *"""
from piezas import *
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
def pared(n,eje,f,a,b,cara,lo,hi,m,ev,huecos=(),franjas=(),extra=(),uv=None,c='Muros',conocido=(),alto=5):
    """Cara de un muro. eje 'x': plano y=f, t=x; 'y': plano x=f, t=y. cara: +1/-1, sentido de la normal.
    hi: altura o función de t. ev: valor, o [(hasta qué altura, valor)...]. 
    conocido: tramos (t0,t1,z) excavados hasta la altura z. alto: metros que cubre la textura. Rejilla de vértices compartidos: sin rendijas."""
    top=hi if callable(hi) else (lambda t:hi)
    evs=ev if isinstance(ev,list) else [(99,ev)]
    ts=sorted({round(t,5) for t in [a,b,*[t for t in extra if a<t<b],*[t for h in huecos for t in cortes(h) if a<t<b],*[t for q in conocido for t in q[:2] if a<t<b]]})
    zm=max(top(t) for t in ts); zs=sorted({round(z,5) for z in [lo,zm,*franjas,*[z for z,_ in evs],*[q[2] for q in conocido],*[z for h in huecos for z in(h['z0'],h['z1'],*([h['z1']-(h['b']-h['a'])/2] if h.get('arco') else []))]] if lo<=z<=zm})
    grupos={}
    for t0,t1 in zip(ts,ts[1:]):
        mt=(t0+t1)/2; h=next((h for h in huecos if h['a']<mt<h['b']),None)
        for z0,z1 in zip(zs,zs[1:]):
            mz=(z0+z1)/2; q=recorta([(t0,z0),(t1,z0),(t1,z1),(t0,z1)],t0,t1,top(t0),top(t1),-1)
            for h in(h for h in huecos if h['a']<mt<h['b'] and h['z0']<mz<h['z1']): q=recorta(q,t0,t1,arco(h,t0),arco(h,t1),1)
            q=[p for i,p in enumerate(q) if abs(p[0]-q[i-1][0])+abs(p[1]-q[i-1][1])>1e-4]
            if len(q)<3 or abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))<1e-5: continue
            grupos.setdefault(0 if any(p0<mt<p1 and mz<zc for p0,p1,zc in conocido) else next(v for z,v in evs if mz<z),[]).append(q)
    s=cara*(1 if eje=='y' else -1)
    for v_,qs in grupos.items():
        V=[];F=[];U=[];nv={}
        for q in qs:
            if s<0: q=q[::-1]
            for t,z in q:
                k=(round(t,5),round(z,5))
                if k not in nv: nv[k]=len(V); V.append((t,f,z) if eje=='x' else (f,t,z))
            F.append([nv[(round(t,5),round(z,5))] for t,z in q]); U+=[(t/2.4,min(.995,(z-lo)/alto)) for t,z in q]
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
def fuera(n,eje,f,a,b,cara,lo,hi,ev=1,huecos=(),extra=()): pared(n,eje,f,a,b,cara,lo,hi,CAL,ev,huecos,(),extra,uv=False)
def campo(n,x0,x1,y0,y1,z,m,ev,fuera):
    xs=sorted({x0,x1,*[v for q in fuera for v in q[:2]]}); ys=sorted({y0,y1,*[v for q in fuera for v in q[2:]]})
    V=[];F=[]
    for b in ys: V+=[(a,b,z) for a in xs]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            cx,cy=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2
            if not any(q[0]<cx<q[1] and q[2]<cy<q[3] for q in fuera): k=j*len(xs)+i; F.append((k,k+1,k+1+len(xs),k+len(xs)))
    obj(n,V,F,m,'Suelos',ev)
def foso(n,x0,x1,y0,y1,zt,zb,m,ev,lados='NSEO'):
    if 'S' in lados: cara4(n,[(x0,y0,zb),(x0,y0,zt),(x1,y0,zt),(x1,y0,zb)],m,ev)
    if 'N' in lados: cara4(n,[(x1,y1,zb),(x1,y1,zt),(x0,y1,zt),(x0,y1,zb)],m,ev)
    if 'O' in lados: cara4(n,[(x0,y1,zb),(x0,y1,zt),(x0,y0,zt),(x0,y0,zb)],m,ev)
    if 'E' in lados: cara4(n,[(x1,y0,zb),(x1,y0,zt),(x1,y1,zt),(x1,y1,zb)],m,ev)
    cara4(n+', fondo',[(x0,y0,zb),(x1,y0,zb),(x1,y1,zb),(x0,y1,zb)],m,ev,'Suelos')
def agua(n,x0,x1,y0,y1,z,m,c='Jardin'):
    """en cuadros de medio metro: la página guarda su luz en los vértices"""
    a,b=round((x1-x0)/.5),round((y1-y0)/.5); obj(n,[(x0+(x1-x0)*i/a,y0+(y1-y0)*j/b,z) for j in range(b+1) for i in range(a+1)],[(k:=j*(a+1)+i,k+1,k+a+2,k+a+1) for j in range(b) for i in range(a)],m,c,1,smooth=True)
def reja(eje,f,h):
    c=lambda a,b,z0,z1,g=.02:caja('Celosía',*((a,b,f-g,f+g) if eje=='x' else (f-g,f+g,a,b)),z0,z1,MAD,'Columnas y vigas',2)
    n=max(2,round((h['b']-h['a'])/.35))
    for i in range(1,n): t=h['a']+(h['b']-h['a'])*i/n; c(t-.02,t+.02,h['z0'],arco(h,t))
    z=(h['z0']+h['z1'])/2; r=(h['b']-h['a'])/2; w=0 if not h['arco'] or z<h['z1']-r else r-math.sqrt(max(0,r*r-(z-h['z1']+r)**2)); c(h['a']+w,h['b']-w,z-.02,z+.02)
