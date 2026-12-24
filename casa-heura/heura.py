"""Casa de l'Heura (Baetulo), reconstrucción paramétrica.
blender -b -P heura.py                     -> casa-heura.blend
Planta: ficha 35 de la tesis UAB «L'arquitectura domèstica de les ciutats romanes a Catalunya», pp. 245-246
(adaptada de Comas/Juan 2002). Las cotas X/Y se leen en píxeles de esa planta (40,3 px = 1 m); el error es de unos 10 cm.
Metros. x: del cardo maximus hacia el este; y: hacia la montaña; z=0: suelo del atrio.
El este de la casa (x > 20 m) y el peristilo no se han excavado.
ev: 0 excavado, 1 deducido, 2 inventado."""
import os, sys
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQ,'..','comun')); sys.dont_write_bytecode=True
from piezas import *
from superficies import *
from muebles import *
random.seed(35)
for n in('Muros','Suelos','Pinturas','Cubiertas','Columnas y vigas','Fase 1','Fase 2','Mobiliario','Jardin','Entorno'): col(n)
K=40.3; X=lambda p:(p-34)/K; Y=lambda p:39.7-(p-57)/K
ANCHO,FONDO=28.6,39.7; PE=34+ANCHO*K; PEI=PE-18     # la casa ocupa toda la manzana; cara exterior e interior del muro este, en px
ZP,ZC=-.40,-.10                                     # sector del peristilo (0,40 m más bajo, publicado); patio de la entrada (supuesto)
# ---------- materiales
pm=lambda n,f:mat(n,f,rough=.55)
PA,PC,PD,PR=pm('Pintura: atrio','p_heura_atrio.jpg'),pm('Pintura: comedores','p_heura_comedor.jpg'),pm('Pintura: alcobas','p_heura_alcoba.jpg'),pm('Pintura: roja','p_rojo.jpg')
SIG=mat('Opus signinum','signinum.jpg',3,rough=.5,bump=.1); AZA=mat('Signinum con teselas sueltas','heura_azar.jpg',2,rough=.5,bump=.1); CRU=mat('Signinum con cruces','heura_cruces.jpg',1.2,rough=.5,bump=.1); CAN=mat('Signinum con cantos','heura_cantos.jpg',1.5,rough=.6,bump=.2)
AG=mat('Agua clara',color=(.10,.30,.30),rough=.02); AG['alfa']=.5
EXT=mat('Mortero de la coronación','hidraulico.jpg',3,(.92,.96,.98),rough=.9); HOL=mat('Hollín',color=(.012,.01,.01),rough=1); FUE=mat('Brasas',color=(1,.28,.05),rough=1); FUE['luce']=True
LINO=mat('Lino',color=(.74,.68,.56),rough=.95)
# ---------- tejados (hipotéticos): altura de cada faldón en función de x o de y
recta=lambda a,za,b,zb:(lambda t:za+(zb-za)*(t-a)/(b-a))
HA=5.6                                              # muros del atrio
zN=recta(Y(57),3.5,Y(367),4.9); zO=recta(X(288),3.4,X(472),4.6); zE=recta(X(PE),3.1,X(1008),4.3); zS=recta(Y(1088),2.75,Y(853),4.3)
HC=3.4                                              # tapias del patio de la entrada
# ---------- huecos: se declaran una vez y cada cara de muro toma los suyos
HUECOS=[]
def puerta(n,eje,p0,p1,a,b,z0,z1,ev=1,s=None,arco=False):
    """p0-p1: caras del muro; a-b: extremos del hueco. Todo en px"""
    f=(Y(p1),Y(p0)) if eje=='x' else (X(p0),X(p1)); h=hueco(*((X(a),X(b)) if eje=='x' else (Y(b),Y(a))),z0,z1,arco); HUECOS.append((eje,p0,p1,h)); paso(n,eje,*f,h,CAL,ev,suelo=s or PIEDRA); return h
def cara(n,lado,f,a,b,lo,hi,m=CAL,ev=1,con=(),mete=0,alto=5,zc=.42,uv=None):
    """Cara de muro que mira hacia «lado» en el plano f, de a a b (px). con: tramos excavados. mete: cuánto se hunde en el muro"""
    eje='x' if lado in 'NS' else 'y'; g=1 if lado in 'NE' else -1; C=X if eje=='x' else Y; base=ZP if lo>=ZP-.01 and lo<ZP+.01 else ZC if abs(lo-ZC)<.01 else 0
    hs=[h for e,p0,p1,h in HUECOS if e==eje and p0-1<=f<=p1+1 and h['a']>=min(C(a),C(b))-.01 and h['b']<=max(C(a),C(b))+.01]
    pared(n,eje,(Y if eje=='x' else X)(f)-g*mete,*sorted((C(a),C(b))),g,lo,hi,m,ev,hs,conocido=[(*sorted((C(p),C(q))),base+zc) for p,q in con],alto=alto,uv=False if m in(CAL,PIE) else uv)
