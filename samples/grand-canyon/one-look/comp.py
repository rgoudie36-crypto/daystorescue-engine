"""Composite the "one light" test stills: one sky, one warm light, one real canyon rim. See LOOK.md.

Run from a folder holding A_rgb.png/A_a.npy and B_rgb.png/B_a.npy (3D layers) beside ../nps/hd/*.mp4.
Usage: python comp.py SHEET.jpg A B C C2 D E
"""
import subprocess,sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
W,H=720,1280; rng=np.random.default_rng(4)
NIGHT=np.array([16,30,72.]); HAZE=np.array([74,112,166.])
def grab(f,t,vf):
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.uint8)
def lum(a): return a@np.array([.3,.59,.11])
def blur(a,r): return np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)
def sky(h=H,shift=0):
    """Real dusk cloud texture over a clear blue, brightest at the horizon."""
    s=lum(grab('../nps/hd/sky.mp4',4,'crop=960:560:120:0,scale=1400:816,gblur=1.2').reshape(816,1400,3).astype(np.float32)/255)
    s=s[:, 200:200+W]; s=np.asarray(Image.fromarray((s*255).astype(np.uint8)).resize((W,h),Image.BICUBIC),np.float32)/255
    low=np.asarray(Image.fromarray((s*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(90)),np.float32)/255
    y=np.linspace(0,1,h)[:,None,None]; a=NIGHT+(HAZE-NIGHT)*y**1.6
    a=a*(1+1.5*np.clip(s-low,-.25,.3))[:,:,None]
    n=520; ys=(rng.random(n)**1.25*h*.93).astype(int); xs=rng.integers(1,W-1,n); st=np.zeros((h,W,3),np.float32)
    for yy,xx,v in zip(ys,xs,rng.random(n)**4): st[yy,xx]=60+330*v
    return np.clip(a+blur(st,.7)*1.5,0,255)
def soften(img,g=2.6):
    a=blur(img,.55); n=rng.normal(0,g,(H,W)); n=(np.asarray(Image.fromarray(np.clip(n*8+128,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)),np.float32)-128)/8*1.6
    return np.clip(a+n[:,:,None],0,255)
def over(bg,f,haze=0.):
    r=np.asarray(Image.open(f[:-4]+'_rgb.png').convert('RGB').resize((W,H),Image.LANCZOS),np.float32); al=np.asarray(Image.fromarray(np.load(f[:-4]+'_a.npy')).resize((W,H),Image.LANCZOS),np.float32)[:,:,None]/255; c=r*(1-haze)+bg*haze*al
    bloom=blur(np.clip(r-150,0,255)*[1.2,.9,.6],26)
    return bg*(1-al)+c+bloom*1.1
def fbm(h,w,r,cells,oct=5):
    o=np.zeros((h,w),np.float32); a=1.; tot=0
    for i in range(oct):
        gy,gx=max(2,int(cells[0]*2**i)),max(2,int(cells[1]*2**i)); g=(r.random((gy+3,gx+3))*255).astype(np.uint8)
        o+=a*np.asarray(Image.fromarray(g).resize((w,h),Image.BICUBIC),np.float32)/255; tot+=a; a*=.55
    return o/tot
RAMP=np.array([[0,0,0,0],[.12,70,8,0],[.3,190,40,4],[.5,250,104,14],[.72,255,170,46],[1,255,228,140]],np.float32)
def fire(img,name,t=0.,burn=1.,seed=5,gain=1.):
    """Color the 3D flame's heat: deep red edges, orange body, yellow heart. Smoke trails it, sparks ride the wind."""
    a=np.load(f'heat_{name}.npy').astype(np.float32); a=np.nan_to_num(a); a=np.asarray(Image.fromarray((255*np.clip(1-np.exp(-1.15*gain*a),0,1)).astype(np.uint8)).resize((W,H),Image.BICUBIC),np.float32)/255
    h=np.clip((a-.05)/.62,0,1)**1.25
    x0,y0,x1,y1=map(float,open(f'fire_{name}.txt').read().split()[:4]); r=np.random.default_rng(seed); d=np.array([x1-x0,y1-y0]); L=float(np.hypot(*d)*1.3); d/=np.hypot(*d); n=np.array([-d[1],d[0]]); Y,X=np.mgrid[0:H,0:W].astype(np.float32); u=((X-x0)*d[0]+(Y-y0)*d[1])/L
    k=np.interp(h,[0,.1,.3,.55,.8,1],[0,.25,.62,.85,1,1]); col=np.stack([np.interp(h,[0,.12,.35,.62,.85,1],c) for c in([60,170,238,255,255,255],[6,34,96,158,206,236],[4,8,18,48,104,176])],-1); k=k[:,:,None]
    body=np.asarray(Image.fromarray((np.clip(a*2.2,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(L/26)),np.float32)/255
    sx,sy=int(d[0]*L*.2),int(d[1]*L*.2); sm=np.roll(body,(sy,sx),(0,1)); sm=(sm*np.clip((u-.25)/.5,0,1)*np.clip((1.75-u)/.6,0,1)*.6)[:,:,None]
    out=img*(1-sm)+(np.array([26,27,40.])+np.array([92,36,10.])*np.clip(1.1-u,0,1)[:,:,None])*sm
    out=out*(1-k)+col*k
    sp=Image.new('RGB',(W,H)); dr=ImageDraw.Draw(sp)
    for _ in range(int(34*burn)):
        q=(r.random()+t*1.7)%1; g=q*1.35*L; j=r.normal(0,.03+.08*q)*L; x,y=x0+d[0]*g+n[0]*j,y0+d[1]*g+n[1]*j; l=r.uniform(3,11)*L/420; f=(1-q)**.7; dr.line((x,y,x+d[0]*l,y+d[1]*l),fill=(int(255*f),int(140*f),int(40*f)),width=1)
    glow=col*k
    return np.clip(out+blur(np.asarray(sp,np.float32),.6)*1.3+blur(glow,L/60)*.28+blur(glow,L/9)*.5,0,255)
def rim(t=2):
    a=grab('../nps/hd/08_042a6d87.mp4',t,'crop=ih*9/16:ih:(iw-ih*9/16)*.42:0,scale=720:1280').reshape(H,W,3).astype(np.float32)
    d=blur(a,2); rock=((d[:,:,0]-d[:,:,2])>4)|(lum(d)<95)
    top=np.array([next((y for y in range(20,H-12) if rock[y:y+12,x].all()),H) for x in range(W)],float)
    k=np.array([np.median(top[max(0,x-3):x+4]) for x in range(W)]); y=np.arange(H)[:,None]
    m=np.clip((y-k[None])/2+.5,0,1); return a,blur(np.repeat(m[:,:,None]*255,3,2),.8)/255,k
def town(hor,cx=W/2,glow=1.):
    """A small town seen low and far away: uneven clusters along a few roads, a warm haze over the middle."""
    L=np.zeros((H,W,3),np.float32); r=np.random.default_rng(23)
    def lamp(x,y,b):
        if 0<=x<W-1 and 0<=y<H-1: L[int(y),int(x)]+=np.array([255,r.uniform(135,190),r.uniform(48,110)])*b
    for c0,sp,n,dy in((cx-10,88,230,21),(cx-150,34,42,13),(cx+165,46,60,16),(cx+60,150,46,27)):
        for _ in range(n):
            row=abs(r.normal(0,1)); y=hor+7+dy*(.12+.42*row); x=c0+r.normal(0,sp)*(1+.25*row); lamp(x,y,r.lognormal(-1.1,.8)*(.55+.35*row))
    for x0,y0,x1,y1,n in((cx-10,hor+22,cx-300,hor+58,26),(cx+20,hor+24,cx+210,hor+82,24)):      # roads running out toward us
        for t in np.linspace(0,1,n): lamp(x0+(x1-x0)*t+r.normal(0,1.5),y0+(y1-y0)*t**1.5+r.normal(0,.8),r.uniform(.12,.5)*(1-.5*t))
    s=np.clip(L,0,1100); Y=np.arange(H)[:,None]; X=np.arange(W)[None]; dome=np.exp(-((X-cx)/190.)**2-((Y-hor-6)/np.where(Y<hor,62.,30.))**2)[:,:,None]*np.array([150,84,34.])
    return blur(s,.8)*3.2+blur(s,4)*4+dome*glow*.62
def nightrock(a,warmth=0,k=None):
    l=(lum(a)/255); l=np.clip((l-.36)*1.35+.36,0,1); h=np.arange(H)[:,None]/H; n=l[:,:,None]*np.array([52,82,138.])*1.0*(1.2-.5*h)[:,:,None]
    return n
def shot(kind):
    if kind=='A': return soften(fire(over(sky(),'A.png'),'A'))
    if kind=='B': return soften(fire(over(sky(),'B.png',.06),'B',seed=9))
    a,m,k=rim(); base=sky()
    if kind=='D':
        g=np.zeros((H,W,3),np.float32); x=int(W*.74); g[int(k[x])-6:int(k[x])+30,x-130:x+130]=[255,170,90]; bg=base+blur(blur(g,40),40)*1.5
        return soften(bg*(1-m)+nightrock(a)*m)
    if kind=='E':
        y=np.linspace(0,1,H)[:,None,None]; warm=a*np.array([1.13,.98,.84]); l=lum(a)[:,:,None]; warm=np.clip((warm-128)*1.22+122,0,255)
        s=a*.55+np.array([255,205,150])*.45*np.clip(y/.25,0,1)+a*.45*(1-np.clip(y/.25,0,1)); return soften(s*(1-m)+warm*m)
    hor=560; bg=base.copy(); land=np.array([20,32,62.]); Y=np.arange(H)[:,None]; r=np.random.default_rng(3); ridge=hor-6+np.convolve(np.cumsum(r.normal(0,.9,W+60)),np.ones(61)/61,'valid')*1.3; ridge-=ridge.mean()-hor+4
    q=np.clip((Y-ridge[None])/2,0,1)[:,:,None]; depth=np.clip((Y-hor)/420,0,1)[:,:,None]; ground=HAZE*.62*(1-depth)**3+land*(1-(1-depth)**3)
    tex=lum(a)[::-1]/255; ground=ground*(.86+.3*np.repeat(tex[:,:,None],3,2)*depth); bg=bg*(1-q)+ground*q+town(hor)
    dy={'C':610,'C2':425}[kind]; mm=np.roll(m,dy,0); mm[:dy]=0; rr=np.roll(nightrock(a),dy,0); return soften(bg*(1-mm)+rr*mm)
CAP=dict(A='BAIL OUT, NOW!',B='So three of us jumped.',C='I can see the lights.',C2="Where'd the lights go?",D='',E="I'm in the\nGrand Canyon.")
def caption(im,t):
    if not t: return im
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',58); sh=Image.new('L',im.size); ImageDraw.Draw(sh).multiline_text((W/2,1010),t,font=f,fill=255,anchor='mm',align='center',spacing=10)
    g=sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(215,int(v*1.9))); im=Image.composite(Image.new('RGB',im.size,(8,12,28)),im,g)
    ImageDraw.Draw(im).multiline_text((W/2,1010),t,font=f,fill=(255,190,92) if t.isupper() else (243,233,218),anchor='mm',align='center',spacing=10); return im
if __name__=='__main__':
    out=[]
    for k in sys.argv[2:]: im=caption(Image.fromarray(shot(k).astype(np.uint8)),CAP[k]); im.save(f'still_{k}.png'); out.append(im)
    s=Image.new('RGB',(W*3,H*((len(out)+2)//3)))
    for i,im in enumerate(out): s.paste(im,(W*(i%3),H*(i//3)))
    s.save(sys.argv[1],quality=90)
