import sys,re
src=open('v4.py').read().split("SH=[(0,3.75")[0]
src=src.replace("t>4.2:","t>1.7:").replace("(t-4.3)/1.8","(t-1.8)/1.4").replace("(t-5.4)/.4","(t-2.6)/.3").replace("t/8.3","t/dur").replace("ease((t-.7)/3.0)","ease((t-.1)/1.6)").replace("if t>.6:","if t>.1:").replace("ease((t-.6)/.3)","ease((t-.1)/.2)")
src=src.replace("'5 STILL MISSING'","'5 STILL INSIDE'").replace("text(im,1445,990,'March 1994',34,b,b=500,anchor='ma')","pass").replace("(t-2.4)/.3","(t-2.75)/.3")
src=src.replace("lit=np.array(B['sea2'],float)","lit=np.array(B['sea2'],float)*.34+tree*.66").replace("(n-.50)/.05","(n-.40)/.22")
src=src.replace("heat.mix(BLUE_INK,heat.PLUM['dark'],k if i<5 else 0)",'BLUE_INK')
exec(src)
from PIL import ImageEnhance
T=39.9; FPS=24
@lru_cache(None)
def art(n):
    g={'B2':.60,'L2':.62,'N3':.66,'B1':.80,'R1':.80,'R2':.60}[n]; im=Image.open(f'p6/{n}.jpg').convert('RGB'); im=im.crop((0,0,im.width-4,im.height-26 if n!='N3' else im.height-6))
    a=(np.asarray(im).astype(np.float32)/255)**g; im=Image.fromarray((a*255).astype('uint8')); im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.08)).enhance(1.08)
    return im.resize((2880,round(2880*im.height/im.width)),Image.LANCZOS)
@lru_cache(None)
def water(n):          # where the white water is, so only that moves
    a=np.asarray(art(n)).astype(np.float32); l=a.mean(-1); s=a.max(-1)-a.min(-1); m=np.clip((l-118)/45,0,1)*np.clip((78-s)/30,0,1); h,w=m.shape; y,x=np.mgrid[0:h,0:w]; x=x/w; y=y/h
    if n=='B2': m*=np.clip((y-.24)/.06,0,1); rock=(((x-.555)/.255)**2+((y-.64)/.335)**2)<1; m*=~rock
    if n=='L2': m*=np.clip((y-.08)/.04,0,1)*np.clip((x-.28)/.04,0,1)*np.clip((.74-x)/.04,0,1)
    if n=='B1': m*=np.clip((x-.43)/.05,0,1)*np.clip((y-.52)/.05,0,1)
    if n=='R1': m*=np.clip((x-.70)/.04,0,1)*np.clip((y-.34)/.05,0,1)
    if n=='R2': m*=np.clip((x-.52)/.02,0,1)*np.clip((.60-x)/.02,0,1)*np.clip((y-.08)/.04,0,1)*np.clip((.88-y)/.04,0,1)
    if n=='N3': m*=0
    return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32)/255
def flow(n,t,amp,per):
    m=water(n)
    if m.max()==0: return art(n)
    a=np.asarray(art(n)); h,w=m.shape; yy=np.arange(h)[:,None]; xx=np.arange(w)[None,:]; o=0
    for k in (0,.5):
        p=(t/per+k)%1; wt=1-abs(2*p-1); d=(m*amp*(p-.5)).astype(int); o=o+a[np.clip(yy-d,0,h-1),xx].astype(np.float32)*wt
    return Image.fromarray((a*(1-m[...,None])+o*m[...,None]).clip(0,255).astype('uint8'))
def cam(im,a,b,u):
    z=a[2]+(b[2]-a[2])*u; cx=a[0]+(b[0]-a[0])*u; cy=a[1]+(b[1]-a[1])*u; w=im.width/z; h_=w*H/W
    if h_>im.height: h_=im.height; w=h_*W/H
    x=min(max(cx*im.width-w/2,0),im.width-w); y=min(max(cy*im.height-h_/2,0),im.height-h_); return im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h_))