D=2.2
puerta('Puerta de la calle','y',34,52,560,652,ZC,2.5,1)
puerta('Puerta de la hab. 2','y',472,490,434,505,0,D); puerta('Puerta de la hab. 3','y',472,490,690,763,0,D)
puerta('Fauces, salida al atrio','y',472,490,559,653,0,3.1,s=SIG); puerta('Fauces, entrada','y',288,306,559,653,0,2.9,s=SIG)
UH=mat('Umbral: hojas de hiedra','heura_hiedra.jpg',rough=.35,bump=.12); UR=mat('Umbral: rosetas y rombos','heura_rosetas.jpg',rough=.35,bump=.12); UM=mat('Umbral: meandro','heura_meandro.jpg',rough=.35,bump=.12)
puerta('Puerta de la hab. 5','x',367,387,540,594,0,D+.2); puerta('Puerta del triclinio (6)','x',367,387,704,794,0,2.7); puerta('Paso entre las hab. 5 y 6','y',633,652,338,366,0,D)
puerta('Puerta de la cocina','x',367,387,906,948,0,D,2); puerta('Puerta de la despensa','y',1008,1026,205,245,0,D-.1,2)
puerta('Tablinum, abertura','y',990,1008,520,700,0,3.3); puerta('Puerta de la sala noreste','y',990,1008,415,460,0,D,2); puerta('Puerta de la sala sureste','y',990,1008,762,806,0,D,2)
puerta('Paso al peristilo','x',834,853,870,916,0,D+.2); puerta('Paso al peristilo, salida','x',1070,1088,866,920,ZP,1.9)
puerta('Puerta entre las hab. 7 y 8','y',472,490,897,950,ZP,1.8); puerta('Triclinio (7), puerta al pórtico','x',1070,1088,250,350,ZP,2.1); puerta('Puerta de la hab. 8 al pórtico','x',1070,1088,555,598,ZP,1.8); puerta('Puerta de la hab. 9','x',1070,1088,735,785,ZP,1.8); puerta('Oecus, puerta al pórtico','x',1070,1088,1010,1110,ZP,2.1,2)
VEN=[('x',57,75,545,578,2.4,3.05),('x',57,75,690,725,2.4,3.05),('x',57,75,768,803,2.4,3.05),('x',57,75,915,950,2.2,3.0),('x',57,75,1085,1110,2.4,2.9),('y',34,52,905,945,1.6,2.4),('y',PEI,PE,590,630,1.5,2.4),('y',PEI,PE,420,450,1.6,2.3),('y',PEI,PE,770,800,1.6,2.3),('y',PEI,PE,940,980,1.3,2.1)]
for e,p0,p1,a,b,z0,z1 in VEN: h=puerta('Ventana',e,p0,p1,a,b,z0,z1,2,CAL); reja(e,(Y if e=='x' else X)((p0+p1)/2),h)
# ---------- muros: caras interiores de cada sala
def sala(n,x0,x1,y0,y1,z,m,tN,tS,tO,tE,ev=1,kN=(),kS=(),kO=(),kE=(),alto=5):
    cara(n+', muro norte','S',y0,x0,x1,z,tN,m,ev,kN,alto=alto); cara(n+', muro sur','N',y1,x0,x1,z,tS,m,ev,kS,alto=alto); cara(n+', muro oeste','E',x0,y0,y1,z,tO,m,ev,kO,alto=alto); cara(n+', muro este','O',x1,y0,y1,z,tE,m,ev,kE,alto=alto)
sala('Atrio',490,990,387,834,0,PA,HA,HA,HA,HA,1,kN=[(490,540),(594,704),(794,840)],kO=[(387,434),(653,690)],alto=6)
sala('Hab. 2',306,472,387,540,0,PD,zO,zO,zO(X(306)),zO(X(472)),kN=[(306,472)],kO=[(407,540)],kE=[(387,434)])
sala('Hab. 3',306,472,672,795,0,CAL,zO,zO,zO(X(306)),zO(X(472)),kN=[(306,472)],kO=[(672,795)],kE=[(672,690)])
cara('Fauces, muro norte','S',559,306,472,0,zO,PA,1,alto=6); cara('Fauces, muro sur','N',653,306,472,0,zO,PA,1,[(306,472)],alto=6); cara('Fauces','E',306,559,653,0,zO(X(306)),PA,1,alto=6); cara('Fauces','O',472,559,653,0,zO(X(472)),PA,1,alto=6)
sala('Hab. 5',490,633,75,367,0,PC,zN(Y(75)),zN(Y(367)),zN,zN,kN=[(490,535)],kS=[(490,540),(594,633)],kO=[(75,367)],kE=[(75,338)])
sala('Triclinio (6)',652,840,75,367,0,PC,zN(Y(75)),zN(Y(367)),zN,zN,kS=[(652,704),(794,840)],kO=[(75,338)])
sala('Cocina',858,1008,75,367,0,CAL,zN(Y(75)),zN(Y(367)),zN,zN,2); sala('Despensa',1026,PEI,75,367,0,CAL,zN(Y(75)),zN(Y(367)),zN,zN,2)
sala('Tablinum',1008,PEI,502,718,0,PC,zE,zE,zE(X(1008)),zE(X(PEI)),1); sala('Sala noreste',1008,PEI,387,484,0,PD,zE,zE,zE(X(1008)),zE(X(PEI)),2); sala('Sala sureste',1008,PEI,736,834,0,PD,zE,zE,zE(X(1008)),zE(X(PEI)),2)
sala('Triclinio (7)',52,472,812,1070,ZP,PC,zS(Y(812)),zS(Y(1070)),zS,zS,kN=[(186,267)],kS=[(375,402)])
sala('Hab. 8',490,662,853,1070,ZP,PD,zS(Y(853)),zS(Y(1070)),zS,zS); sala('Hab. 9',680,838,853,1070,ZP,CAL,zS(Y(853)),zS(Y(1070)),zS,zS)
sala('Paso al peristilo',856,930,853,1070,ZP,PD,zS(Y(853)),zS(Y(1070)),zS,zS); sala('Oecus',948,PEI,853,1070,ZP,PC,zS(Y(853)),zS(Y(1070)),zS,zS,2)
# patio de la entrada (10)
cara('Patio de la entrada, tapia al cardo','E',52,75,795,ZC,HC,CAL,1); cara('Patio de la entrada, muro norte','S',75,52,453,ZC,HC,CAL,1,[(62,168),(257,453)])
cara('Patio de la entrada, muro de la hab. 5','O',453,75,387,ZC,zN,CAL,1,[(75,367)]); cara('Hab. 2, muro norte','N',367,288,453,ZC,zO,CAL,1,[(306,453)])
cara('Fachada de las fauces','O',288,367,795,ZC,zO(X(288)),CAL,1,[(407,540),(653,795)]); cara('Triclinio (7), muro norte','N',795,52,288,ZC,zS(Y(795)),CAL,1,[(186,267)])
# caras que asoman por encima de los tejados vecinos
m=.01
for lado,f,a,b,lo,hi,e in(('O',472,367,853,4.2,HA,1),('N',367,472,1008,4.6,HA,1),('E',1008,367,853,4.0,HA,1),('S',853,472,1008,4.0,HA,1),('S',387,1008,PE,2.9,zN(Y(367)),2),('N',834,1008,PE,2.9,zS(Y(853)),2),('N',795,288,472,3.2,zS(Y(795)),1)): cara('Muro sobre el tejado',lado,f,a,b,lo,hi,CAL,e,mete=m)
# fachadas
cara('Fachada al cardo maximus','O',34,57,795,-2,HC,CAL,1); cara('Fachada al cardo maximus','O',34,795,1088,-2,zS,CAL,1)
cara('Fachada norte','N',57,34,453,-1,HC,CAL,1); cara('Fachada norte','N',57,453,858,-1,zN(Y(57)),CAL,1); cara('Fachada norte','N',57,858,PE,-1.4,zN(Y(57)),CAL,2)
cara('Fachada norte, sobre la tapia','O',453,57,75,HC-.1,zN,CAL,1)
cara('Fachada este','E',PE,57,387,-2.4,lambda t:zN(max(t,Y(367))),CAL,2); cara('Fachada este','E',PE,387,834,-2.4,zE(X(PE)),CAL,2); cara('Fachada este','E',PE,834,1088,-2.4,lambda t:zS(min(t,Y(853))),CAL,2)
cara('Frente al pórtico','S',1088,34,PE,ZP,zS(Y(1088)),PR,1,[(375,402)],alto=5)
# tapias del peristilo
PF=57+FONDO*K; PP=1088+2.75*K; H1,H2=2.68,2.1        # px del extremo sur y del fondo del pórtico
for n,lado,f,g in(('Peristilo, tapia oeste','O',34,52),('Peristilo, tapia este','E',PE,PEI)):
    o={'O':'E','E':'O'}[lado]
    for a,b,h in((1088,PP,H1),(PP,PF-18 ,H2)): cara(n,lado,f,a,b if b==PP else PF,-2.6,h,CAL,2); cara(n,o,g,a,b,ZP,h,CAL,2)
    cara(n,'S',PP,*sorted((f,g)),H2,H1,CAL,2)
