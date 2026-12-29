import sys; from scene import *; import scene
OFF=9.9           # how much later the last two shots start
A,E=3.3,21.8      # the mountain shot
K=int(.545*len(WAY)); TOP=float((WZ-22).max()); I0=int((WZ-22).argmax()); FLOOR=float(WZ[K]-22); FT=3.281; TOWER=1250/FT
def tower(d,x,y,w,hh,fill):
    for a,b,c in ((1,0,.24),(.78,.24,.62),(.52,.62,.84),(.2,.84,.93),(.05,.93,1)): d.rectangle([x-w*a/2,y-hh*c,x+w*a/2,y-hh*b+1],fill=fill)
def top2(t):
    dur=E-A; u=ease(t/dur)*.7+t/dur*.3; a=np.array([-3300,9800,5900.]); b=np.array([-700,8700,5000.]); p=a+(b-a)*u
    c=Cam(p,(-150,300+500*u,2650-60*u),46); im,dep=land(c,t)
    k=ease((t-9.3)/3.2); n=I0+(K-I0)*k; l=None
    if t>9.2:
        l=route(im,c,dep,n/len(WAY)); e=WAY[int(n)]; x,y,d=c.proj(e[0],e[1],WZ[int(n)])
        if dep[int(min(H-1,max(0,y))),int(x)]+200>d or k>=.15: ember(im,x,y,13,ease((t-9.3)/.4))
    q=ease((t-13.2)/.01)
    if t>14.6:                                  # the drop, measured in towers of true size at that distance
        x,y,d=c.proj(WAY[K,0],WAY[K,1],FLOOR); m=c.f/d; X=x+330; total=(TOP-FLOOR)/TOWER; got=total*ease((t-14.8)/2.4); s=Image.new('L',(W*2,H*2),0); dr=ImageDraw.Draw(s); hh=TOWER*m
        for i in range(5):
            f=min(1,max(0,got-i))
            if f>0:
                o=Image.new('L',(W*2,H*2),0); base=y-i*hh; tower(ImageDraw.Draw(o),X*2,base*2,hh*.42*2,(hh-7)*2,255); cutoff=int((base-f*hh)*2); o.paste(0,(0,0,W*2,max(0,cutoff))); s=ImageChops.lighter(s,o)
        s=s.resize((W,H),Image.LANCZOS); im.paste(BLUE_INK,(0,0),s.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.7))); im.paste(CREAM,(0,0),s)
        g=ease((t-15.6)/.5); text(im,X+105,y-hh*2.6,'4½ EMPIRE STATE',50,g); text(im,X+105,y-hh*2.6+56,'BUILDINGS',50,g)
    f=ease((t-.9)/.5); shade(im,f); z=ease((t-4.6)/.4)
    text(im,96,84,'MOUNT KINABALU',60,f*(1-z)); text(im,99,160,'real terrain, from satellite data',32,f*(1-z),b=500)
    w=ease((t-9.1)/.4); text(im,96,84,'13,435 FEET UP',84,z*(1-w)); text(im,99,186,'about as high as skydivers jump',38,z*(1-w),b=500)
    if w>0:
        v=int(round(max(0,TOP-(WZ[int(n)]-22))*FT,-1)) if k<1 else int(round((TOP-FLOOR)*FT,-2)); text(im,96,84,f'{v:,} FEET DOWN',84,w); text(im,99,186,"into Low's Gully · route approximate",34,w,b=500)
    return im
def fr2(n):
    t=n/FPS
    if t<A+.4: im=chart(t)
    if A<=t<E: i=top2(t-A); im=i if t>=A+.4 else Image.blend(chart(t),i,ease((t-A)/.4))
    if t>=E: im=board(t-(11.6+OFF))
    elif t>=11.6+OFF: im=Image.blend(im,board(t-(11.6+OFF)),ease((t-11.6-OFF)/.3))
    return im
if __name__=='__main__':
    k,m=int(sys.argv[1]),int(sys.argv[2]); last=int(E*FPS)+1
    if m==0:
        for t in (8.6,13.9,16.2,19.0,21.0)[k::4]: fr2(int(t*FPS)).save(f'v2_{t:04.1f}.png')
    else:
        for n in range(max(0,int(A*FPS))+k,last,m): fr2(n).save(f'fr2/{n:04d}.jpg',quality=95)
