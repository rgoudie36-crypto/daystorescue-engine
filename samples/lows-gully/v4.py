import sys; import scene; from scene import *; import terra
FPS=24; T=33.0
rng=np.random.default_rng(5)
# darker rock and forest: the pale mountain read as snow
B4=dict(B); mixc=lambda a,b,k:tuple(a[i]*(1-k)+b[i]*k for i in range(3))
B4.update(pale=mixc(B['pale'],B['sky'],.35),foam=mixc(B['pale'],B['foam'],.25))
def noise2(x,y,s,seed): 
    g=np.random.default_rng(seed).random((128,128)).astype(np.float32); u,v=np.mod(x/s,126.9),np.mod(y/s,126.9); i,j=u.astype(int),v.astype(int); u=u-i;v=v-j; return (g[j,i]*(1-u)+g[j,i+1]*u)*(1-v)+(g[j+1,i]*(1-u)+g[j+1,i+1]*u)*v
def land4(c,t):
    dep=trace(c); o,x,y,z=paint(c,dep,B4,haze=(6000,26000)); ok=np.isfinite(dep); x=np.where(ok,x,0); y=np.where(ok,y,0); z=np.where(ok,z,9e3)
    f=np.clip((3050+260*(noise2(x,y,420,1)-.5)-z)/60,0,1)[...,None]*ok[...,None]             # forest up to the tree line
    n=.62*noise2(x,y,95,2)+.38*noise2(x,y,42,3); far=np.clip(1-(np.where(ok,dep,1e5)-4500)/9000,0,1); a=np.clip((n-.50)/.05,0,1)*far
    tree=np.array(B['dark'],float)*.75+np.array(B['ink'],float)*.25; lit=np.array(B['sea2'],float)
    fo=o*.36+(tree*(1-a[...,None])+lit*a[...,None])*.64; fo=fo*far[...,None]+(o*.72+tree*.28)*(1-far[...,None]); o=o*(1-f)+fo*f
    m=np.clip((z-3050)/200,0,1)[...,None]*ok[...,None]; o=o*(1-.24*m)
    cl=noise(x+70*t+9000,y+25*t+9000,4); e=1500+900*(cl-.5); b=np.clip((e-z)/110,0,1)*ok; w=np.array(B['pale'],float)*.75+np.array(B['foam'],float)*.25; o=o*(1-b[...,None])+w*b[...,None]
    return Image.fromarray(o.clip(0,255).astype(np.uint8)),dep
@lru_cache(None)
def plate(n):
    im=Image.open(f'p4/{n}.jpg').convert('RGB')
    if n=='C2':                       # blue and plum only, no pure black, and no ripples in the pool
        a=np.asarray(im).astype(float); g=(np.clip((a[...,1]-(a[...,0]+a[...,2])/2-3)/10,0,1)*np.clip((170-a.mean(-1))/30,0,1))[...,None]; l=a.mean(-1,keepdims=True); a=a*(1-g)+l*np.array([.72,.88,1.30])*g
        l=a.mean(-1,keepdims=True); k=np.clip((60-l)/60,0,1); hot=np.clip((a[...,:1]-a[...,2:]-30)/40,0,1); a=np.maximum(a,np.array([15,21,58])*k*(1-hot)); im=Image.fromarray(a.clip(0,255).astype('uint8'))
        m=Image.new('L',im.size,0); d=ImageDraw.Draw(m); w_,h_=im.size; d.polygon([(0,int(.76*h_)),(int(.245*w_),int(.76*h_)),(int(.265*w_),int(.90*h_)),(int(.20*w_),h_),(0,h_)],fill=255); m=m.filter(ImageFilter.GaussianBlur(5)); im=Image.composite(im.filter(ImageFilter.GaussianBlur(38)),im,m)
    return im.resize((2880,round(2880*im.height/im.width)),Image.LANCZOS)
def push(n,a,b,u):
    im=plate(n); z=a[2]+(b[2]-a[2])*u; cx=a[0]+(b[0]-a[0])*u; cy=a[1]+(b[1]-a[1])*u; w=im.width/z; h_=w*H/W
    if h_>im.height: h_=im.height; w=h_*W/H
    x=min(max(cx*im.width-w/2,0),im.width-w); y=min(max(cy*im.height-h_/2,0),im.height-h_); return im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h_))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def mist(im,t,top,amt,col='foam'):
    n=noise(XX*4+260*t+3000,YY*9+3000,8); a=np.clip((n-.36)/.35,0,1)*np.clip((YY/H-top)/(1-top),0,1)*amt; im.paste(heat.BLUE[col],(0,0),Image.fromarray((a*255).astype('uint8'))); return im