cara('Peristilo, tapia sur','S',PF,34,PE,-2.8,H2,CAL,2); cara('Peristilo, tapia sur','N',PF-18,52,PEI,ZP,H2,CAL,2)
# coronación: tejas en las tapias; en el resto, un corte que solo se ve al quitar el tejado
def tapa(n,x0,x1,y0,y1,h,m_=CAL,ev=2):
    f=h if callable(h) else (lambda x,y:h); q=[(X(x0),Y(y1)),(X(x1),Y(y1)),(X(x1),Y(y0)),(X(x0),Y(y0))]; obj(n,[(x,y,f(x,y)) for x,y in q],[(0,1,2,3)],m_,'Muros',ev)
def corona(x0,x1,y0,y1,h): tapa('Coronación de la tapia',x0,x1,y0,y1,h,EXT)
corona(34,52,57,795,HC); corona(52,453,57,75,HC)
for a,b in((34,52),(PEI,PE)): corona(a,b,1088,PP,H1); corona(a,b,PP,PF,H2)
corona(52,PEI,PF-18,PF,H2)
cumb('tapia norte',(X(52),Y(66),HC),(X(453),Y(66),HC)); cumb('tapia sur',(X(34),Y(PF-9),H2),(X(PE),Y(PF-9),H2))
for a in(43,PE-9): cumb('tapia del peristilo',(X(a),Y(PP),H2),(X(a),Y(PF-18),H2))
fN,fO,fE,fS=(lambda x,y:zN(max(y,Y(367)))),(lambda x,y:zO(x)),(lambda x,y:zE(x)),(lambda x,y:zS(min(y,Y(853))))
fS2=lambda x,y:zS(y)
for q in((453,490,57,367),(490,PE,57,75),(633,652,75,367),(840,858,75,367),(1008,1026,75,367),(PEI,PE,75,367),(1008,PE,367,387)): tapa('Corte del muro',*q,fN)
for q in((288,453,367,387),(453,472,367,387),(288,306,387,795),(306,472,540,559),(306,472,653,672)): tapa('Corte del muro',*q,fO)
for q in((PEI,PE,387,834),(1008,PEI,484,502),(1008,PEI,718,736)): tapa('Corte del muro',*q,fE)
for q in((34,472,795,812),(34,52,812,1070),(472,490,853,1070),(662,680,853,1070),(838,856,853,1070),(930,948,853,1070),(PEI,PE,853,1070),(34,PE,1070,1088),(1008,PE,834,853)): tapa('Corte del muro',*q,fS if q[0]>=1008 else fS2)
for q in((472,1008,367,387),(472,1008,834,853),(472,490,387,834),(990,1008,387,834)): tapa('Corte del muro',*q,HA)
# ---------- suelos
def piso(n,x0,x1,y0,y1,z,m,ev,uv=None): return suelo(n,X(x0),X(x1),Y(y1),Y(y0),z,m,ev,uv)
I=(710,771,577,692)                                 # brocal del impluvium; la pila mide 2,15 x 1,10 m
atr=(X(490),X(990),Y(834),Y(387)); hu=(X(I[0]),X(I[1]),Y(I[3]),Y(I[2])); corte_e=X(825) # hasta aquí se excavó el atrio
campo('Atrio (1), opus signinum',atr[0],corte_e,atr[2],atr[3],0,SIG,0,[hu]); suelo('Atrio (1), parte sin excavar',corte_e,atr[1],atr[2],atr[3],0,SIG,1)
piso('Hab. 2, signinum con teselas sueltas',306,472,387,540,0,AZA,0); piso('Hab. 3, opus signinum',306,472,672,795,0,SIG,0); piso('Fauces (4), opus signinum',306,472,559,653,0,SIG,0)
piso('Hab. 5, mosaico',490,633,75,367,0,mat('Hab. 5: opus tessellatum','heura_5.jpg',rough=.4,bump=.1),0,True); piso('Triclinio (6), mosaico',652,840,75,367,0,mat('Triclinio (6): opus tessellatum','heura_6.jpg',rough=.4,bump=.1),0,True)
def lamina(n,x0,x1,y0,y1,z,m,ev,giro=0):
    """dibujo fino sobre el pavimento; giro: cuartos de vuelta de la textura"""
    u=[(0,0),(1,0),(1,1),(0,1)]; return obj(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,'Suelos',ev,u[-giro:]+u[:-giro] if giro else u)
