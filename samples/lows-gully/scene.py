import sys,math,subprocess,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageOps
import terra; from terra import *
from daystorescue import maps
FPS=24; W,H=1920,1080; T=21.2
GLOW,GLOW2,CREAM=heat.GLOW,heat.GLOW2,heat.CREAM
FONT='../../daystorescue/fonts/SpaceGrotesk-Variable.ttf'
@lru_cache(None)
def font(s,b=700):
    f=ImageFont.truetype(FONT,s); f.set_variation_by_axes([b]); return f
ease=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)))
def text(im,x,y,s,size,a=1,fill=CREAM,b=700,anchor='la'):
    if a<=0: return
    l=Image.new('L',im.size,0); ImageDraw.Draw(l).text((x,y),s,font=font(size,b),fill=int(255*a),anchor=anchor); im.paste(tuple(fill),(0,0),l)
def noise(x,y,seed):
    r=np.random.default_rng(seed); o=0
    for k,(s,a) in enumerate(((2600,.55),(1100,.3),(480,.15))):
        g=r.random((64,64)).astype(np.float32); u,v=np.mod(x/s,63),np.mod(y/s,63); u=np.clip(u,0,62.99);v=np.clip(v,0,62.99); i,j=u.astype(int),v.astype(int); u=u-i;v=v-j; u=u*u*(3-2*u);v=v*v*(3-2*v)
        o=o+a*((g[j,i]*(1-u)+g[j,i+1]*u)*(1-v)+(g[j+1,i]*(1-u)+g[j+1,i+1]*u)*v)
    return o
def land(c,t,p=B,level=1750):
    dep=trace(c); o,x,y,z=paint(c,dep,p); ok=np.isfinite(dep)
    x=np.where(ok,x,0);y=np.where(ok,y,0)
    n=noise(x+55*t+9000,y+20*t+9000,4); e=level+900*(n-.5)          # a sea of cloud, drifting
    a=np.clip((e-z)/90,0,1)*ok; b=np.clip((e-170-z)/90,0,1)*ok
    c1=np.array(p['pale'],float)*.8+np.array(p['sky'],float)*.2; c2=np.array(p['pale'],float)*.55+np.array(p['foam'],float)*.45
    o=o*(1-a[...,None])+c1*a[...,None]; o=o*(1-b[...,None])+c2*b[...,None]
    return Image.fromarray(o.clip(0,255).astype(np.uint8)),dep
# --- the way in: over the summit from the south, then down the real floor of the gully
def way():
    south=[(6.0283,116.5467),(6.043,116.557),(6.0597,116.5672),(6.0665,116.5655),(6.0745,116.5605),(6.0762,116.5628)]
    pts=[ll(*q) for q in south]; S=blur(Z,2.0); c=(ll(6.0775,116.5644)[0]-X0)/CX; r=(Y0-ll(6.0775,116.5644)[1])/CY; c,r=int(c),int(r); seen=set(); cells=[(c,r)]
    import heapq
    start=(r,c); goal_r=int((Y0-ll(6.121,116.57)[1])/CY); dist={start:0}; prev={}; q=[(0,start)]
    while q:                                    # cheapest path that keeps to low ground
        d,(j,i)=heapq.heappop(q)
        if j<=goal_r: end=(j,i); break
        if d>dist[(j,i)]: continue
        for dj in(-1,0,1):
            for di in(-1,0,1):
                if dj or di:
                    m=(j+dj,i+di); up=max(0,S[m]-S[j,i]); w=math.hypot(dj,di)*(1+(max(0,S[m]-1000)/700)**2)+up*3
                    if d+w<dist.get(m,1e18): dist[m]=d+w; prev[m]=(j,i); heapq.heappush(q,(d+w,m))
    path=[end]
    while path[-1]!=start: path.append(prev[path[-1]])
    path=np.array(path[::-1],float); g=np.stack([X0+path[:,1]*CX,Y0-path[:,0]*CY],1); g=g[::6]
    a=np.array(pts+[tuple(v) for v in g]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))]; u=np.arange(0,s[-1],25); a=np.stack([np.interp(u,s,a[:,0]),np.interp(u,s,a[:,1])],1)
    for k in range(2): a[4:-4]=sum(a[4+i:len(a)-4+i] for i in range(-4,5))/9
    return a