DR=rng.random((230,4))
def rain(im,t,k=.30):
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for a,b,c,e in DR:
        y=((b+t*(1.5+c))%1.15)*H*1.1-90; x=a*(W+200)-100-(y*.10); L_=40+55*c; d.line([(x,y),(x-L_*.10,y+L_)],fill=int(255*k*(.5+.5*e)),width=2)
    im.paste(heat.BLUE['foam'],(0,0),m); return im
def lab(im,s,sub,a,size=84):
    if a>0: shade(im,a); text(im,96,84,s,size,a); 
    if sub and a>0: text(im,100,84+size*1.18,sub,38,a,b=500)
# ten different people
@lru_cache(None)
def crew():
    def seg(n,pick):
        m=Image.open(n).convert('L'); m=m.resize((m.width*2,m.height*2),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.4)).point(lambda v:max(0,min(255,(150-v)*5))); a=np.asarray(m)>127
        g=np.flatnonzero(a.mean(1)>.85); gy=int(g[0])-3 if len(g) else a.shape[0]; m=m.crop((0,0,m.width,gy)); a=a[:gy]; e=np.flatnonzero(np.diff(np.r_[0,a.any(0).astype(int),0])); s=[(x,y) for x,y in zip(e[::2],e[1::2]) if y-x>70]; print(n,gy,s)
        o=[]
        for i in pick: q=m.crop((s[i][0]-4,0,s[i][1]+4,gy)); o.append(q.crop(q.getbbox()))
        return o
    A=seg('p4/line1.jpg',(0,2,3)); Bq=seg('p4/line2.jpg',(0,1,2,3,4)); old=scene.people()
    sa=430/A[0].height; sb=430/Bq[1].height
    P=[(A[0],sa),(Bq[4],sb*.98),(A[1],sa),old[3],(A[2],sa),(Bq[1],sb),(Bq[0],sb),(Bq[2],sb),old[8],(Bq[3],sb)]
    return [q.resize((round(q.width*s),round(q.height*s)),Image.LANCZOS) for q,s in P]
def board4(t):
    bg=scene.backs(0).filter(ImageFilter.GaussianBlur(5)); im=Image.blend(bg,Image.new('RGB',(W,H),heat.BLUE['dark']),.5); gy=850
    k=ease((t-1.55)/.6); P=crew(); wid=[p.width for p in P]
    def row(ws,x0,x1): g=(x1-x0-sum(ws))/(len(ws)-1) if len(ws)>1 else 0; o=[];x=x0
    # even gaps whatever the poses
    def place(ws,x0,x1):
        g=(x1-x0-sum(ws))/(len(ws)-1); o=[]; x=x0
        for w in ws: o.append(x+w/2); x+=w+g
        return o
    allx=place(wid,110,W-110); two=place(wid[:5],70,860)+place(wid[5:],1040,W-70)
    ImageDraw.Draw(im).rectangle([0,gy,W,H],fill=heat.BLUE['ink'])
    for i,m in enumerate(P):
        x=allx[i]+(two[i]-allx[i])*k; full=Image.new('L',(W,H),0); full.paste(m,(round(x-m.width/2),gy+3-m.height)); on=ease((t+.25-.04*i)/.25)
        g=ImageChops.offset(full.filter(ImageFilter.GaussianBlur(16)),-9,-4).point(lambda v:int(v*.55*on)); im.paste(GLOW,(0,0),g)
        rim=ImageChops.subtract(full,ImageChops.offset(full,6,4)); im.paste(heat.mix(BLUE_INK,heat.PLUM['dark'],k if i<5 else 0),(0,0),full); im.paste(GLOW,(0,0),rim.point(lambda v:int(v*on)))
    ImageDraw.Draw(im).rectangle([0,gy,W,H],fill=heat.BLUE['ink'])
    text(im,W/2,915,'10 WENT IN',84,ease((t+.1)/.25)*(1-ease((t-1.35)/.2)),anchor='ma'); a=ease((t-1.75)/.3); text(im,465,905,'5 GOT OUT',72,a,anchor='ma'); b=ease((t-2.4)/.3); text(im,1445,905,'5 STILL MISSING',72,b,anchor='ma'); text(im,1445,990,'March 1994',34,b,b=500,anchor='ma')
    return im
def chart4(t): return scene.chart4(t)
def charty(t):
    keep=scene.text; scene.text=lambda *a,**k:None
    try: im=chart(t*1.05+.2)
    finally: scene.text=keep
    lab(im,'BORNEO','February 1994',ease((t-.2)/.3)); return im
