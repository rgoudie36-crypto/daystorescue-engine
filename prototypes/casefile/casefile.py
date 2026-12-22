"""Case-file house style prototype (ep07 cold open); not used by the publisher.
Needs out/ep07-oldham.mp4 and .srt (render the episode) and cache/maps (make maps).
usage: casefile.py wide|tall out.mp4 [still t ...]"""
from pathlib import Path
import sys, json, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=str(Path(__file__).resolve().parents[2]); S=R+'/prototypes/casefile/art/'
mode,out=sys.argv[1:3]; TALL=mode=='tall'; stills=[float(x) for x in sys.argv[3:]]
W,H=(1080,1920) if TALL else (1920,1080); FPS=30
T0,T1=(5.28,27.45) if TALL else (0.0,27.45)
rng=np.random.default_rng(7); random.seed(7)
def font(n,s,w=700):
    f=ImageFont.truetype(f'{R}/daystorescue/fonts/{n}-Variable.ttf',s)
    ax=f.get_variation_axes(); f.set_variation_by_axes([min(max(w if a['maximum']>=400 and a['minimum']>=100 else a['default'],a['minimum']),a['maximum']) for a in ax]); return f
INK=(44,35,28); GOLD=(178,128,26); RED=(146,40,30)
e=lambda x: (lambda c:c*c*(3-2*c))(min(max(x,0),1)); ramp=lambda t,a,b:e((t-a)/(b-a))
def noise(w,h,c):
    n=rng.random((h//c+2,w//c+2)); return np.asarray(Image.fromarray((n*255).astype('uint8')).resize((w,h),Image.BICUBIC),dtype=np.float32)/255
paper=np.array([228,213,182],np.float32)*(1-.05*noise(W,H,160)[...,None]-.05*noise(W,H,5)[...,None])
yy,xx=np.mgrid[0:H,0:W]; v=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2; paper*=(1-.22*np.clip(v-.5,0,1))[...,None].astype(np.float32)
# picture box
IX,IY,IW,IH=(40,480,1000,900) if TALL else (400,130,1450,816)
M=1.08; BW,BH=int(IW*M),int(IH*M)
def cover(im,fx=.5):
    r=max(BW/im.width,BH/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    x=int((im.width-BW)*fx); y=(im.height-BH)//2; return im.crop((x,y,x+BW,y+BH))
def art(name,fx=.5,gold=False):
    im=Image.open(S+name+'.jpg').convert('RGB'); w,h=im.size; im=cover(im.crop((int(w*.02),int(h*.03),int(w*.98),int(h*.97))),fx)
    a=np.asarray(im,np.float32); g=a.mean(2,keepdims=True); t=g/255
    m=g*np.array([1.05,.985,.88])*t+g*np.array([.87,.95,1.02])*(1-t); base=m*.5+a*.5
    if gold:  # gold only where the art is really lit, feathered; rows near the horizon
        r,gg,b=a[...,0],a[...,1],a[...,2]; k=np.clip((r-b-45)/50,0,1)*np.clip((r-130)/60,0,1)
        k=np.asarray(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)),np.float32)[...,None]/255
        base=base*(1-k)+np.clip(g*np.array([1.32,1.06,.5]),0,255)*k
    gr=Image.fromarray(g[...,0].astype('uint8')); d=np.asarray(gr.filter(ImageFilter.GaussianBlur(.8)),np.float32)-np.asarray(gr.filter(ImageFilter.GaussianBlur(5)),np.float32)
    return base.astype(np.float32),np.clip((-d-5)/16,0,1)
# real map: Natural Earth coastline, ink on paper
def mapart(prog):
    k=2; im=Image.new('RGB',(BW*k,BH*k),(231,219,192)); d=ImageDraw.Draw(im)
    half=36 if TALL else 55; lon0,lon1,latc=(-137-half,-137+half,8); sc=BW*k/(lon1-lon0); my=lambda la: math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2)))
    P=lambda la,lo:((lo-lon0)*sc, BH*k/2-(my(la)-my(latc))*sc)
    for lo in range(-160,-105,10): d.line([(P(0,lo)[0],0),(P(0,lo)[0],BH*k)],fill=(206,190,158),width=2)
    for la in range(-40,60,10): d.line([(0,P(la,0)[1]),(BW*k,P(la,0)[1])],fill=(206,190,158),width=2)
    for f in json.load(open(R+'/cache/maps/ne_50m_land.geojson'))['features']:
        g=f['geometry']; ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in ps:
            q=[P(max(min(b,75),-70),a) for a,b in p[0]]
            if max(x for x,_ in q)<0 or min(x for x,_ in q)>BW*k: continue
            d.polygon(q,fill=(196,176,138)); d.line(q+[q[0]],fill=INK,width=5)
    def gc(a,b,n=80):
        f=lambda p:np.array([math.cos(math.radians(p[0]))*math.cos(math.radians(p[1])),math.cos(math.radians(p[0]))*math.sin(math.radians(p[1])),math.sin(math.radians(p[0]))])
        A,Bv=f(a),f(b); w=math.acos(A@Bv); o=[]
        for i in range(n+1):
            u=i/n; q=(math.sin((1-u)*w)*A+math.sin(u*w)*Bv)/math.sin(w); o.append((math.degrees(math.asin(q[2])),math.degrees(math.atan2(q[1],q[0]))))
        return o,w*3958.8
    pap,hil,sd=(-17.53,-149.57),(19.73,-155.09),(32.72,-117.16)
    r,_=gc(pap,sd); cand=[(abs(gc(p,hil)[1]-1500),i) for i,p in enumerate(r) if p[0]>5]; i=min(cand)[1]; wreck=r[i]
    def dash(pts,col,w,u):
        q=[P(*p) for p in pts]
        for j in range(0,int(len(q)*u)-1,2): d.line([q[j],q[j+1]],fill=col,width=w)
    dash(r[:i+1],INK,7,1); h,_=gc(wreck,hil); dash(h,RED,9,prog)
    F=lambda s:font('Caveat',s*k)
    for p,l,dx,dy in ((pap,'Papeete',14,-10),(hil,'Hilo, Hawaii',-95,-88),(sd,'San Diego',-175,-14)):
        x,y=P(*p); d.ellipse([x-13,y-13,x+13,y+13],fill=INK); d.text((x+dx*k,y+dy*k),l,font=F(42),fill=INK)
    x,y=P(*wreck); d.ellipse([x-46,y-46,x+46,y+46],outline=RED,width=8); d.text((x+34*k,y-6*k),'about here',font=F(44),fill=RED)
    return np.asarray(im.resize((BW,BH),Image.LANCZOS),np.float32)