lamina('Umbral de las hojas de hiedra',X(540),X(594),Y(387),Y(367),.004,UH,0); lamina('Umbral de las rosetas',X(704),X(794),Y(387),Y(367),.004,UR,0); lamina('Umbral del meandro',X(633),X(652),Y(366),Y(338),.004,UM,0)
c5=X(561.5); lamina('Hueco del emblema perdido',c5-.35,c5+.35,Y(75)-1.75,Y(75)-1.05,.004,SIG,1); c6=X(746); lamina('Hueco del emblema perdido',c6-.45,c6+.45,Y(75)-3.0,Y(75)-2.1,.004,SIG,1)
piso('Cocina, tierra batida',858,1008,75,367,0,TIE,2); piso('Despensa, tierra batida',1026,PEI,75,367,0,TIE,2)
piso('Tablinum, suelo supuesto',1008,PEI,502,718,0,AZA,2); piso('Sala noreste, suelo supuesto',1008,PEI,387,484,0,SIG,2); piso('Sala sureste, suelo supuesto',1008,PEI,736,834,0,SIG,2)
piso('Triclinio (7), signinum con cruces',52,472,812,1070,ZP,CRU,0); piso('Hab. 8, signinum con cruces',490,662,853,1070,ZP,CRU,0)
piso('Hab. 9, signinum con cantos',680,776,853,1070,ZP,CAN,0); piso('Hab. 9, parte sin excavar',776,838,853,1070,ZP,CAN,1)
piso('Paso al peristilo, suelo',856,930,853,1070,ZP,SIG,1); losa('Peldaño al peristilo',X(870),X(916),Y(853)-.35,Y(853),ZP,-.2,PIEDRA,1); piso('Oecus, suelo supuesto',948,PEI,853,1070,ZP,SIG,2)
# el sitio de los lechos del triclinio 7, al oeste, marcado con teselas
LI=mat('Línea de teselas','heura_linea.jpg',rough=.45); tx0,ty0,ty1=X(52),Y(1070),Y(812); lf=4.1; lb=1.35
def linea(x0,y0,x1,y1):
    n=max(1,round(abs(x1-x0)+abs(y1-y0))); ho=x1!=x0
    for i in range(n):
        a,b=i/n,(i+1)/n
        if ho: lamina('Triclinio (7), línea de los lechos',x0+(x1-x0)*a,x0+(x1-x0)*b,y0-.03,y0+.03,ZP+.004,LI,0)
        else: lamina('Triclinio (7), línea de los lechos',x0-.03,x0+.03,y0+(y1-y0)*a,y0+(y1-y0)*b,ZP+.004,LI,0,1)
linea(tx0+lb,ty0+lb,tx0+lb,ty1-lb); linea(tx0+lb+.03,ty0+lb-.03,tx0+lf,ty0+lb-.03); linea(tx0+lb+.03,ty1-lb+.03,tx0+lf,ty1-lb+.03); linea(tx0+lf,ty0+.05,tx0+lf,ty0+lb-.06); linea(tx0+lf,ty1-lb+.06,tx0+lf,ty1-.05)
piso('Patio de la entrada (10)',52,453,75,367,ZC,TIE,1); piso('Patio de la entrada (10)',52,288,367,795,ZC,TIE,1)
losa('Peldaño de las fauces',X(288)-.32,X(288),Y(653),Y(559),ZC,ZC+.05,PIEDRA,2)
yp=Y(PP); piso('Pórtico del peristilo (11)',52,PEI,1088,PP,ZP,SIG,2); piso('Jardín del peristilo (11)',52,PEI,PP,PF-18,ZP-.06,HUE,2)
cara4('Pórtico, bordillo',[(X(52),yp,ZP-.06),(X(PEI),yp,ZP-.06),(X(PEI),yp,ZP),(X(52),yp,ZP)],PIEDRA,2,'Suelos')
# ---------- impluvium y pretiles del atrio tetrástilo
zb_,zf_=.25,-.05
foso('Impluvium',X(721),X(760),Y(681),Y(588),zb_,zf_,SIG,0)
for a,b,c,d in((710,721,577,692),(760,771,577,692),(721,760,577,588),(721,760,681,692)): losa('Impluvium, brocal',X(a),X(b),Y(d),Y(c),zf_,zb_,EXT,0)
agua('Agua del impluvium',X(721),X(760),Y(681),Y(588),.10,AG)
ha=.72
def pretil(x0,x1,y0,y1,ev): losa('Pretil del impluvium',X(x0),X(x1),Y(y1),Y(y0),0,ha,CAL,ev,'Muros')
for q,e in(((669,686,566,614),0),((669,686,645,708),0),((715,765,718,735),0),((695,715,718,735),1),((765,776,718,735),1),((695,776,540,557),1),((786,803,566,708),1)): pretil(*q,e)
for x0,x1,y0,y1 in((669,686,566,614),(669,686,645,708),(695,776,718,735),(695,776,540,557),(786,803,566,708)): losa('Pretil, remate',X(x0)-.03,X(x1)+.03,Y(y1)-.03,Y(y0)+.03,ha,ha+.05,PIEDRA,1,'Muros')
CX,CY=(677.5,794.5),(548.5,726.5); ZQ=4.05
for a in CX:
    for b in CY: columna(X(a),Y(b),0,ZQ,1.35,(.45,.7,.85,1.05))
