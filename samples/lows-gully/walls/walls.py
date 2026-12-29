# Mock-up of "The Walls Close In": run from this folder. The PNGs it writes are not committed.
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import numpy as np,random
W,H=1920,1080; FD='../../../daystorescue/fonts/'
import glob; FP=[f for f in glob.glob(FD+'*') if 'SpaceGrotesk' in f or 'Space' in f][0]
def fnt(s):
    f=ImageFont.truetype(FP,s)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
CREAM=(255,243,220); NAVY=(23,36,92)
rock=np.asarray(Image.open('rock1.jpg').convert('L').resize((2400,1340))).astype(float)/255; rock=(rock-rock.mean())/rock.std()
APR=[(255,196,132),(255,179,107),(247,164,92)]; COB=[(47,91,216),(58,104,228),(40,80,200)]
def fit(p,w,h,cx=.5,cy=.5):
    m=Image.open(p).convert('RGB'); s=max(w/m.width,h/m.height); m=m.resize((round(m.width*s),round(m.height*s)),Image.LANCZOS); x=round((m.width-w)*cx); y=round((m.height-h)*cy); return m.crop((x,y,x+w,y+h))
def edge(seed,amp,step=46):
    r=random.Random(seed); p=[]; y=-10
    while y<H+60: p.append((r.uniform(-amp,amp),y)); y+=r.uniform(step*.4,step*1.5)
    return p
def rng(c0,c1,k): return np.array(c0,float)*(1-k)+np.array(c1,float)*k
SIDE={'L':((214,110,84),(255,214,158)),'R':((44,38,112),(150,150,226))}      # nearest ledge to deepest
def slabs(im,n,sw,first,side,full=None,amp=11):
    """n ledges of rock, one per day. The newest day is the deepest one and reaches furthest in; older days stand in front of it."""
    full=full or n; S=2
    for k in reversed(range(n)):
        d_=first+k; reach=(k+1)*sw; r=random.Random(d_*13+5); pts=[]; y=-20
        while y<H+80: pts.append((reach+r.uniform(-amp,amp),y)); y+=r.uniform(26,105)
        X=lambda v:(v if side=='L' else W-v)
        m=Image.new('L',(W*S,H*S),0); ImageDraw.Draw(m).polygon([(X(-20)*S,-20*S)]+[(X(e)*S,y*S) for e,y in pts]+[(X(-20)*S,(H+80)*S)],fill=255); m=m.resize((W,H),Image.LANCZOS)
        dx=9 if k<n-1 else 20; sh=Image.new('L',(W,H),0); sh.paste(m,(dx if side=='L' else -dx,6)); sh=sh.filter(ImageFilter.GaussianBlur(5 if k<n-1 else 12)); im.paste((28,14,60),(0,0),sh.point(lambda v:int(v*.50)))
        c=rng(*SIDE[side],((k+1)/full)**.9); ox=(d_*137)%(rock.shape[1]-W); t=rock[100:100+H,ox:ox+W]; dark=(t<-1.05)[...,None]; lite=(t>1.15)[...,None]
        f=np.where(dark,c*.80,np.where(lite,c+(255-c)*.13,c)); im.paste(Image.fromarray(f.clip(0,255).astype('uint8')),(0,0),m)
        dr=ImageDraw.Draw(im); lt=tuple(int(v+(255-v)*.45) for v in c); q=[(X(e-2),y) for e,y in pts]; dr.line(q,fill=lt,width=4)
        for a_,b_ in zip(pts,pts[1:]):                                  # chipped facets under the lit edge
            if r.random()<.5: w=r.uniform(6,min(sw*.8,24)); dr.polygon([(X(a_[0]-4),a_[1]),(X(b_[0]-4),b_[1]),(X(b_[0]-w),b_[1]-8)],fill=tuple(int(v*.88) for v in c))
def text(im,x,y,s,size,fill,anchor='la'): ImageDraw.Draw(im).text((x,y),s,font=fnt(size),fill=fill,anchor=anchor)
def day(im,x,y,n,fill,size=190):
    text(im,x+6,y,'10-DAY TRIP',round(size*.30),fill); text(im,x,y+round(size*.30),f'DAY {n}',size,fill)

def label(im,x,y,n,fill,size=165,edge=None):
    d=ImageDraw.Draw(im); kw=dict(stroke_width=10,stroke_fill=edge) if edge else {}
    if n>10: d.text((x+6,y+62+round(size*1.2)),f'{n-10} DAY'+('S' if n>11 else '')+' LATE',font=fnt(56),fill=(255,206,140),**({'stroke_width':7,'stroke_fill':edge} if edge else {}))
    d.text((x+6,y),'10-DAY TRIP',font=fnt(56),fill=fill,**({'stroke_width':7,'stroke_fill':edge} if edge else {})); d.text((x,y+52),f'DAY {n}',font=fnt(size),fill=fill,**kw)
im=Image.new('RGB',(W,H)); im.paste(fit('s11.jpg',W-24,H,0,1),(24,0)); slabs(im,1,30,1,'L',10); label(im,110,60,1,NAVY); im.save('1.png')
im=fit('s21.jpg',W,H); slabs(im,10,30,1,'L'); slabs(im,1,30,11,'R',23); label(im,1270,70,11,CREAM,165,(52,24,84)); im.save('2.png')
im=Image.new('RGB',(W,H)); im.paste(fit('s31.jpg',1000,H,.5,.5),(265,0)); slabs(im,10,30,1,'L'); slabs(im,23,30,11,'R'); label(im,1330,70,33,CREAM,150,(44,38,112)); im.save('3.png')
im=Image.new('RGB',(W,H),CREAM); sw=W/33; slabs(im,23,sw,11,'R',None,10); slabs(im,10,sw,1,'L',None,10)
for x,t in ((5*sw,'10 PLANNED'),(21.5*sw,'23 MORE')): ImageDraw.Draw(im).text((x,H/2),t,font=fnt(84),fill=CREAM,anchor='mm',stroke_width=9,stroke_fill=(120,48,60) if x<700 else (44,38,112))
im.save('4.png')
b=Image.new('RGB',(1930,1090),'white')
for i in range(4): b.paste(Image.open(f'{i+1}.png').resize((960,540),Image.LANCZOS),((i%2)*970,i//2*550))
b.save('sheet.png'); p=Image.new('RGB',(1200,225),'white')
for i in range(3): p.paste(Image.open(f'{i+1}.png').resize((390,219),Image.LANCZOS),(i*400,3))
p.save('phone.png')

b=Image.new('RGB',(1920,1630),'white'); b.paste(Image.open('3.png'),(0,550))
for i in (1,2): b.paste(Image.open(f'{i}.png').resize((955,537),Image.LANCZOS),((i-1)*965,0))
b.save('closing-walls.png')
