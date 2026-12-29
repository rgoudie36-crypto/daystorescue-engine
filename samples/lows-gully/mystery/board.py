# Storyboard 4 of the Low's Gully mystery opening, full-frame pictures. Run from this folder.
import sys,textwrap; sys.path.insert(0,'/home/user/daystorescue-engine')
from daystorescue import maps
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import numpy as np,random
W,H=1920,1080; FD='/home/user/daystorescue-engine/daystorescue/fonts/'
import glob; FP=[f for f in glob.glob(FD+'*') if 'SpaceGrotesk' in f or 'Space' in f][0]
def fnt(s):
    f=ImageFont.truetype(FP,s)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
CREAM=(255,243,220); NAVY=(23,36,92)
def fit(p,w,h,cx=.5,cy=.5):
    m=Image.open(p).convert('RGB'); s=max(w/m.width,h/m.height); m=m.resize((round(m.width*s),round(m.height*s)),Image.LANCZOS); x=round((m.width-w)*cx); y=round((m.height-h)*cy); return m.crop((x,y,x+w,y+h))
INK=(52,24,84); GOLD=(255,206,140); SEAC=(190,222,240); LANDC=(150,104,178)
def lab(im,x,y,rows,edge=INK):
    d=ImageDraw.Draw(im)
    for t,s,c in rows: d.text((x+(6 if s<100 else 0),y),t,font=fnt(s),fill=c,stroke_width=max(6,s//15),stroke_fill=edge); y+=round(s*1.12)
def day(n): return [('10-DAY TRIP',62,CREAM),(f'DAY {n}',170,CREAM)]+([(f'{n-10} DAY'+('S' if n>11 else '')+' LATE',66,GOLD)] if n>10 else [])
def inset(w,h,c=(3.6,113.9),km=2300):
    """Real coastline (Natural Earth, public domain), Borneo in full with the mountain marked."""
    S=3; m=Image.new('RGB',(w*S,h*S),SEAC); d=ImageDraw.Draw(m); k=w*S/km*111.2; cy=maps._merc(c[0]); u=lambda lo,la:((lo-c[1])*k+w*S/2,h*S/2-(maps._merc(la)-cy)*k*(180/np.pi if abs(maps._merc(10))<1 else 1))
    for (x0,y0,x1,y1),p,_ in maps.layer('10m','land'):
        if x1<c[1]-14 or x0>c[1]+14 or y1<c[0]-12 or y0>c[0]+12: continue
        q=[u(a,b) for a,b in p]
        if len(q)>2: d.polygon(q,fill=LANDC)
    d.line(q[:0] or [(0,0),(0,0)],fill=INK)
    x,y=u(116.558,6.075); d.polygon([(x-24*S,y+14*S),(x,y-30*S),(x+24*S,y+14*S)],fill=(255,96,54),outline=INK,width=2*S)
    m=m.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(m); return m,(x/S,y/S),u,S
F=[]
def add(im,cap): F.append((im,cap)); im.save(f'k{len(F)}.png')
q=Image.open('n6_1.jpg').convert('RGB'); q.crop((round(q.width*.03),round(q.height*.04),round(q.width*.97),round(q.height*.96))).save('n6c.png')
im=fit('n6_2.jpg',W,H); lab(im,80,70,[('10-DAY TRIP',62,CREAM),('DAY 33',170,CREAM)]); add(im,'Borneo, 1994. Day thirty-three of a ten-day trip. Five soldiers are missing in a jungle gorge.')
im=fit('n6c.png',W,H); lab(im,80,70,[('5 MISSING',150,CREAM)]); add(im,'No radio. No flares. Up to a thousand people have joined the search, and they have found no one.')
im=fit('c1.jpg',W,H); add(im,'Then a helicopter pilot looks down at the river. On a boulder, there are pebbles. And somebody has arranged them. (title)')
im=fit('n8_2.jpg',W,H); add(im,'(After the title, the cloud clears.)  S.O.S. So who made it? And are they still there?')
im=fit('n1_2.jpg',W,H); lab(im,1010,70,[('WEEKS EARLIER',100,CREAM)]); add(im,'Weeks earlier, the team is in two groups. The front group stops deep in that gorge, and waits for the others.')
im=fit('m2_2.jpg',W,H); lab(im,80,80,[('12 HOURS',130,CREAM),('LATER',130,CREAM)]); add(im,'By one account, they wait twelve hours. Nobody comes down.')
im=fit('m5_1.jpg',W,H); lab(im,1010,150,[('5 STILL',160,CREAM),('MISSING',160,CREAM)]); add(im,'The front group finds its own way out. The other five are still in there.')
im=fit('c1.jpg',W,H); lab(im,60,50,[('10-DAY TRIP',150,CREAM)]); lab(im,60,760,[('DAY 33',270,GOLD)]); add(im,'Draft thumbnail. Title: 5 Soldiers Vanished in a Jungle Gorge')
cw,chh,g=930,523,30; cap=170; sh=Image.new('RGB',(2*cw+3*g,4*(chh+cap+g)+g),(250,244,232)); d=ImageDraw.Draw(sh)
for n,(im,c) in enumerate(F):
    x=g+(n%2)*(cw+g); y=g+(n//2)*(chh+cap+g); sh.paste(im.resize((cw,chh),Image.LANCZOS),(x,y))
    for k,l in enumerate(textwrap.wrap(f'{n+1}.  '+c,56)): d.text((x+4,y+chh+12+k*44),l,font=fnt(31),fill=INK)
sh.save('storyboard4.png')