# ---------- cubiertas
cx0,cx1,cy0,cy1=X(685),X(787),Y(717),Y(558); zb,zt=4.55,5.5; x0,x1,y0,y1=atr
faldon('atrio norte',[(cx0,cy1,zb),(cx1,cy1,zb),(x1,y1,zt),(x0,y1,zt)]); faldon('atrio sur',[(cx0,cy0,zb),(cx1,cy0,zb),(x1,y0,zt),(x0,y0,zt)]); faldon('atrio oeste',[(cx0,cy0,zb),(cx0,cy1,zb),(x0,y1,zt),(x0,y0,zt)]); faldon('atrio este',[(cx1,cy0,zb),(cx1,cy1,zb),(x1,y1,zt),(x1,y0,zt)])
for b in CY: caja('Viga del atrio',x0-.2,x1+.2,Y(b)-.16,Y(b)+.16,ZQ,ZQ+.3,MAD,'Columnas y vigas',2)
for a in CX: caja('Viga del atrio, travesaño',X(a)-.14,X(a)+.14,y0-.2,y1+.2,ZQ+.02,ZQ+.28,MAD,'Columnas y vigas',2)
for p,q in(((x0-.22,y0-.22),(x1+.22,y0-.22)),((x0-.22,y1+.22),(x1+.22,y1+.22)),((x0-.22,y0-.22),(x0-.22,y1+.22)),((x1+.22,y0-.22),(x1+.22,y1+.22))): cumb('atrio',(*p,HA),(*q,HA))
o=.35
def fx(n,xa,xb,ya,yb,f,**k): faldon(n,[(xa,ya,f(ya)),(xb,ya,f(ya)),(xb,yb,f(yb)),(xa,yb,f(yb))],**k) # corre en x; alero en ya
def fy(n,ya,yb,xa,xb,f,**k): faldon(n,[(xa,ya,f(xa)),(xa,yb,f(xa)),(xb,yb,f(xb)),(xb,ya,f(xb))],**k)
fx('ala norte',X(453)-.2,X(PE)+.3,Y(57)+o,Y(367),zN); cumb('ala norte',(X(1008),Y(372),zN(Y(367))),(X(PE)+.3,Y(372),zN(Y(367))))
fy('ala oeste',Y(795),Y(367)+.2,X(288)-o,X(472),zO); fy('ala este',Y(834),Y(387),X(PE)+o,X(1008),zE)
fx('ala sur',X(472),X(PE)+.3,Y(1088)-.12,Y(853),zS); fx('triclinio 7',X(34)-.25,X(472),Y(1088)-.12,Y(795)+.05,zS)
cumb('ala sur',(X(1008),Y(845),zS(Y(853))),(X(PE)+.3,Y(845),zS(Y(853)))); cumb('triclinio 7',(X(34)-.25,Y(795),zS(Y(795))),(X(472),Y(795),zS(Y(795))))
# pórtico al cardo maximus: los pilares están en la planta de la segunda fase
xp=X(-71); zpa,zpb=2.62,3.3
for i,p in enumerate((98,234,372,508,647,774,901,1035)):
    e=0 if i<7 else 1; caja('Pilar del pórtico, base',xp-.42,xp+.42,Y(p)-.42,Y(p)+.42,-1.4,.05-.09*i,PIE,'Columnas y vigas',e); caja('Pilar del pórtico',xp-.24,xp+.24,Y(p)-.24,Y(p)+.24,.05-.09*i,zpa-.3,CAL,'Columnas y vigas',2)
caja('Arquitrabe del pórtico',xp-.15,xp+.15,Y(1088),Y(57),zpa-.3,zpa-.04,MAD,'Columnas y vigas',2)
zR=recta(xp,zpa,X(34),zpb); fy('pórtico al cardo',Y(1088),Y(57),xp-.4,X(34)-.02,zR)
# pórtico del peristilo
zc=1.72; n=8; zT=recta(yp,2.02,Y(1088),2.62) # con ocho columnas, el eje del paso al jardín queda libre
for i in range(n): columna(X(52)+.55+(X(PEI)-X(52)-1.1)*i/(n-1),yp+.28,ZP,zc)
caja('Arquitrabe del peristilo',X(52),X(PEI),yp+.14,yp+.42,zc,zc+.24,MAD,'Columnas y vigas',2); fx('pórtico del peristilo',X(52),X(PEI),yp-.15,Y(1088)-.02,zT)
# ---------- patio de la entrada, fase 1: dos depósitos estucados de rojo
def deposito(n,x0,x1,y0,y1,g,h,fase,ev,liq=None,nivel=.3,dentro=ROJO):
    """x0..y1: hueco interior (px). g: (oeste, este, norte, sur), grueso de cada murete en px; 0 si apoya en un muro de la casa. ev: evidencia de cada uno"""
    f='Fase %d'%fase; go,ge,gn,gs=g; b=ZC-.3; z=ZC+h; e=.02
    for q,w,v in(((x0-go,x0,y0-gn,y1+gs),go,ev[0]),((x1,x1+ge,y0-gn,y1+gs),ge,ev[1]),((x0,x1,y0-gn,y0),gn,ev[2]),((x0,x1,y1,y1+gs),gs,ev[3])):
        if w: losa(n+', muro',X(q[0]),X(q[1]),Y(q[3]),Y(q[2]),b,z,CAL,v,f)
    a,b_,c,d=X(x0),X(x1),Y(y1),Y(y0); zi=ZC+.03; zt_=z-.03
    for q in([(a,c,zi),(a,c,zt_),(a,d,zt_),(a,d,zi)],[(b_,d,zi),(b_,d,zt_),(b_,c,zt_),(b_,c,zi)],[(a,d,zi),(a,d,zt_),(b_,d,zt_),(b_,d,zi)],[(b_,c,zi),(b_,c,zt_),(a,c,zt_),(a,c,zi)]):
        cx,cy=(a+b_)/2,(c+d)/2; q=[(x+(.012 if x<cx else -.012),y+(.012 if y<cy else -.012),z_) for x,y,z_ in q]; cara4(n+', estuco',q[::-1],dentro,0 if max(ev)<2 else 1,f)
    cara4(n+', fondo',[(a,c,zi),(b_,c,zi),(b_,d,zi),(a,d,zi)],SIG,0,f)
    if liq=='agua': agua(n.replace('Depósito','Agua del depósito'),a+.012,b_-.012,c+.012,d-.012,ZC+nivel,AG,f)
    if liq=='mosto': losa('Mosto',a+.012,b_-.012,c+.012,d-.012,zi,ZC+nivel,MOSTO,2,f)
deposito('Depósito grande',306,453,75,367,(18,0,0,0),.62,1,(0,0,0,0),'agua',.40)
deposito('Depósito pequeño',247,288,242,367,(17,0,17,0),.55,1,(1,0,1,0),'agua',.32)
losa('Muro entre depósitos',X(213),X(247)-.43,Y(330),Y(310),ZC-.3,ZC+.55,CAL,0,'Fase 1')
def banco(x0,x1,y0,y1,z,c,m=PIEDRA):
    largo=x1-x0>y1-y0; caja('Banco',x0,x1,y0,y1,z+.36,z+.45,m,c,2)
    for k in((x0+.12,x0+.3),(x1-.3,x1-.12)) if largo else ((y0+.12,y0+.3),(y1-.3,y1-.12)): caja('Banco, pie',*((*k,y0+.05,y1-.05) if largo else (x0+.05,x1-.05,*k)),z,z+.36,m,c,2)