try: WAY=np.load('way.npy')
except FileNotFoundError: WAY=way(); np.save('way.npy',WAY)
WZ=h(WAY[:,0].astype(np.float32),WAY[:,1].astype(np.float32))+22
def route(im,c,dep,upto,dash=(150,95),width=9):
    x,y,d=c.proj(WAY[:,0],WAY[:,1],WZ); s=2; m=Image.new('L',(W*s,H*s),0); dr=ImageDraw.Draw(m); n=int(upto*len(WAY)); last=None
    for k in range(max(0,n-1)):
        if d[k]<200: last=None; continue
        xi,yi=int(x[k]),int(y[k]); vis=0<=xi<W and 0<=yi<H and d[k]<dep[yi,xi]+160
        if vis: last=(x[k],y[k])
        if vis and (k*25)%(sum(dash))<dash[0]:
            w=width*s*min(1.25,max(.55,4500/d[k])); dr.line([(x[k]*s,y[k]*s),(x[k+1]*s,y[k+1]*s)],fill=255,width=round(w)); r=w/2-.5
            dr.ellipse([x[k]*s-r,y[k]*s-r,x[k]*s+r,y[k]*s+r],fill=255)
    m=m.resize((W,H),Image.LANCZOS); sh=ImageChops.offset(m.filter(ImageFilter.GaussianBlur(7)),0,3).point(lambda v:int(v*.75)); im.paste(BLUE_INK,(0,0),sh); im.paste(GLOW,(0,0),m); return last
BLUE_INK=heat.BLUE['ink']
def ember(im,x,y,r,a=1):
    q=int(r*4); yy,xx=np.mgrid[-q:q+1,-q:q+1]; g=np.exp(-(xx**2+yy**2)/(2*(r*1.25)**2))*.8*a; l=Image.new('L',(W,H),0); l.paste(Image.fromarray((g*255).astype('uint8')),(int(x)-q,int(y)-q)); im.paste(GLOW,(0,0),l)
    s=Image.new('L',(W*2,H*2),0); k=r*.62; ImageDraw.Draw(s).ellipse([(x-k)*2,(y-k)*2,(x+k)*2,(y+k)*2],fill=int(255*a)); im.paste(tuple(heat.mix(GLOW,CREAM,.55)),(0,0),s.resize((W,H),Image.LANCZOS))
# --- shot 1: where in the world
@lru_cache(None)
def corner():
    yy,xx=np.mgrid[0:H,0:W]; return np.exp(-((xx/900)**2+(yy/330)**2)*1.3)
def shade(im,a): im.paste(BLUE_INK,(0,0),Image.fromarray((corner()*170*a).astype('uint8')))
def chart(t):
    u=ease(t/4.2); km=5200*(520/5200)**u; lon=112.5+(116.56-112.5)*ease(t/3.0); lat=3.0+(6.08-3.0)*ease(t/3.0); k=W/(km/111.32); s=2
    im=Image.new('RGB',(W*s,H*s),heat.BLUE['dark']); d=ImageDraw.Draw(im); hw,hh=W/k/2+1,H/k/2+1
    for col,off in ((heat.BLUE['sea'],14),(None,0)):
        for (a0,b0,a1,b1),p,_ in maps.layer('10m','land'):
            if a1<lon-hw or a0>lon+hw or b1<lat-hh or b0>lat+hh or len(p)<4: continue
            q=[((W/2+(x-lon)*k)*s,(H/2-(y-lat)*k)*s) for x,y in p]; big=a0<109.5<a1 and b0<0<b1 and a1-a0<14
            if col: d.line(q,fill=col,width=off*s,joint='curve')
            else: d.polygon(q,fill=heat.BLUE['pale'] if big else heat.BLUE['sky'])
    im=im.resize((W,H),Image.LANCZOS); x,y=W/2+(116.56-lon)*k,H/2-(6.08-lat)*k; a=ease((t-1.1)/.5); 
    if a>0: ember(im,x,y,15,a)
    f=ease((t-.3)/.5); text(im,96,84,'DAY 0',104,f); text(im,100,200,'21 FEBRUARY 1994',40,f,b=500)
    bx,by=W/2+(114.2-lon)*k,H/2-(.6-lat)*k; text(im,bx,by,'BORNEO',64,ease((t-.5)/.5)*(1-ease((t-2.3)/.5)),fill=heat.BLUE['ink'],anchor='mm'); return im