def lip(t):
    im=push('lip2',(.46,.50,1.02),(.40,.50,1.15),ease(t/3.4)*.4+t/3.4*.6); mist(im,t,.55,.35); return im
GOR=5900
def mount(t,dur=8.3):
    u=ease(t/dur)*.6+t/dur*.4; a=np.array([-2300,8600,4700.]); b=np.array([-500,8300,4500.]); c=Cam(a+(b-a)*u,np.array([-150,300,2700-90*u]),46); im,dep=land4(c,t+20)
    K=int(.60*len(WAY)); I0=int((WZ-22).argmax()); n=I0+(K-I0)*ease((t-.7)/3.0)
    if t>.6:
        l=route(im,c,dep,n/len(WAY),dash=(100000,1),width=15); 
        if l: ember(im,*l,15,ease((t-.6)/.3))
    lab(im,'MOUNT KINABALU','route approximate',ease((t-.3)/.4),66)
    if t>4.2:
        x,y,d=c.proj(WAY[K,0],WAY[K,1],WZ[K]-22); m=c.f/d; hh=1250/3.281*m; X=1330; got=4*ease((t-4.3)/1.8); s=Image.new('L',(W*2,H*2),0)
        for i in range(4):
            f=min(1,max(0,got-i))
            if f>0:
                o=Image.new('L',(W*2,H*2),0); base=y-i*hh; scene_tower(ImageDraw.Draw(o),X*2,base*2,hh*.5*2,(hh-6)*2,255); o.paste(0,(0,0,W*2,max(0,int((base-f*hh)*2)))); s=ImageChops.lighter(s,o)
        s=s.resize((W,H),Image.LANCZOS); im.paste(BLUE_INK,(0,0),s.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*.8))); im.paste(CREAM,(0,0),s)
        g=ease((t-5.4)/.4); text(im,X+95,y-hh*2.7,'OVER 4',72,g); text(im,X+95,y-hh*2.7+84,'EMPIRE STATE',46,g); text(im,X+95,y-hh*2.7+138,'BUILDINGS',46,g)
    return im
def scene_tower(d,x,y,w,hh,fill):
    for a,b,c in ((1,0,.24),(.78,.24,.62),(.52,.62,.88),(.30,.88,1)): d.rectangle([x-w*a/2,y-hh*c,x+w*a/2,y-hh*b+1],fill=fill)
def down(t):
    im=push('down',(.5,.42,1.0),(.5,.62,1.5),(t/2.6)); mist(im,t+5,.45,.4); return im
def falls(t):
    im=push('C2',(.56,.50,1.10),(.54,.50,1.24),t/4.3); mist(im,t+9,.62,.30); return im
def rest(t):
    im=push('shelter',(.5,.60,1.02),(.5,.74,1.45),ease(t/4.6)*.3+t/4.6*.7)
    u=ease(t/4.6)*.3+t/4.6*.7; z=1.02+.43*u; cy=.60+.14*u; w=2880/z; h_=w*H/W; ph=plate('shelter').height; y0=min(max(cy*ph-h_/2,0),ph-h_); X=W/2; Y=(.82*ph-y0)/h_*H
    g=np.exp(-(((XX-X)/(330*z))**2+((YY-Y)/(120*z))**2))*(.27+.04*math.sin(t*3)); im.paste(GLOW,(0,0),Image.fromarray((g*255).astype('uint8'))); rain(im,t)
    f=ease((t-.3)/.4); lab(im,'NO RADIO',None,f); return im
def stones(t): return push('A',(.5,.52,1.02),(.60,.58,1.18),ease(t/4.6)*.5+t/4.6*.5)
SH=[(0,3.75,board4),(3.5,6.4,charty),(6.1,8.9,lip),(8.6,17.0,mount),(16.7,19.1,down),(18.8,23.2,falls),(22.9,28.2,rest),(27.9,T,stones)]
def fr4(n):
    t=n/FPS; o=None
    for a,b,f in SH:
        if a<=t<b or (b==T and t>=a): i=f(t-a); o=i if o is None else Image.blend(o,i,ease((t-a)/.25))
    return o
if __name__=='__main__':
    k,m=int(sys.argv[1]),int(sys.argv[2])
    if m==0:
        for t in (.9,3.2,5.0,7.6,11.5,15.8,18.2,21,25.5,30.5)[k::4]: fr4(int(t*FPS)).save(f'v4_{t:04.1f}.png')
    else:
        import os; os.makedirs('fr4',exist_ok=True)
        for n in range(k,int(T*FPS),m): fr4(n).save(f'fr4/{n:04d}.jpg',quality=95)