banco(X(288)-.5,X(288)-.05,Y(780),Y(690),ZC,'Fase 1'); banco(X(288)-.5,X(288)-.05,Y(535),Y(440),ZC,'Fase 1')
def maceta(x,y,z,c,r=.3): revol('Maceta',[(0,0),(.16,0),(.24,.34),(.27,.36),(.27,.4),(.2,.4),(0,.36)],(x,y,z),BAR,c,2,16); mata('Mata',(x,y,z+.4+r*.8),r,r,r*1.1,420,c,.06)
for a,b in((85,110),(85,770),(200,770),(85,430)): maceta(X(a),Y(b),ZC,'Fase 1')
# fase 2: elaboración de vino. La planta dibuja dos depósitos, pero en el suelo del grande queda la marca de un muro: eran tres (Forn 2024, p. 266).
# De 2,6 x 2,5 m y escalonados hacia el oeste
muretes('Depósitos de mosto, muro',[X(p) for p in(61,79,191,209,312.5,330.5,434,453)],[Y(p) for p in(243,226,126,108)],[[1,0,0,0,1,0,0],[1,None,0,None,1,None,0],[1,0,0,0,1,0,0]],ZC-.3,ZC+.85,CAL,'Fase 2',SIG)
for n,a,b,h in(('oeste',79,191,.22),('central',209,312.5,.36),('este',330.5,434,.50)): losa('Depósito de mosto '+n,X(a),X(b),Y(226),Y(126),ZC-.1,ZC+.03,SIG,0,'Fase 2'); losa('Mosto',X(a),X(b),Y(226),Y(126),ZC+.03,ZC+h,MOSTO,2,'Fase 2')
prensa(X(52)+3.0,Y(312),ZC)
for j in range(3):
    for i in range(8): anfora((X(75)+i*.36+.18*(j%2),Y(775)+j*.33,ZC-.2),R(random.uniform(-.05,.05),'X')@R(random.random()*3,'Z'),'Fase 2',1)
def dolio(x,y,z,c,s=1,tapa_=True):
    revol('Dolio',[(0,0),(.2*s,0),(.42*s,.3*s),(.5*s,.62*s),(.42*s,.95*s),(.27*s,1.1*s),(.32*s,1.16*s),(.26*s,1.17*s),(.22*s,1.06*s)],(x,y,z),BAR,c,2,24)
    if tapa_: revol('Dolio, tapa',[(0,1.2*s),(.3*s,1.19*s),(.3*s,1.16*s)],(x,y,z),MAD,c,2,20)
for i in range(3): dolio(X(288)-.65,Y(700)-i*1.12,ZC,'Fase 2',.95)
# ---------- mobiliario (inventado)
def vasija(x,y,z,s=1,m=BAR,c='Mobiliario'): revol('Olla',[(0,0),(.07*s,0),(.13*s,.08*s),(.12*s,.16*s),(.08*s,.2*s),(.1*s,.23*s),(.08*s,.22*s)],(x,y,z),m,c,2,16)
def arca(x0,x1,y0,y1,z,h=.6):
    caja('Arca',x0,x1,y0,y1,z+.06,z+h,MAD,'Mobiliario',2); caja('Arca, tapa',x0-.02,x1+.02,y0-.02,y1+.02,z+h,z+h+.05,MAD,'Mobiliario',2)
    for t in(.25,.75): xx=x0+(x1-x0)*t; yy=y0+(y1-y0)*t; caja('Arca, herraje',*((xx-.025,xx+.025,y0-.012,y1+.012) if x1-x0>y1-y0 else (x0-.012,x1+.012,yy-.025,yy+.025)),z+.06,z+h+.056,BRO,'Mobiliario',2)
# atrio: arca, altar doméstico y candelabros
arca(X(505),X(505)+1.15,Y(834)+.06,Y(834)+.62,0)
lx=X(620); caja('Larario, basamento',lx-.55,lx+.55,Y(834),Y(834)+.4,0,1.0,CAL,'Mobiliario',2); caja('Larario, repisa',lx-.6,lx+.6,Y(834),Y(834)+.45,1.0,1.07,PIEDRA,'Mobiliario',2); caja('Larario, fondo',lx-.45,lx+.45,Y(834),Y(834)+.05,1.07,1.95,ROJO,'Mobiliario',2)
for s in(-1,1): revol('Larario, columnilla',[(.045,0),(.035,.05),(.03,.8),(.05,.88)],(lx+s*.42,Y(834)+.33,1.07),MAR,'Mobiliario',2,12); revol('Lar de bronce',[(0,0),(.05,0),(.05,.03),(.02,.05),(.045,.14),(.05,.2),(.02,.25),(.028,.29),(0,.33)],(lx+s*.16,Y(834)+.2,1.07),BRO,'Mobiliario',2,12)
obj('Larario, frontón',[(lx-.52,Y(834),1.95),(lx+.52,Y(834),1.95),(lx,Y(834),2.3),(lx-.52,Y(834)+.4,1.95),(lx+.52,Y(834)+.4,1.95),(lx,Y(834)+.4,2.3)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],CAL,'Mobiliario',2)
lampadario(X(975),Y(505),0); lampadario(X(975),Y(715),0)
# hab. 2, alcoba; hab. 3, telar
lecho(X(330),Y(478),0,2.0,.95,True); arca(X(400),X(400)+1.0,Y(540)+.05,Y(540)+.5,0,.5)
tx=X(330); ty=Y(735)
for s in(-1,1): caja('Telar, montante',tx-.05,tx+.05,ty+s*.85-.05,ty+s*.85+.05,0,2.0,MAD,'Mobiliario',2)
revol('Telar, enjulio',[(.045,-1.0),(.045,1.0)],(tx,ty,1.95),MAD,'Mobiliario',2,12,R(math.pi/2,'X')); caja('Telar, lienzo',tx+.055,tx+.065,ty-.7,ty+.7,1.0,1.95,TELA2,'Mobiliario',2); caja('Telar, travesaño',tx-.03,tx+.03,ty-.85,ty+.85,.42,.48,MAD,'Mobiliario',2)
for i in range(16):
    yy=ty-.68+i*.0906; caja('Telar, urdimbre',tx+.057,tx+.063,yy-.004,yy+.004,.28,1.0,LINO,'Mobiliario',2); caja('Telar, pesa',tx+.03,tx+.09,yy-.032,yy+.032,.16,.28,BAR,'Mobiliario',2)
