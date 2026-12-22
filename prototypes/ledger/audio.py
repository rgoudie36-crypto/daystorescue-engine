"""Builds use/wide.wav and use/tall.wav for ledger.py from the ep07 voice cache (one line re-voiced: Hawaii, not nearest land).

Run from this folder with ENGINE set to the repo root. An uncached line is billed by ElevenLabs."""
import sys,os,yaml,numpy as np,soundfile as sf
from pathlib import Path
R=Path(os.environ['ENGINE']); sys.path.insert(0,str(R))
from daystorescue import tts_elevenlabs as el, music
ep=yaml.safe_load(open(R/'episodes/ep07-oldham.yaml')); v=dict(ep['voice']); v.pop('engine'); s=el.Settings.from_opts(v.pop('voice_id'),v)
L=[x['line'] for x in ep['shots'] if x.get('line')][:9]; AT=[.6,5.333,9.37,12.803,17.768,21.2,24.726,27.881]; SR=24000
a=[]
for i,l in enumerate(L[:8]):
    if 'nearest land' in l: l='Hawaii is about fifteen hundred miles away.'
    p=el.clip_path(R/'cache/voice-el',l,s); hit=p.exists(); c=el.synth(l,s,R/'cache/voice-el'); a.append(c); print(round(AT[i],2),round(len(c)/SR,2),'cached' if hit else 'NEW',l)
tr=np.zeros(int(31.2*SR),np.float32)
for t,c in zip(AT,a): k=int(t*SR); c=c[:len(tr)-k]; tr[k:k+len(c)]+=c
for name,P in (('wide',[(0,30.76)]),('tall',[(12.62,17.50),(.42,12.50),(17.50,28.60)])):
    q=np.concatenate([tr[int(x*SR):int(y*SR)] for x,y in P]) if name=='wide' else np.concatenate([tr[int(12.62*SR):int(17.5*SR)],tr[int(.42*SR):int(12.5*SR)],tr[int(17.5*SR):int(27.75*SR)],np.zeros(int(.85*SR),np.float32)])
    n=len(q); m=np.resize(music.ambient(n/SR,SR),n); env=np.convolve(np.abs(q),np.ones(2400)/2400,'same'); f=np.minimum(1,np.minimum(np.arange(n)/SR/.3,(n-np.arange(n))/SR/.8))
    o=q+m*(1-.55*np.clip(env/.05,0,1))*f*.1; sf.write(f'use/{name}.wav',np.clip(o,-1,1),SR); print(name,round(n/SR,2),'peak',round(float(np.abs(o).max()),2))