def over_top(t):
    u=ease(t/9.0)*.85+t/9*.15; a=np.array([-3300,9800,5900.]); b=np.array([-500,8900,5000.]); p=a+(b-a)*u; q=np.array([-150,300,2650.])+(np.array([-150,900,2560.])-np.array([-150,300,2650.]))*u
    c=Cam(p,q,46); im,dep=land(c,t); 
    k=max(0,(t-4.35)/3.4); 
    if k>0:
        e=.40+.45*ease(k); l=route(im,c,dep,e)
        if l: ember(im,*l,13)
    f=ease((t-.9)/.5); shade(im,f); text(im,96,84,'MOUNT KINABALU',60,f); text(im,99,160,'13,435 feet · real terrain, from satellite data',32,f,b=500)
    g=ease((t-6.6)/.5)
    if g>0: x,y,_=c.proj(WAY[int(.62*len(WAY)),0],WAY[int(.62*len(WAY)),1],WZ[int(.62*len(WAY))]); text(im,x+130,y-90,"LOW'S GULLY",50,g); text(im,x+132,y-32,'route approximate',28,g,b=500)
    return im
# --- shot 3: everyone in the party
def cut(n,boxes):
    g=np.asarray(Image.open(n).convert('L'))<150; 
    m=Image.fromarray((g*255).astype('uint8')).resize((g.shape[1]*2,g.shape[0]*2),Image.LANCZOS)
    c=27 if n=='f1.jpg' else 5; m=m.filter(ImageFilter.MaxFilter(c)).filter(ImageFilter.MinFilter(c))
    if n=='f1.jpg':
        o=ImageOps.expand(m.point(lambda v:255*(v>127)),4); ImageDraw.floodfill(o,(0,0),128); m=ImageChops.lighter(m,o.crop((4,4,o.width-4,o.height-4)).point(lambda v:255*(v!=128)))
    m=m.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v:max(0,min(255,(v-100)*5))); a=np.asarray(m)>127; col=a.any(0); e=np.flatnonzero(np.diff(np.r_[0,col.astype(int),0])); seg=[(x,y) for x,y in zip(e[::2],e[1::2]) if y-x>60]; 
    if n=='f2.jpg' and len(seg)==4: k=round(.6186*g.shape[1]*2); seg=[x for a,b in seg for x in (((a,k-3),(k+3,b)) if a<k<b else ((a,b),))]
    return m,seg,float(np.nonzero(a.any(1))[0].max())
@lru_cache(None)
def people():
    o=[]
    for n in('f1.jpg','f2.jpg'):
        m,seg,foot=cut(n,None); assert len(seg)==5,(n,seg)
        for k,(a,b) in enumerate(seg):
            q=m.crop((a-6,0,b+6,m.height))
            if n=='f2.jpg' and k==0: d=ImageDraw.Draw(q); d.rectangle([0,0,int(.36*q.width),int(.205*q.height)],fill=0); d.rectangle([0,int(.74*q.height)-0,int(.0*q.width),q.height],fill=0)
            q=q.crop(q.getbbox()); full=1.0; o.append((q,n))
    ref=[max(q.height for q,n in o if n==k) for k in('f1.jpg','f2.jpg')]
    return [(q,430/ref[0 if n=='f1.jpg' else 1]) for q,n in o]
@lru_cache(None)
def backs(k):
    c=Cam((150,5200,2900),(-150,0,2900),50); im,_=land(c,0,palette(k)); return im