silla(tx+.75,ty,0); revol('Cesto de lana',[(0,0),(.17,0),(.22,.3),(.19,.3),(.16,.2),(0,.24)],(X(440),Y(690),0),mat('Esparto',color=(.42,.31,.15),rough=1,ruido=20,bump=.6),'Mobiliario',2,18)
# hab. 5: dos lechos enfrentados; triclinio 6: tres lechos en el sitio que marca la orla
lecho(X(490)+.62,Y(75)-1.6,0,2.2,.9,True); lecho(X(633)-.62,Y(75)-1.6,0,2.2,.9,True); lampadario(c5,Y(75)-.35,0)
lecho(c6,Y(75)-.78,0,2.0,1.0,False); lecho(X(652)+.75,Y(75)-2.3,0,2.3,.95,True); lecho(X(840)-.75,Y(75)-2.3,0,2.3,.95,True)
def velador(x,y,z,r=.36,h=.55):
    revol('Velador',[(0,h-.05),(r,h-.05),(r,h),(0,h)],(x,y,z),MAR,'Mobiliario',2,24); revol('Velador, pie',[(.16,0),(.16,.04),(.04,.08),(.035,h-.12),(.1,h-.05)],(x,y,z),BRO,'Mobiliario',2,14)
    revol('Cuenco',[(0,.01),(.05,0),(.05,.03),(.13,.09),(.12,.09),(.04,.05)],(x+.1,y,z+h),BRO,'Mobiliario',2); revol('Jarra de bronce',[(0,0),(.04,0),(.07,.08),(.08,.14),(.04,.2),(.035,.24),(.05,.26)],(x-.13,y+.06,z+h),BRO,'Mobiliario',2)
velador(c6,Y(75)-2.05,0); lampadario(X(652)+.35,Y(367)+2.2,0); lampadario(X(840)-.35,Y(367)+2.2,0)
# tablinum: mesa de trabajo
mx,my=X(1105),Y(610); mesa(mx,my,0,.75,1.6,.78)
for dy in(-.4,-.1,.3): revol('Rollo',[(0,-.16),(.028,-.16),(.028,.16),(0,.16)],(mx+dy*.2,my+dy,.81),mat('Papiro',color=(.72,.60,.40),rough=.9),'Mobiliario',2,10,R(math.pi/2,'Y')@R(dy,'X'))
silla(mx+.75,my,0); silla(mx-.85,my+.3,0); lampadario(X(1030),Y(520),0); lampadario(X(1030),Y(700),0); arca(X(1040),X(1040)+1.2,Y(502)-.6,Y(502)-.06,0)
# salas del este
lecho(X(PEI)-.65,Y(436),0,1.9,.95,True); arca(X(1040),X(1040)+1.0,Y(387)-.55,Y(387)-.05,0,.5); mesa(X(1100),Y(785),0,1.2,.6,.75); silla(X(1100),Y(785)+.7,0)
# cocina: fogón de obra con ollas, mesa y dolios; despensa: ánforas en la arena
fx0,fx1,fy0=X(858),X(858)+.95,Y(300); caja('Fogón de obra',fx0,fx1,fy0,Y(120),0,.85,CAL,'Mobiliario',2); caja('Fogón, solera',fx0,fx1+.03,fy0-.03,Y(120)+.03,.85,.91,BAR,'Mobiliario',2)
for t in(.22,.55,.85): yy=fy0+(Y(120)-fy0)*t; caja('Fogón, leñera',fx1-.02,fx1+.004,yy-.35,yy+.35,.08,.55,HOL,'Mobiliario',2)
for t,s in((.2,1.4),(.36,1.0),(.62,1.6),(.86,1.1)):
    yy=fy0+(Y(120)-fy0)*t; vasija(fx0+.45,yy,.98,s,HOL if s>1.2 else BAR)
    for a in(0,2.1,4.2): caja('Trébede',fx0+.45+.09*s*math.cos(a)-.01,fx0+.45+.09*s*math.cos(a)+.01,yy+.09*s*math.sin(a)-.01,yy+.09*s*math.sin(a)+.01,.91,.98,BRO,'Mobiliario',2)
    revol('Brasas',[(0,.05),(.06,.04),(.1,0)],(fx0+.45,yy,.91),FUE,'Mobiliario',2,12)
mesa(X(958),Y(215),0,.8,1.6,.8); vasija(X(958),Y(215)+.4,.8,1.1); vasija(X(958)+.1,Y(215)-.3,.8,.8,BRO); revol('Mortero',[(0,0),(.1,0),(.17,.1),(.2,.1),(.2,.12),(.14,.11),(0,.04)],(X(958)-.1,Y(215),.8),PIEDRA,'Mobiliario',2,20)
dolio(X(985),Y(105),0,'Mobiliario',.85); 
for j in range(2):
    for i in range(8): anfora((X(PEI)-.25-.33*j,Y(100)-i*.36-.18*j,-.15),R(random.uniform(-.05,.05),'X')@R(random.random()*3,'Z'),'Mobiliario',2)
