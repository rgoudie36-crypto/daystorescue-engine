"""Real Mount Kinabalu (Copernicus 30 m) drawn as flat inks, seen from any camera."""
import sys,math,numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,'../..')
from daystorescue import heat
B,P=heat.BLUE,heat.PLUM
D=np.load('cop.npy')
LAT0,LON0=6.078,116.565; MY,MX=110574.0,111320*math.cos(math.radians(6.08))
UP=3; ny0=int((7.0001389-6.24)*3600); ny1=int((7.0001389-6.0002)*3600); nx0=int((116.40-115.999861)*3600); nx1=int((116.74-115.999861)*3600)
Z=np.asarray(Image.fromarray(D[ny0:ny1,nx0:nx1]).resize(((nx1-nx0)*UP,(ny1-ny0)*UP),Image.BICUBIC)).astype(np.float32)
CX,CY=MX/3600/UP,MY/3600/UP
X0=(115.999861+nx0/3600-LON0)*MX; Y0=(7.0001389-ny0/3600-LAT0)*MY
def ll(lat,lon): return (lon-LON0)*MX,(lat-LAT0)*MY
def _bl(A,c,r):
    c=np.clip(c,0,A.shape[1]-1.001); r=np.clip(r,0,A.shape[0]-1.001); i=c.astype(np.int32); j=r.astype(np.int32); u=(c-i).astype(np.float32); v=(r-j).astype(np.float32)
    return (A[j,i]*(1-u)+A[j,i+1]*u)*(1-v)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*v
def h(x,y): return _bl(Z,(x-X0)/CX,(Y0-y)/CY)
def blur(a,r):
    m=int(r*3+1); k=np.exp(-.5*(np.arange(-m,m+1)/r)**2); k/=k.sum(); a=np.pad(a,m,'edge')
    a=sum(w*a[i:a.shape[0]-2*m+i] for i,w in enumerate(k)); return sum(w*a[:,i:a.shape[1]-2*m+i] for i,w in enumerate(k)).astype(np.float32)
Zs=blur(Z,1.6); gy,gx=np.gradient(Zs); gx=gx/CX; gy=-gy/CY
n=np.sqrt(gx*gx+gy*gy+1); L=np.array([-.62,.35,.70]); L/=np.linalg.norm(L)
SH=((-gx*L[0]-gy*L[1]+L[2])/n).astype(np.float32); SH=blur(SH,1.0)
STEEP=(1-1/n).astype(np.float32)
class Cam:
    def __init__(s,pos,to,fov=50,w=1920,h=1080):
        s.p=np.array(pos,float); d=np.array(to,float)-s.p; s.yaw=math.atan2(d[0],d[1]); s.f=w/2/math.tan(math.radians(fov/2)); s.w,s.h=w,h
        s.hor=h/2+ (d[2]/math.hypot(d[0],d[1]))*s.f   # vertical shift lens: uprights stay upright
        s.F=np.array([math.sin(s.yaw),math.cos(s.yaw)]); s.R=np.array([math.cos(s.yaw),-math.sin(s.yaw)])
    def proj(s,x,y,z):
        dx,dy=np.asarray(x)-s.p[0],np.asarray(y)-s.p[1]; d=dx*s.F[0]+dy*s.F[1]; r=dx*s.R[0]+dy*s.R[1]
        return s.w/2+r/d*s.f, s.hor-(np.asarray(z)-s.p[2])/d*s.f, d
def trace(c,near=250,far=26000,N=1500):
    d=(near*(far/near)**np.linspace(0,1,N)).astype(np.float32)
    k=(np.arange(c.w)+.5-c.w/2)/c.f
    x=c.p[0]+d[:,None]*(c.F[0]+k*c.R[0]); y=c.p[1]+d[:,None]*(c.F[1]+k*c.R[1])
    Hh=h(x.astype(np.float32),y.astype(np.float32)); sy=c.hor-(Hh-c.p[2])/d[:,None]*c.f
    top=np.minimum.accumulate(sy,0); dep=np.full((c.h,c.w),np.inf,np.float32); q=np.arange(c.h)+.5
    for i in range(c.w):
        t=-top[:,i]; j=np.searchsorted(t,-q); ok=j<N; jj=j[ok]; a=np.maximum(jj-1,0)
        s0,s1=top[a,i],sy[jj,i]; u=np.clip((s0-q[ok])/np.maximum(s0-s1,1e-6),0,1); dep[ok,i]=d[a]+(d[jj]-d[a])*u
    return dep
def paint(c,dep,p=B,haze=(3500,20000),glow=None):
    ok=np.isfinite(dep); dd=np.where(ok,dep,1); k=(np.arange(c.w)+.5-c.w/2)/c.f
    x=c.p[0]+dd*(c.F[0]+k*c.R[0]); y=c.p[1]+dd*(c.F[1]+k*c.R[1]); u,v=(x-X0)/CX,(Y0-y)/CY
    s=_bl(SH,u,v); z=_bl(Z,u,v)
    A=lambda n:np.array(p[n],float)
    inks=[A('ink')*.5+A('dark')*.5,A('dark')*.35+A('sea')*.65,A('sea2'),A('sky'),A('pale')*.62+A('sky')*.38]; cuts=[.16,.42,.66,.86]
    px=dd/c.f; w=.018
    col=np.broadcast_to(inks[0],s.shape+(3,)).copy()
    for q,i in zip(cuts,inks[1:]):
        a=np.clip((s-q)/w+.5,0,1)[...,None]; col=col*(1-a)+i*a
    a=(np.clip((z-3250)/250,0,1)*np.clip((s-.70)/.05,0,1)*.55)[...,None]; col=col*(1-a)+A('foam')*a   # bare granite up high
    f=np.clip((dd-haze[0])/(haze[1]-haze[0]),0,1)**.75; b=np.floor(f*7)/7; f=(.55*f+.45*b)
    low=np.clip((1900-z)/1500,0,1)*np.clip((dd-2500)/5000,0,1)*.45; f=np.clip(1-(1-f*.92)*(1-low),0,1)[...,None]
    col=col*(1-f)+(A('pale')*.55+A('sky')*.45)*f
    yy=np.linspace(0,1,c.h)[:,None,None]; g=np.clip((np.arange(c.h)[:,None,None]/max(c.hor,1)),0,1)
    sky=A('sea2')*(1-g)+(A('pale')*.8+A('foam')*.2)*g; sky=np.broadcast_to(sky,col.shape)
    out=np.where(ok[...,None],col,sky); return out,x,y,z
if __name__=='__main__':
    import time
    ims=[]
    for pos,to in (((-2500,11500,5200),(0,0,2700)),((2200,8200,3900),(-100,300,2700)),((-1500,-13500,4600),(0,0,3000)),((150,5200,2900),(-150,0,2900))):
        c=Cam(pos,to,50,960,540); t=time.time(); o,*_=paint(c,trace(c)); print(time.time()-t); ims.append(Image.fromarray(o.clip(0,255).astype('uint8')))
    s=Image.new('RGB',(1920,1080)); [s.paste(m,((i%2)*960,(i//2)*540)) for i,m in enumerate(ims)]; s.save('t.png')