C2='cabin2'; SAIL='helm'
# (start, image, focus x for the tall crop, draw seconds)
SC=[(0.15,art(C2),4.6),(3.5 if TALL else 5.0,art('stumps2',.12 if TALL else .5),.55),(9.1,art('calling',.35 if TALL else .5),.9),(12.6,art('tether',.5),.8),(15.05,art('sea'),.8),
    (17.6,None,.9),(21.0,art(SAIL,.5,True),1.0)]
if TALL: SC.append((24.7,(None,art('calling',.35)[1]),1.4))
field=.62*np.mgrid[0:BH,0:BW][1]/BW+.10*np.mgrid[0:BH,0:BW][0]/BH+.28*noise(BW,BH,34); field=(field-field.min())/np.ptp(field)
m=Image.new('L',(IW,IH),0); pts=[]
for a,b in (((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))):
    for i in range(120): u=i/120; pts.append((16+(IW-32)*(a[0]+(b[0]-a[0])*u)+random.uniform(-7,7),16+(IH-32)*(a[1]+(b[1]-a[1])*u)+random.uniform(-7,7)))
ImageDraw.Draw(m).polygon(pts,fill=255); mask=np.asarray(m.filter(ImageFilter.GaussianBlur(3)),np.float32)[...,None]/255
blank=np.full((BH,BW,3),(229,215,186),np.float32); ink=np.array(INK,np.float32); mc={}
def pic(i,t):
    if i<0: return blank
    s,a,dur=SC[i]; u=(t-s)/dur
    if a is None:
        p=round(ramp(t,18.3,20.4)*40)/40
        if p not in mc: mc.clear(); mc[p]=mapart(p)
        col,ln=mc[p],np.zeros((BH,BW),np.float32)
    else: col,ln=a
    if u>=1 and col is not None: return col
    under=blank if (i==0 or col is None) else pic(i-1,t)
    if col is None:
        w=np.clip((min(u*1.6,1)*1.2-field)/.15,0,1)[...,None]; o=under*(1-w)+blank*w; l=(np.clip((u*1.1-field)/.04,0,1)*ln)[...,None]; return o*(1-l)+ink*l
    w=np.clip(((max(u-(.42 if i==0 else .05),0)/(.58 if i==0 else .95))*1.2-field)/.18,0,1)[...,None]; o=under*(1-w)+col*w
    l=(np.clip((min(u*(1.7 if i==0 else 1.4),1)*1.06-field)/.035,0,1)*ln)[...,None]*(1-w); return o*(1-l)+ink*l
ST=[(5.36,'NO MASTS'),(6.50,'NO ENGINE'),(7.74,'NO RADIO')]
stf=font('SpaceGrotesk',46 if TALL else 42,700)
def stamp(img,x,y,txt,age,rot):
    if age<0: return
    b=stf.getbbox(txt); w,h=b[2]+44,b[3]+30; s=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(s); d.rectangle([3,3,w-4,h-4],outline=RED+(235,),width=6); d.text((22,10),txt,font=stf,fill=RED+(235,))
    z=1+.5*max(0,1-age/.12); s=s.resize((int(w*z),int(h*z))).rotate(rot,expand=True,resample=Image.BICUBIC); s.putalpha(s.getchannel('A').point(lambda p:int(p*min(1,age/.06+.3))))
    img.paste(s,(int(x-(s.width-w)/2),int(y-(s.height-h)/2)),s)