for i in range(2): dolio(X(1026)+.6,Y(110)-i*1.15,0,'Mobiliario',.9)
# triclinio 7: los lechos, dentro de las líneas del pavimento
tm=(ty0+ty1)/2; lecho(tx0+.72,tm,ZP,2.6,1.05,True); lecho(tx0+2.75,ty1-.72,ZP,2.4,1.05,False); lecho(tx0+2.75,ty0+.72,ZP,2.4,1.05,False); velador(tx0+2.6,tm,ZP,.48)
for y_ in(ty0+.4,ty1-.4): lampadario(X(472)-.45,y_,ZP)
mesa(X(440),Y(845),ZP,1.1,.55,.85,MAR); vasija(X(440)-.2,Y(845),ZP+.85,1.3,BRO); vasija(X(440)+.25,Y(845),ZP+.85,1.0,BRO)
# hab. 8, dormitorio; hab. 9, almacén de la casa; oecus
lecho(X(662)-.65,Y(853)-1.3,ZP,2.0,1.0,True); arca(X(500),X(500)+1.1,Y(853)-.62,Y(853)-.06,ZP); lampadario(X(662)-.4,Y(853)-2.7,ZP); silla(X(515),Y(1030),ZP)
mesa(X(700)+.2,Y(930),ZP,.7,1.8,.8); vasija(X(700)+.2,Y(930)+.5,ZP+.8,1.2); vasija(X(700)+.2,Y(930)-.2,ZP+.8); arca(X(838)-.65,X(838)-.08,Y(990),Y(990)+1.2,ZP); dolio(X(805),Y(880),ZP,'Mobiliario',.8)
lecho(X(1060),Y(853)-.75,ZP,2.4,1.05,False); lecho(X(948)+.75,Y(960),ZP,2.2,1.05,True); velador(X(1070),Y(960),ZP,.42); lampadario(X(PEI)-.4,Y(853)-.4,ZP)
# jardín del peristilo
banco(X(400),X(400)+1.7,Y(1088)-.52,Y(1088)-.08,ZP,'Mobiliario')
ZJ=ZP-.06; jx0,jx1,jy0,jy1=X(52)+1.0,X(PEI)-1.0,Y(PF-18)+.9,yp-1.0; xm=X(893); cam=.8; ym=(jy0+jy1)/2
caja('Sendero',X(52),X(PEI),jy1,yp,ZJ-.1,ZJ+.02,TIE,'Jardin',2); caja('Sendero',xm-cam,xm+cam,Y(PF-18),jy1,ZJ-.1,ZJ+.02,TIE,'Jardin',2)
def seto(xa,xb,ya,yb):
    caja('Seto (interior)',xa,xb,ya,yb,ZJ,ZJ+.42,HOJA[2],'Jardin',2); mata('Seto',((xa+xb)/2,(ya+yb)/2,ZJ+.27),(xb-xa)/2+.08,(yb-ya)/2+.08,.24,int(330*max(xb-xa,yb-ya)),t=.05,lleno=True)
g=.12
for a,b in((jx0,xm-cam-.3),(xm+cam+.3,jx1)):
    seto(a,b,jy1-2*g,jy1); seto(a,b,jy0,jy0+2*g)
    for x_ in(a,b-2*g): seto(x_,x_+2*g,jy0+2*g,jy1-2*g)
    k=max(1,round((b-a)/6))
    for i in range(k): arbol(a+(b-a)*(i+.5)/k,ym+(-1)**i*.8,ZJ,2.2,1.3,3600)
    for _ in range(int((b-a)*1.3)): r=random.uniform(.2,.38); mata('Mata',(random.uniform(a+.6,b-.6),random.uniform(jy0+.6,jy1-.6),ZJ+r*.8),r,r,r,360,t=.06)
# la hiedra que da nombre a la casa, en la tapia del jardín
for i in range(9): mata('Hiedra',(X(52)+2+i*2.95+random.uniform(-.5,.5),Y(PF-18)+.10,ZJ+random.uniform(.8,1.3)),random.uniform(.7,1.2),.10,random.uniform(.6,1.0),900,t=.06,lleno=True)
# ---------- entorno, cielo y cámaras
bx0,bx1,by0,by1=-8.5,ANCHO+5,-5,FONDO+5
caja('Calle',bx0,0,by0,by1,-3,-.45,CALLE,'Entorno',1); caja('Calle',0,bx1,by0,0,-3,-1.4,CALLE,'Entorno',1); caja('Calle',ANCHO,bx1,0,by1,-3,-1.0,CALLE,'Entorno',1); caja('Calle',0,ANCHO,FONDO,by1,-3,0.1,CALLE,'Entorno',1)
w=bpy.data.worlds.new('Cielo'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); sk=nt.nodes.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'
sd=Vector((-190,-240,260)).normalized(); sk.sun_disc=False; sk.sun_elevation=math.asin(sd.z); sk.sun_rotation=math.atan2(sd.x,sd.y); nt.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.17
l=bpy.data.lights.new('Sol','SUN'); l.energy=4.2; l.angle=.0093; l.color=(1,.94,.84); so=bpy.data.objects.new('Sol',l); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
def camara(n,p,t,f,ex=.2):
    c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=300; o=bpy.data.objects.new(n,c); o['exposicion']=ex; o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
S.camera=camara('1 Atrio',(X(505),Y(800),1.62),(X(850),Y(500),1.5),17,4.0)
camara('2 Planta abierta',(ANCHO/2+3,-13,42),(ANCHO/2,18.5,0),31,.1); camara('3 Triclinio',(X(746),Y(367)+.4,1.62),(X(746),Y(75),.6),18,5.6); camara('4 Exterior',(-22,-10,20),(12,19,0),31,.1)
camara('5 Patio de vino',(X(275),Y(400),3.0),(X(180),Y(190),.0),17,.3); camara('6 Umbral de la hiedra',(X(567),Y(387)-.75,1.5),(X(567),Y(367),0),30,6.2); camara('7 Peristilo',(X(860),2.0,1.3),(X(300),Y(1088),.6),22,.4); camara('8 Triclinio 7',(X(455),Y(1050),1.2),(X(100),Y(900),.1),17,4.8)
S.render.engine='CYCLES'; S.cycles.samples=64; S.cycles.use_denoising=True; S.cycles.max_bounces=8; S.cycles.sample_clamp_indirect=6; S.render.resolution_x,S.render.resolution_y=1600,1000
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.unit_settings.system='METRIC'
col('Fase 2').hide_render=True; col('Fase 2').hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQ,'casa-heura.blend'),relative_remap=True)
print('OK',len(bpy.data.objects),'objetos',sum(len(m.polygons) for m in bpy.data.meshes),'caras')
