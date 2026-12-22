"""Day-tally house style, version 3 (ep07 cold open). Not used by the publisher.
Run audio.py first (it builds use/*.wav, not in git) and have cache/maps (make maps).
usage: ledger.py wide|tall out.mp4 [still t ...]   |   ledger.py thumb out.jpg"""
import sys, json, math, random, subprocess, os, numpy as np
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.environ.get('ENGINE',str(Path(__file__).resolve().parents[2])); A=str(Path(__file__).resolve().parent)+'/use/'
mode,out=sys.argv[1:3]; TALL=mode=='tall'; W,H=(1080,1920) if TALL else (1920,1080); FPS=30
CREAM=(244,234,210); GOLD=(255,196,64); INK=(38,31,27)
# audio pieces of the finished episode, in play order. The Short opens on the safety line.
AUD=[(12.62,17.50),(.42,12.50),(17.50,28.60)] if TALL else [(0,30.76)]
DUR=sum(b-a for a,b in AUD)
def src(t):
    for a,b in AUD:
        if t<b-a: return a+t
        t-=b-a
    return AUD[-1][1]-1e-3
clamp=lambda x:min(max(x,0),1); e=lambda x:(lambda c:c*c*(3-2*c))(clamp(x)); ramp=lambda t,a,b:e((t-a)/(b-a))
FC={}
def font(n,s,w=700):
    if (n,s,w) not in FC:
        f=ImageFont.truetype(f'{R}/daystorescue/fonts/{n}-Variable.ttf',s); ax=f.get_variation_axes()
        f.set_variation_by_axes([min(max(w if a['maximum']>=400 and a['minimum']>=100 else a['default'],a['minimum']),a['maximum']) for a in ax]); FC[n,s,w]=f
    return FC[n,s,w]
def noise(w,h,c,seed=7):
    n=np.random.default_rng(seed).random((h//c+3,w//c+3)); return np.asarray(Image.fromarray((n*255).astype('uint8')).resize((w,h),Image.BICUBIC),np.float32)/255
def dist(a,b):
    p,q=math.radians(a[0]),math.radians(b[0]); return 3958.8*math.acos(math.sin(p)*math.sin(q)+math.cos(p)*math.cos(q)*math.cos(math.radians(a[1]-b[1])))
PAP,HIL,SD,WRECK=(-17.53,-149.57),(19.73,-155.09),(32.72,-117.16),(14.0,-133.0)
def chart(prog):
    global CB
    k=1.12; w,h=int(W*k),int(H*k); span=58 if TALL else 122; lon0=-137-span/2-(0 if TALL else 4); latc=-2 if TALL else 3; sc=w/span
    my=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2))); P=lambda p:((p[1]-lon0)*sc,h*(.47 if TALL else .52)-(my(p[0])-my(latc))*sc)
    if 'CB' not in globals():
        pp=Image.open(A+'paper.jpg').convert('RGB'); a,b=pp.size; pp=pp.crop((int(a*.04),int(b*.08),int(a*.96),int(b*.92)))
        pp=np.asarray((pp.rotate(90,expand=True) if TALL else pp).resize((w,h),Image.LANCZOS),np.float32)/255
        m=Image.new('L',(w,h),0); ink=Image.new('L',(w,h),0); dm,di=ImageDraw.Draw(m),ImageDraw.Draw(ink)
        for f in json.load(open(R+'/cache/maps/ne_50m_land.geojson'))['features']:
            g=f['geometry']
            for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
                q=[P((max(min(b,75),-70),a)) for a,b in p[0]]
                if max(x for x,_ in q)<0 or min(x for x,_ in q)>w: continue
                dm.polygon(q,fill=255); di.line(q+[q[0]],fill=255,width=4)
        for lo in range(-200,-70,10): di.line([(P((0,lo))[0],0),(P((0,lo))[0],h)],fill=46,width=2)
        for la in range(-60,70,10): di.line([(0,P((la,0))[1]),(w,P((la,0))[1])],fill=46,width=2)
        L=np.asarray(m,np.float32)/255; near=np.asarray(m.filter(ImageFilter.GaussianBlur(26)),np.float32)/255
        v=.55*noise(w,h,330,3)+.30*noise(w,h,120,4)+.15*noise(w,h,38,5); gr=noise(w,h,3,6); vv=np.abs(((v*5)%1)-.5)*2
        d=(.62+.62*v+.10*(vv>.93)*0+.12*gr+.55*np.clip(near*2,0,1)*(1-L))[...,None]
        sea=pp*np.exp(-d*np.array([1.02,.62,.40],np.float32)); land=pp*np.exp(-(.35+.5*v[...,None]+.1*gr[...,None])*np.array([.35,.55,.95],np.float32))
        o=sea*(1-L[...,None])+land*L[...,None]; I=(np.asarray(ink,np.float32)/255)[...,None]*.9; CB=o*(1-I)+np.array(INK,np.float32)/255*I
    im=Image.fromarray((CB*255).clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); F=font('Caveat',72,700); hal=(24,40,54)
    def dash(a,b,col,wd,u,n):
        a,b=P(a),P(b); q=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
        for j in range(0,int(n*u)-1,2): d.line([q[j],q[j+1]],fill=col,width=wd)
    dash(PAP,WRECK,(214,218,214),6,1,31); dash(WRECK,HIL,CREAM,12,prog,31)
    for p,l,dx,dy in ((PAP,'Tahiti',26,-40),(HIL,'Hawaii',-40,-112),(SD,'San Diego',-262,-20)):
        x,y=P(p); d.ellipse([x-13,y-13,x+13,y+13],fill=CREAM,outline=INK,width=3); d.text((x+dx,y+dy),l,font=F,fill=CREAM,stroke_width=4,stroke_fill=hal)
    x,y=P(WRECK); d.ellipse([x-34,y-34,x+34,y+34],outline=(222,74,52),width=10); d.text((x+50,y-40),'about here',font=F,fill=CREAM,stroke_width=4,stroke_fill=hal)
    return im
