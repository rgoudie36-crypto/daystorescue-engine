import subprocess,numpy as np,sys
SR=44100
def load(f,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).copy()
def trim(x,th=.012):
    w=np.convolve(np.abs(x),np.ones(441)/441,'same'); i=np.where(w>th*w.max()*4)[0]; a=max(0,i[0]-1800); b=min(len(x),i[-1]+5000)
    x=x[a:b]; x[-2000:]*=np.linspace(1,0,2000); return x
def rms(x):  # active speech level
    f=x[:len(x)//882*882].reshape(-1,882); e=np.sqrt((f**2).mean(1)); return np.sqrt((e[e>e.max()*.12]**2).mean())
def squeeze(x,cap):
    h=441; e=np.array([np.abs(x[i:i+h]).max() for i in range(0,len(x)-h,h)]); q=e<e.max()*.035; out=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]: j+=1
        seg=x[i*h:j*h]
        if q[i] and len(seg)>cap*SR:
            c=int(cap*SR/2); a=seg[:c].copy(); b=seg[-c:].copy(); r=min(400,c); a[-r:]*=np.linspace(1,0,r); b[:r]*=np.linspace(0,1,r); seg=np.r_[a,b]
        out.append(seg); i=j
    return np.concatenate(out)
db=lambda d:10**(d/20)
N=int(110*SR); M=np.zeros((N,2)); V=np.zeros(N); ev=[]
def put(x,t,g=1,pan=0):
    i=int(t*SR); x=x[:N-i]*g; M[i:i+len(x),0]+=x*np.cos((pan+1)*np.pi/4)*1.41; M[i:i+len(x),1]+=x*np.sin((pan+1)*np.pi/4)*1.41
def fade(x,a,b):
    x=x.copy(); a=int(a*SR); b=int(b*SR); x[:a]*=np.linspace(0,1,a); 
    if b: x[-b:]*=np.linspace(1,0,b)
    return x
def norm(x,d): return x/rms(x)*db(d)
def echo(x,d=.42,g=.28,n=3):
    y=np.zeros(len(x)+int(d*n*SR)); y[:len(x)]+=x
    for k in range(1,n+1): i=int(d*k*SR); y[i:i+len(x)]+=x*g**k
    return y
def loop(x,s): 
    o=int(1.0*SR); y=fade(x,.0,1)
    while len(y)<s*SR: z=np.zeros(len(y)+len(x)-o); z[:len(y)]+=y; z[-len(x):]+=fade(x,1,1); y=z
    return y[:int(s*SR)]
def say(k,t,d=-17,ec=0,af='anull',cap=.28):
    x=norm(squeeze(trim(load(k+'.mp3',af)),cap),d); 
    y=echo(x,g=ec) if ec else x
    put(y,t); e=t+len(x)/SR; ev.append((k,round(t,2),round(e,2))); return e
fx=lambda k:load('fx_'+k+'.mp3')
# scene 1: plane
put(fade(norm(fx('plane'),-19),.05,.6),0); t=say('01pilot',.35,-13)
put(fade(norm(fx('jump'),-13),.05,1.8),t-.1); t+=1.5
put(norm(fx('chute'),-15),t); t+=.7
g0=t; t=say('02open',t+.1,-18)
t=say('03lights',t+.15,-18); t=say('04gone',t+.9,-19)
put(fade(norm(loop(fx('glide'),t-g0+1.0),-33),1,.25),g0)
t+=.35; put(norm(fx('crash'),-13),t); t+=2.3
c0=t; t=say('05ledge',t+.2,-18); put(norm(fx('pebbles'),-27),t-.3,1,.3); t+=1.5
# dawn
d0=t; put(norm(fx('hit'),-19),t); t=say('06dawn',t+.9,-19,cap=.5); t=say('07below',t+.5,-19,cap=.5)
# day 5
t+=.3; f0=t; put(fade(norm(fx('flyby'),-16),.3,.5),t); t+=4.2; put(norm(fx('paper'),-28),t); t+=.7
t=say('08greet',t,-17,.16); t=say('09mo',t+.45,-17,.16)
t=say('10army',t+.3,-16,af='highpass=f=350,lowpass=f=3200'); t=say('11how',t+.5,-16,.34)
put(fade(norm(loop(fx('dawn'),t-d0+2),-32),.8,1.5),d0)
put(fade(norm(loop(fx('drone'),f0-c0),-31),2,1.2),c0)
end=int((t+1.6)*SR); M=M[:end]; M=np.tanh(M*1.05)
M.astype(np.float32).tofile('m.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','m.f32','-af','loudnorm=I=-15:TP=-1.5:LRA=13','-ar','44100','-b:a','192k','grand-canyon-scene.mp3'],check=True)
print('length',round(end/SR,1)); [print(*e) for e in ev]
