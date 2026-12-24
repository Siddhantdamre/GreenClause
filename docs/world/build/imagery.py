import rasterio, numpy as np, sys, io, math, json, urllib.request
from rasterio.env import Env
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
U='/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N%02d/ESA_WorldCover_10m_2021_v200_%s%s_S2RGBNIR.tif'
def name(la,lo): return U%(la,'N%02d'%la,('E%03d'%lo if lo>=0 else 'W%03d'%-lo))
def one(la,lo,bb,ppd):
    """uint16 rgbnir of tile clipped to bb=(w,s,e,n) at ppd pixels/degree"""
    w,s,e,n=max(bb[0],lo),max(bb[1],la),min(bb[2],lo+1),min(bb[3],la+1)
    if e<=w or n<=s: return None
    try:
        with rasterio.open(name(la,lo)) as d:
            sh=(4,round((n-s)*ppd[1]),round((e-w)*ppd[0]))
            return (w,s,e,n),d.read(window=from_bounds(w,s,e,n,d.transform),out_shape=sh,resampling=rasterio.enums.Resampling.average)
    except Exception as x: return None
def mosaic(bb,ppd,workers=24):
    W,H=round((bb[2]-bb[0])*ppd[0]),round((bb[3]-bb[1])*ppd[1]); out=np.zeros((4,H,W),np.uint16)
    jobs=[(la,lo) for la in range(math.floor(bb[1]),math.ceil(bb[3])) for lo in range(math.floor(bb[0]),math.ceil(bb[2]))]
    with Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY=3), ThreadPoolExecutor(workers) as ex:
        for r in ex.map(lambda j: one(*j,bb,ppd),jobs):
            if r is None: continue
            (w,s,e,n),a=r; x=round((w-bb[0])*ppd[0]); y=round((bb[3]-n)*ppd[1]); a=a[:,:H-y,:W-x]; out[:,y:y+a.shape[1],x:x+a.shape[2]]=a
    return out
def dem(bb,z):
    n=2**z; X=lambda lo:(lo+180)/360*n; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    x0,x1,y0,y1=int(X(bb[0])),int(X(bb[2])),int(Y(bb[3])),int(Y(bb[1]))
    def g(t):
        b=urllib.request.urlopen('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'%(z,*t)).read()
        a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32); return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
    M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    with ThreadPoolExecutor(16) as ex:
        for (x,y),a in ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    def sample(W,H):   # equirect grid over bb
        lo=bb[0]+(np.arange(W)+.5)/W*(bb[2]-bb[0]); la=bb[3]-(np.arange(H)+.5)/H*(bb[3]-bb[1])
        px=(np.array([X(l) for l in lo])-x0)*256-.5; py=(np.array([Y(l) for l in la])-y0)*256-.5
        i=np.clip(px.astype(int),0,M.shape[1]-2); j=np.clip(py.astype(int),0,M.shape[0]-2); fx=np.clip(px-i,0,1)[None]; fy=np.clip(py-j,0,1)[:,None]
        J,I=np.ix_(j,i); return ((M[J,I]*(1-fx)+M[J,I+1]*fx)*(1-fy)+(M[J+1,I]*(1-fx)+M[J+1,I+1]*fx)*fy)
    return sample
def tone(a,hi=2600,g=1/1.9):
    x=np.clip(a[:3].astype(np.float32)/hi,0,1)**g; return x.transpose(1,2,0)