palette=heat.palette
def board(t):
    z=1+.02*t/5; bg=backs(0).filter(ImageFilter.GaussianBlur(3)); bg=Image.blend(bg,Image.new('RGB',(W,H),heat.BLUE['dark']),.45); w,hh=int(W*z),int(H*z); bg=bg.resize((w,hh),Image.BICUBIC).crop(((w-W)//2,(hh-H)//2,(w-W)//2+W,(hh-H)//2+H)); im=bg
    d=ImageDraw.Draw(im); gy=842; rng=np.random.default_rng(3); xs=np.linspace(-20,W+20,60); ys=gy+4+np.convolve(rng.normal(0,9,64),np.ones(5)/5,'valid'); k=ease((t-2.0)/.8)
    s=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(s).polygon([(x*2,y*2) for x,y in zip(xs,ys)]+[(W*2+40,H*2),(-40,H*2)],fill=255); im.paste(heat.BLUE['ink'],(0,0),s.resize((W,H),Image.LANCZOS))
    P=people(); left=np.linspace(150,850,5); right=np.linspace(1075,1770,5)
    mid=np.linspace(190,1730,10); ink_=heat.BLUE['ink']
    for i,(q,sc) in enumerate(P):
        x=mid[i]+((left if i<5 else right)[i%5]-mid[i])*k; on=ease((t-.1-.07*i)/.35); m=q.resize((round(q.width*sc),round(q.height*sc)),Image.LANCZOS); at=(round(x-m.width/2),gy+14-m.height)
        full=Image.new('L',(W,H),0); full.paste(m,at)
        fade=1 if i<5 else 1-.62*ease((t-3.4)/1.0)
        halo=full.filter(ImageFilter.GaussianBlur(22)).point(lambda v:min(255,int(v*1.15*on*fade))); 
        gl=heat.mix(GLOW,heat.PLUM['pale'],.0); im.paste(gl,(0,0),halo)
        rim=ImageChops.subtract(full,ImageChops.offset(full,5,3)); body=heat.mix(ink_,heat.PLUM['dark'],k if i<5 else 0)
        im.paste(body,(0,0),full); im.paste(GLOW,(0,0),rim.point(lambda v:int(v*on*fade)))
    f=ease((t-.15)/.4); 
    text(im,96,84,'TEN WENT IN',84,f*(1-ease((t-1.75)/.3)))
    a=ease((t-2.25)/.4); text(im,500,905,'5 OUT',72,a,anchor='ma'); b=ease((t-3.3)/.4); text(im,1422,905,'5 STILL MISSING',72,b,fill=heat.mix(CREAM,heat.BLUE['foam'],.5),anchor='ma')
    return im
def gorge(t):
    u=t/5; p=np.array([250,5000,2950.])+(np.array([-150,7400,4250.])-np.array([250,5000,2950.]))*(ease(u)*.6+u*.4); c=Cam(p,(-120,500,2620),50); im,dep=land(c,t+30,level=1450); im=Image.blend(im,Image.new('RGB',(W,H),heat.BLUE['ink']),.12)
    n=int(.545*len(WAY)); x,y,d=c.proj(WAY[n,0],WAY[n,1],WZ[n]); r=5200/d*13
    for i,(a,b) in enumerate(((-2.4,.2),(-1.1,-.5),(.2,.3),(1.3,-.3),(2.5,.4))): ember(im,x+a*r*1.5,y+b*r,r*.55,(.8+.2*math.sin(t*2.1+i*1.9)))
    shade(im,ease((t-.2)/.4)); text(im,96,84,'SOMEWHERE DOWN HERE',84,ease((t-.2)/.4)); text(im,100,184,'last seen 26 February',36,ease((t-.2)/.4),b=500); return im
SHOTS=[(0,3.7,chart),(3.3,11.9,over_top),(11.6,17.0,board),(16.7,T,gorge)]
def frame(n):
    t=n/FPS; out=None
    for a,b,f in SHOTS:
        if a<=t<b or (b==T and t>=a):
            i=f(t-a); out=i if out is None else Image.blend(out,i,ease((t-a)/(.4 if f is over_top else .3)))
    return out
if __name__=='__main__':
    k,m=int(sys.argv[1]),int(sys.argv[2])
    if m==0:
        ts=[1.6,3.2,5.5,9.0,11.3,13.0,14.6,16.4,18.0,20.8]
        for t in ts[k::4]: frame(int(t*FPS)).save(f'still_{t:04.1f}.png')
    else:
        for n in range(k,int(T*FPS),m): frame(n).save(f'fr/{n:04d}.jpg',quality=95)
