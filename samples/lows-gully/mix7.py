import numpy as np,soundfile as sf
SR=24000;T=39.9;n=int(T*SR);r=np.random.default_rng(2);o=np.zeros(n)
for i,at in (('v6a',.3),('v7b',7.2),('v7c',13.3),('v6d',19.8),('v7e',24.2),('v7f',27.55),('v6g',35.55)):
    x,_=sf.read(f'{i}.wav'); k=int(at*SR); x=x[:n-k]; o[k:k+len(x)]+=x
f=np.fft.rfftfreq(n,1/SR); t=np.arange(n)/SR; N=np.fft.rfft(r.normal(size=n))
def band(lo,hi): w=np.fft.irfft(N*np.where(f>lo,1,0)/(1+(f/hi)**2),n); return w/np.abs(w).max()
e=lambda a,b,c=.5:np.clip((t-a)/c,0,1)*np.clip((b-t)/c,0,1)
river=band(120,1500); fall=band(70,900); wind=band(30,260)*(.65+.35*np.sin(2*np.pi*t/7.3))
d=sum(np.sin(2*np.pi*q*t+i) for i,q in enumerate((55,82.4,110.3)))/3*.5
hit=sum((t>=a)*np.exp(-np.maximum(t-a,0)*3.4)*np.sin(2*np.pi*48*(t-a)) for a in (.05,21.35,21.7,22.05,22.4,24.75))*.22
m=wind*.06+d*.04+river*(.10*e(-1,7.2)+.03*e(27.2,35.4)+.08*e(35.2,41))+fall*(.17*e(7.0,13.2,.3)+.13*e(15.4,19.7,.3))+hit
m*=np.clip(t/.05,0,1)*np.clip((T-t)/.8,0,1); sf.write('mix7.wav',np.clip(o/np.abs(o).max()*.85+m,-1,1),SR)
