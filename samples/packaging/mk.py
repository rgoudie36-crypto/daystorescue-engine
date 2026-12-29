from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,sys
F='../../daystorescue/fonts/SpaceGrotesk-Variable.ttf'
def font(s,b=700): f=ImageFont.truetype(F,s); f.set_variation_by_axes([b]); return f
CREAM=(252,233,205); INK=(11,16,48)
def lift(im,g=.82):   # open the shadows a little for phones
    a=np.asarray(im).astype(float)/255; a=a**g; return Image.fromarray((a*255).clip(0,255).astype('uint8'))
def crop(im,box): w,h=im.size; b=(box[0]*w,box[1]*h,box[2]*w,box[3]*h); bw=b[2]-b[0]; bh=bw*9/16; return im.crop(tuple(map(int,(b[0],b[1],b[2],b[1]+bh)))).resize((1280,720),Image.LANCZOS)
def words(im,lines,x,y,size):
    m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
    for i,l in enumerate(lines): d.text((x,y+i*size*.98),l,font=font(size),fill=255)
    sh=m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5)); im.paste(INK,(0,0),sh); im.paste(CREAM,(0,0),m); return im
o=lambda n:Image.open(f'art/{n}.jpg').convert('RGB')
sys.path.insert(0,'../gully')
import os; cwd=os.getcwd(); os.chdir('../gully'); import v4; falls=v4.plate('C2'); os.chdir(cwd)
crop(lift(o('A')),(0,.0,1,1)).save('new/sos.jpg',quality=93)
words(crop(lift(falls,.9),(.08,.06,.94,1)),['NO RADIO'],50,560,128).save('new/falls.jpg',quality=93)
crop(lift(o('S')),(.06,.05,.94,1)).save('new/above.jpg',quality=93)
words(crop(lift(o('ep10'),.72),(.08,.08,1,1)),['NO FUEL','NO RADIO'],50,40,124).save('new/ep10.jpg',quality=93)
words(crop(lift(o('ep09'),.80),(0,.0,1,1)),['1 OF 12','GOT AWAY'],50,40,124).save('new/ep09.jpg',quality=93)
R=[('new/sos.jpg','Trapped in a Jungle Gorge With No Way Out'),('new/falls.jpg','5 Soldiers Stuck Between Two Giant Waterfalls'),('new/above.jpg','Lost in a Jungle Gorge, and No One Was Looking'),
('now/ep10.jpg','4 Soviet Soldiers and the Enemy Carrier'),('new/ep10.jpg','4 Soldiers, 1 Loaf of Bread, Lost at Sea'),('now/ep09.jpg','70 Strangers Got Him to Sweden'),('new/ep09.jpg','Hunted Through Arctic Snow for 63 Days')]
b=Image.new('RGB',(1960,1500),(15,15,15)); d=ImageDraw.Draw(b)
def card(x,y,w,p,t,tag=None):
    b.paste(Image.open(p).convert('RGB').resize((w,w*9//16),Image.LANCZOS),(x,y)); yy=y+w*9//16+12; line=''
    for q in t.split():
        if d.textlength((line+' '+q).strip(),font=font(28,600))>w-10: d.text((x+4,yy),line,font=font(28,600),fill=(240,240,240)); yy+=34; line=q
        else: line=(line+' '+q).strip()
    d.text((x+4,yy),line,font=font(28,600),fill=(240,240,240))
    if tag: d.text((x+4,y-38),tag,font=font(26,600),fill=(255,150,95))
d.text((30,18),"NEXT STORY: LOW'S GULLY",font=font(34),fill=CREAM)
for i in range(3): card(30+i*640,110,620,*R[i],tag='ABC'[i])
d.text((30,620),'ALREADY PUBLIC',font=font(34),fill=CREAM)
for i,(k,t) in enumerate(((3,'Episode 10 now'),(4,'Episode 10 new'),(5,'Episode 9 now'),(6,'Episode 9 new'))): card(30+i*480,710,460,*R[k],tag=t)
d.text((30,1130),'PHONE SIZE',font=font(34),fill=CREAM)
for i,(p,_) in enumerate(R): b.paste(Image.open(p).convert('RGB').resize((250,141),Image.LANCZOS),(30+i*272,1200))
b=b.crop((0,0,1960,1380)); b.save('board.png')