IM={}
def pic(n):
    if n not in IM:
        im=Image.open(A+n+'.jpg').convert('RGB'); c=.055 if 'reach' in n else .035; w,h=im.size; im=im.crop((int(w*c),int(h*c),int(w*(1-c)),int(h*(1-c))))
        r=max(W*1.12/im.width,H*1.12/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
        a=np.asarray(im,np.float32)/255; g=a.mean(2,keepdims=True); a=clip(a*1.0+(a-g)*.06); IM[n]=Image.fromarray((np.power(a,1.04)*255).astype('uint8'))
    return IM[n]
clip=lambda a:np.clip(a,0,1)
def view(im,z,cx,cy):  # z = zoom over the fitted frame; centre in 0..1
    s=min(im.width/W,im.height/H)/z; w,h=W*s,H*s; x=min(max(cx*im.width-w/2,0),im.width-w); y=min(max(cy*im.height-h/2,0),im.height-h)
    return im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
# (start in source time, picture, zoom from, zoom to, cx, cy from, cy to)
if TALL:
    SC=[(.42,'t_cabin',1.0,1.10,.5,.40,.45),(2.72,'t_cabin',1.40,1.28,.5,.36,.40),(5.20,'t_stumps',1.35,1.42,.55,.42,.40),(6.42,'t_stumps',1.42,1.46,.85,.70,.70),(7.64,'t_stumps',1.0,1.07,.5,.5,.5),
        (9.22,'t_calling',1.0,1.08,.5,.5,.45),(11.36,'t_calling',1.35,1.44,.5,.42,.40),(12.62,'t_tether',1.45,1.12,.62,.12,.75),(14.95,'t_reach',1.0,1.16,.62,.45,.42),(17.50,'chart',1.0,1.10,.55,.45,.36),
        (21.05,'t_sail',1.0,1.09,.5,.5,.45),(22.58,'t_adrift',1.75,1.0,.5,.47,.5)]
else:
    SC=[(0,'w_cabin',1.0,1.09,.5,.5,.52),(2.72,'w_cabin',1.40,1.28,.5,.58,.55),(5.20,'w_stumps',1.35,1.42,.42,.35,.35),(6.42,'w_stumps',1.42,1.46,.72,.62,.62),(7.64,'w_stumps',1.0,1.06,.5,.5,.5),
        (9.22,'w_calling',1.0,1.07,.5,.5,.48),(11.36,'w_calling',1.35,1.44,.5,.42,.40),(12.70,'w_tether',1.5,1.42,.72,.25,.48),(14.95,'w_reach',1.0,1.10,.5,.5,.5),(16.55,'w_sea',1.0,1.05,.5,.5,.5),(17.50,'chart',1.0,1.10,.5,.5,.46),
        (21.05,'w_sail',1.0,1.08,.5,.5,.45),(22.58,'w_adrift',1.6,1.0,.5,.48,.5),(24.66,'page',1,1,.5,.5,.5),(27.80,'w_marina',1.0,1.09,.5,.5,.45)]
CH={}
def scene(i,t):
    s,n,z0,z1,cx,c0,c1=SC[i]; end=SC[i+1][0] if i+1<len(SC) else 28.6 if TALL else 30.76
    if TALL and n=='t_calling' and s>11: end=12.5
    u=clamp((t-s)/(end-s)); v=1-(1-u)**1.6
    if n=='page': return page(t-s)
    if n=='chart':
        p=round(ramp(t,18.5,20.4)*30)/30
        if p not in CH: CH.clear(); CH[p]=chart(p)
        im=CH[p]
    else: im=pic(n)
    return view(im,z0+(z1-z0)*v,cx,c0+(c1-c0)*v)
# --- the mark: one scratched stroke per day
def scratch(d,p,q,w,col,seed,u=1):
    r=random.Random(seed); n=9; L=math.hypot(q[0]-p[0],q[1]-p[1]) or 1; nx,ny=-(q[1]-p[1])/L,(q[0]-p[0])/L; a=[];b=[]; bow=r.uniform(-.03,.03)*L
    for i in range(n+1):
        k=i/n*u; x=p[0]+(q[0]-p[0])*k+nx*bow*math.sin(math.pi*k); y=p[1]+(q[1]-p[1])*k+ny*bow*math.sin(math.pi*k)
        t=w*(.30+.70*math.sin(math.pi*min(.94,.16+.80*i/n)))*r.uniform(.72,1.16)/2; a.append((x+nx*t,y+ny*t)); b.append((x-nx*t,y-ny*t))
    q=a+b[::-1]; x0=int(min(x for x,_ in q))-2; y0=int(min(y for _,y in q))-2; x1=int(max(x for x,_ in q))+3; y1=int(max(y for _,y in q))+3; S4=4
    m=Image.new('L',((x1-x0)*S4,(y1-y0)*S4),0); ImageDraw.Draw(m).polygon([((x-x0)*S4,(y-y0)*S4) for x,y in q],fill=255); d.bitmap((x0,y0),m.resize((x1-x0,y1-y0),Image.LANCZOS),fill=col)
def tally(d,x0,y0,n,s,per,col,seed=3):  # s = stroke height
    r=random.Random(seed); gw=s*1.24; gh=s*1.34
    for k in range(math.ceil(n)):
        g,j=divmod(k,5); u=min(1,n-k); ox=x0+g%per*gw; oy=y0+g//per*gh; a,b,c,f=[r.uniform(-.05,.05)*s for _ in range(4)]
        if j<4: scratch(d,(ox+j*s*.22+a,oy+b),(ox+j*s*.22+c,oy+s+f),s*.105,col,k+seed,u)
        else: scratch(d,(ox-s*.16,oy+s*.80+a),(ox+s*.84,oy+s*.20+b),s*.105,col,k+seed,u)
WN=None
def shade(img,box,a,ragged=False):
    global WN
    if WN is None: WN=.6*noise(W//4,H//4,44,11)+.4*noise(W//4,H//4,12,12)
    x0,y0,x1,y1=[v//4 for v in box]; g=Image.new('L',(W//4,H//4),0); ImageDraw.Draw(g).rectangle([x0,y0,x1,y1],fill=255); g=np.asarray(g.filter(ImageFilter.GaussianBlur(22 if ragged else 34)),np.float32)/255
    g=np.clip((g+.55*(WN-.5)-.30)/.09,0,1)*(.86+.14*WN) if ragged else g
    img.paste(Image.new('RGB',(W,H),(16,25,34)),(0,0),Image.fromarray((g*a*255).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC))
e2=lambda x:x*x*(3-2*x)
def page(t):  # the one paper moment: the wreck draws itself, then colour blooms from it
    global PG
    if 'PG' not in globals():
        p=Image.open(A+'paper.jpg').convert('RGB'); w,h=p.size; p=np.asarray(p.crop((int(w*.03),int(h*.06),int(w*.97),int(h*.94))).resize((W,H),Image.LANCZOS),np.float32)
        a=Image.open(A+'w_title.jpg').convert('RGB').crop((230,150,1180,684)).resize((W,H),Image.LANCZOS); g=a.convert('L')
        l=np.asarray(g.filter(ImageFilter.GaussianBlur(.8)),np.float32)-np.asarray(g.filter(ImageFilter.GaussianBlur(6)),np.float32)
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); f=np.hypot((xx-W*.52)/W,(yy-H*.62)/H*.8)+.26*noise(W,H,150)+.10*noise(W,H,46); f=(f-f.min())/(np.percentile(f,97)-f.min())
        c=np.asarray(a,np.float32); fade=clip((yy/H-.30)/.14)[...,None]; PG=(p,p*(1-fade)+(p*c/252)*fade,clip((-l-4)/14)*fade[...,0],f)
    p,c,l,f=PG; u=.04+.96*(1-(1-clamp(t/1.15))**1.7); L=(clip((u*1.25-f)/.05)*l)[...,None]; k=ramp(t,.5,2.0)*1.5-f; w=e2(clip(k/.34))[...,None]; rim=0
    o=p*(1-w)+c*w; o=o*(1-L*(1-w))+np.array(INK,np.float32)*L*(1-w); o*=1-rim; img=Image.fromarray(o.clip(0,255).astype('uint8')); d=ImageDraw.Draw(img)
    f1=font('Fraunces',112,800); x='Alone on a Broken Boat'; a=ramp(t,.35,.8)
    if a>0:
        y=Image.new('RGBA',(W,H),INK+(0,)); q=ImageDraw.Draw(y); q.text(((W-q.textlength(x,font=f1))/2,96),x,font=f1,fill=INK+(int(255*a),)); s=font('SpaceGrotesk',34,600); z='DAY COUNT FILES'; q.text(((W-q.textlength(z,font=s))/2,48),z,font=s,fill=INK+(int(200*a),)); img.paste(y,(0,0),y)
    d=ImageDraw.Draw(img); s=62; tally(d,(W-9*s*1.24+s*.3)/2,262,41*ramp(t,.7,1.7),s,9,INK); return img
caps=[]
for bl in open(R+'/out/ep07-oldham.srt').read().strip().split('\n\n'):
    l=bl.split('\n'); f=lambda s:sum(float(a.replace(',','.'))*b for a,b in zip(s.split(':'),(3600,60,1))); a,b=[f(z) for z in l[1].split(' --> ')]; caps.append([a,b,' '.join(l[2:])])
# captions follow the sense of the line, not a word count
CAP=[(.60,1.5,'A woman wakes'),(1.5,2.72,'in a half-flooded cabin'),(2.72,4.8,'in the middle of the Pacific.'),(5.33,6.46,'The masts are gone.'),(6.46,7.70,"The engine won't run."),(7.70,8.95,'The radio is dead.'),(9.37,10.4,'She climbs on deck'),(10.4,11.41,'and calls a name,'),(11.41,12.4,'over and over.'),
     (12.62,15.0,'His safety line is still clipped to the boat.'),(15.0,17.4,"He isn't on the other end of it."),(17.77,18.9,'Hawaii is'),(21.2,22.58,'She will sail there alone.'),(22.6,24.6,'It will take 41 days.'),(24.72,26.0,'This is the true story'),(26.0,28.6,'behind the film Adrift.')]
def text(d,xy,s,f,col=CREAM,sw=0): d.text(xy,s,font=f,fill=col,stroke_width=sw,stroke_fill=(12,16,22))
def frame(T):
    t=src(T); i=max(k for k,s in enumerate(SC) if t>=s[0]-1e-6); img=scene(i,t); n=SC[i][1]
    if n=='page': return img
    img=img.convert('RGB'); c=ramp(t,22.75,24.0) if t>21 else 0; cnt=2+39*c; day=round(cnt); climax=t>=22.58 and n.endswith('adrift')
    if n=='w_marina':
        shade(img,(0,H-190,900,H),.8*ramp(t,28.0,28.4)); d=ImageDraw.Draw(img); a=ramp(t,28.0,28.4)
        if a>.5: text(d,(96,H-190),'Tami Oldham, 23',font('Fraunces',74,800)); text(d,(98,H-100),'From San Diego',font('SpaceGrotesk',36,600))
        return img
    X,Y=(64,150) if TALL else (84,64)
    if climax:
        shade(img,(0,0,W,int(H*.62)) if TALL else (0,0,int(W*.44),H),.22 if TALL else .62); d=ImageDraw.Draw(img); col=GOLD if day==41 else CREAM
        fs=330 if TALL else 340; f=font('Fraunces',fs,800); text(d,(X+4,Y-10),'DAY',font('Fraunces',84,800)); text(d,(X-8,Y+20),str(day),f,col)
        s=118 if TALL else 116; tally(d,X+22,Y+470 if TALL else Y+490,cnt,s,6 if TALL else 5,CREAM)
    elif not n.endswith('sail'):  # the jury rig came days later, so no day is shown over it
        _=n=='chart' or shade(img,(0,70,470,300) if TALL else (0,0,450,190),.80,True); d=ImageDraw.Draw(img); text(d,(X,Y),'DAY',font('Fraunces',58,800)); q=d.textlength('DAY',font=font('Fraunces',58,800)); text(d,(X+q+20,Y-44),'2',font('Fraunces',128,800)); tally(d,X+q+136,Y-10,2,92,1,CREAM); text(d,(X+2,Y+86),'OCTOBER 1983',font('SpaceGrotesk',30 if TALL else 26,700))
        LOSS=[(5.42,'MASTS'),(6.55,'ENGINE'),(7.80,'RADIO')]
        if 5.33<=t<9.22:
            f=font('Fraunces',104 if TALL else 96,800); x0,y0,dy=(X,340,128) if TALL else (X,250,122); shade(img,(0,y0,500,y0+dy*3),.72,True); d=ImageDraw.Draw(img)
            for k,(a,w) in enumerate(LOSS):
                if t<a-.08: continue
                text(d,(x0,y0+k*dy),w,f); L=d.textlength(w,font=f); u=ramp(t,a+.22,a+.42)
                if u>0: scratch(d,(x0-22,y0+k*dy+dy*.66),(x0+L+26,y0+k*dy+dy*.44),17,(222,74,52),k+40,u)
        if n=='chart' and t>18.75:
            f=font('Fraunces',84 if TALL else 78,800); a=('ABOUT 1,500 MILES','TO HAWAII'); y=(1420 if TALL else 730); x=64 if TALL else 1010
            for k,w in enumerate(a): text(d,(x,y+k*92),w,f,sw=7)
    if (not TALL and t<6) or (TALL and T<6):
        f=font('InterTight',38 if TALL else 30,600); z='Dramatized illustrations'; text(d,(64,1190) if TALL else (W-d.textlength(z,font=f)-48,H-64),z,f,sw=3)
    if TALL and climax and t>25.6:
        a=ramp(t,25.6,26.0); shade(img,(0,1010,900,1150),.8*a,True); d=ImageDraw.Draw(img)
        if a>.5: text(d,(X,1015),'FULL EPISODE',font('SpaceGrotesk',36,700),GOLD); text(d,(X,1058),'Alone on a Broken Boat',font('Fraunces',70,800))
    d=ImageDraw.Draw(img)
    if TALL:
        for a,b,x in CAP:
            if a<=t<b and not (n=='chart' and t>18.75):
                f=font('InterTight',78,800); ws=x.split(); ls=[x]
                if d.textlength(x,font=f)>850: m=min(range(1,len(ws)),key=lambda m:abs(d.textlength(' '.join(ws[:m]),font=f)-d.textlength(' '.join(ws[m:]),font=f))); ls=[' '.join(ws[:m]),' '.join(ws[m:])]
                for k,w in enumerate(ls): text(d,(64+(870-d.textlength(w,font=f))/2,1290+k*92),w,f,(255,255,255),8)
    return img
RING=(1562,686)
def thumb():
    im=view(pic('w_flag'),1.12,.50,.35); shade(im,(int(W*.50),0,W,int(H*.40)),.55); d=ImageDraw.Draw(im); f=font('Fraunces',232,850)
    for k,x in enumerate(('NOBODY','SAW HER')): text(d,(W-60-d.textlength(x,font=f),30+k*222),x,f,CREAM if k==0 else GOLD,8)
    if RING: r=random.Random(5); q=[(RING[0]+(118+r.uniform(-1,1)+i*.10)*math.cos(i*.13-.6),RING[1]+(70+r.uniform(-1,1)+i*.08)*math.sin(i*.13-.6)) for i in range(53)]; d.line(q,fill=(222,74,52),width=13,joint='curve')
    return im.resize((1280,720),Image.LANCZOS)
def seg(a):
    j,f0,f1=a; o=f'{out}.{j}.mkv'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-crf','19',o],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; return o
if __name__=='__main__':
    if mode=='thumb': thumb().save(out,quality=92); sys.exit()
    if len(sys.argv)>3:
        for s in sys.argv[3:]: frame(float(s)).save(f'{out}_{float(s):05.2f}.jpg',quality=88)
        sys.exit()
    print('wreck to Hawaii',round(dist(WRECK,HIL)),'to Cabo',round(dist(WRECK,(22.9,-109.9))),'to Marquesas',round(dist(WRECK,(-8.9,-140.1))),'miles')
    N=int(DUR*FPS); c=[N*j//4 for j in range(5)]
    with Pool(4) as p: fs=p.map(seg,[(j,c[j],c[j+1]) for j in range(4)],chunksize=1)
    open(out+'.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',out+'.txt','-i',A+mode+'.wav','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',out],check=True)
    for f in fs+[out+'.txt']: os.remove(f)
