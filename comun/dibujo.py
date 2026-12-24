"""Herramientas comunes para dibujar mosaicos y morteros."""
from PIL import Image, ImageDraw
import numpy as np, math
from scipy import ndimage as nd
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
def signinum(w,h,px,seed,base=(176,112,84)):
    H,W=int(h*px),int(w*px); a=np.ones((H,W,3))*np.array(base,float)
    a*=1+.05*noise(H,W,px*.35,seed)[...,None]+.03*noise(H,W,2,seed+1)[...,None]
    n=noise(H,W,1.5,seed+2); a[n>1.75]=[198,122,88]; a[n<-2.0]=[214,196,170]; a[noise(H,W,1.4,seed+3)>2.3]=[112,66,50]
    return a