def sos(t): return mist(cam(flow('B2',t,46,1.1),(.52,.50,1.0),(.56,.60,1.42),ease(t/7.4)*.4+t/7.4*.6),t,.0,.10)
def two(t): return mist(cam(flow('L2',t,74,.8),(.50,.42,1.04),(.47,.60,1.34),t/2.9),t+4,.5,.30)
def close(t): return cam(flow('B2',t+3.4,46,1.1),(.50,.58,1.75),(.56,.56,1.95),t/3.7)
def wall(t): return mist(cam(flow('R2',t,60,.8),(.80,.60,2.2),(.78,.46,2.0),t/3.2),t+2,.5,.2)
def rope(t): return mist(cam(flow('R1',t,60,.9),(.48,.44,1.0),(.50,.58,1.28),t/4.3),t+6,.55,.3)
def alone(t):
    im=mist(cam(art('N3'),(.50,.50,1.0),(.56,.46,1.20),t/8.3),t+8,.35,.22); f=ease((t-.25)/.35); lab(im,'NO RADIO',None,f); return im
def hand(t): return cam(flow('B1',t,40,1.0),(.30,.52,1.75),(.27,.55,1.95),t/2.0)
def away(t): return mist(cam(flow('B2',t+3,46,1.1),(.55,.62,1.9),(.52,.50,1.0),ease(t/3.0)*.5+t/3.0*.5),t+3,.0,.10)
SH=[(0,3.45,sos),(3.4,7.2,close),(7.0,10.2,two),(10.0,13.2,wall),(13.0,15.6,charty),(15.4,19.7,rope),(19.5,24.3,lambda t:mount(t,4.8)),(24.1,27.4,lambda t:board4(t+1.0)),(27.2,35.5,alone),(35.3,37.1,hand),(36.9,T,away)]
def font6(s,b): return heat.font(s,b) if hasattr(heat,'font') else None
from PIL import ImageFont
def fnt(s,b): f=ImageFont.truetype('../../daystorescue/fonts/SpaceGrotesk-Variable.ttf',s); f.set_variation_by_axes([b]); return f
F1,F2=fnt(38,600),fnt(124,700)
def day(t):            # number, how visible
    if t<13.1: return 33,ease((t-.15)/.25)*(1-ease((t-12.85)/.2))
    if t<24.2: return 1+int(5*max(0,min(1,(t-15.8)/5.2))),ease((t-13.3)/.3)*(1-ease((t-23.95)/.2))
    if t<27.4: return 6,0
    return min(32,6+int(26*max(0,(t-27.8)/6.6)**1.2)),ease((t-27.5)/.3)*(1-ease((t-35.1)/.2))
def frame(n):
    t=n/FPS; o=None
    for a,b,f in SH:
        if a<=t<b: i=f(t-a); o=i if o is None else Image.blend(o,i,ease((t-a)/.2))
    k,a=day(t)
    if a>0:
        m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); d.text((W-90,66),'10-DAY TRIP',font=F1,fill=255,anchor='ra'); d.text((W-90,100-(6 if k!=day(t-3/FPS)[0] else 0)),f'DAY {k}',font=F2,fill=255,anchor='ra')
        s=m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(min(255,v*1.3)*a*.85)); o.paste(BLUE_INK,(0,0),s); o.paste(CREAM,(0,0),m.point(lambda v:int(v*a)))
    e=ease((t-(T-.35))/.35)
    return Image.blend(o,Image.new('RGB',(W,H),BLUE_INK),e) if e>0 else o
if __name__=='__main__':
    import os; k,m=int(sys.argv[1]),int(sys.argv[2])
    if m==0:
        for t in (.8,5.2,8.6,11.6,14.4,17.5,21.0,23.6,26.9,31,36.2,39.0)[k::4]: frame(int(t*FPS)).save(f'v7_{t:04.1f}.png')
    else:
        os.makedirs('fr7',exist_ok=True)
        for n in range(k,int(T*FPS),m): frame(n).save(f'fr7/{n:04d}.jpg',quality=95)