def tallies(d,x0,y0,n,dx,dy,h,per):
    r=random.Random(3)
    for k in range(math.ceil(n)):
        g,j=divmod(k,5); u=min(1,n-k); ox=x0+(g%per)*dx; oy=y0+(g//per)*dy; a=[r.uniform(-3,3) for _ in range(4)]
        if j<4: x=ox+j*13; d.line([(x+a[0],oy+a[1]),(x+a[0]+(a[2]-a[0])*u,oy+a[1]+h*u)],fill=INK,width=5)
        else: d.line([(ox-9,oy+h*.8),(ox-9+58*u,oy+h*.8-h*.6*u)],fill=INK,width=5)
caps=[]
for bl in open(R+'/out/ep07-oldham.srt').read().strip().split('\n\n'):
    l=bl.split('\n'); f=lambda s:sum(float(a.replace(',','.'))*b for a,b in zip(s.split(':'),(3600,60,1))); a,b=[f(z) for z in l[1].split(' --> ')]
    ws=' '.join(l[2:]).split(); ch=[ws[i:i+4] for i in range(0,len(ws),4)]
    if len(ch)>1 and len(ch[-1])==1: ch[-2:]=[ch[-2]+ch[-1]]
    tot=sum(len(' '.join(c)) for c in ch); t=a
    for c in ch: q=len(' '.join(c))/tot*(b-a); caps.append((t,t+q,' '.join(c))); t+=q
def frame(t):
    i=max([k for k,s in enumerate(SC) if t>=s[0]],default=-1); p=pic(i,t)
    s0=SC[max(i,0)][0]; z=1+.05*min((t-s0)/6,1) if i>=0 else 1
    big=Image.fromarray(p.clip(0,255).astype('uint8')); w,h=BW/z/1.02,BH/z/1.02
    sub=np.asarray(big.resize((IW,IH),Image.BICUBIC,box=((BW-w)/2,(BH-h)/2,(BW+w)/2,(BH+h)/2)),np.float32)
    pg=paper.copy(); pg[IY:IY+IH,IX:IX+IW]=pg[IY:IY+IH,IX:IX+IW]*(1-mask)+sub*mask
    img=Image.fromarray(pg.clip(0,255).astype('uint8')); d=ImageDraw.Draw(img)
    c=ramp(t,22.7,24.1); day=1+round(40*c); n=1+40*c; num=GOLD if day==41 else INK; hd='YACHT HAZANA  ·  OCTOBER 1983'
    hf=font('SpaceGrotesk',34,600)
    if TALL:
        d.text((60,120),'FILE 07',font=hf,fill=RED); d.text((215,120),hd,font=hf,fill=INK)
        d.text((56,290),'DAY',font=font('Fraunces',74,800),fill=INK); d.text((255,150),str(day),font=font('Fraunces',250,800),fill=num)
        tallies(d,610,245,n,84,92,64,5)
        for k,(a,x) in enumerate(ST):
            if t<9.2: stamp(img,(80,390,700)[k],515+(0,14,-4)[k],x,t-a,(-4,3,-3)[k])
        if 19.1<t<21.1: stamp(img,540,1180,'1,500 MILES TO LAND',t-19.1,-3)
        if t>24.9:
            f=font('Caveat',92); x='The full file is in the episode'; k=int(len(x)*ramp(t,25.0,26.0)); d.text((60,1410),x[:k],font=font('Caveat',84),fill=INK)
        else:
            for a,b,x in caps:
                if a<=t<b+.05:
                    f=font('InterTight',66,800); d.text(((W-d.textlength(x,font=f))/2,1430),x,font=f,fill=INK)
                    break
    else:
        k=ramp(t,.1,1.3); d.text((IX+16,58),('FILE 07  ·  '+hd)[:int(45*k)],font=hf,fill=INK)
        if t>1.2:
            f=ramp(t,1.2,1.8); lay=Image.new('RGBA',img.size,(0,0,0,0)); q=ImageDraw.Draw(lay); A=int(255*f)
            q.text((66,140),'DAY',font=font('Fraunces',64,800),fill=INK+(A,)); q.text((60,190),str(day),font=font('Fraunces',220,800),fill=num+(A,)); img.paste(lay,(0,0),lay); d=ImageDraw.Draw(img)
        if t>1.9: tallies(d,76,500,n*min(1,(t-1.9)/.3) if t<2.2 else n,92,96,64,3)
        for k,(a,x) in enumerate(ST):
            if t<9.2: stamp(img,(960,1220,1500)[k],(170,235,168)[k],x,t-a,(-5,3,-3)[k])
        if 19.1<t<21.1: stamp(img,1290,840,'1,500 MILES TO LAND',t-19.1,-4)
    return img
if stills:
    for s in stills: frame(s).save(f'{out}_{s}.jpg',quality=85)
    sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(T0),'-t',str(T1-T0),'-i',R+'/out/ep07-oldham.mp4','-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.05,afade=t=out:st={T1-T0-.4}:d=0.4','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
for f in range(int((T1-T0)*FPS)): p.stdin.write(frame(T0+f/FPS).tobytes())
p.stdin.close(); sys.exit(p.wait())
