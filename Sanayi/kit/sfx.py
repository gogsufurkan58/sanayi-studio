import sys; sys.path.insert(0,'.')
import json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from plan import LINES,VOICE
SR=44100; C=json.load(open('cues.json')); S=C['start']; N=int(C['total']*SR)
rng=np.random.default_rng(3)
def T(d): return np.arange(int(SR*d))/SR
def add(b,s,at,g=1.0):
    i=int(at*SR); j=min(len(b),i+len(s))
    if 0<=i<len(b): b[i:j]+=s[:j-i]*g
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,btype='low',fs=SR,output='sos'),x)
def engine(d,stutter=True):
    t=T(d); f=38+4*np.sin(2*np.pi*0.7*t); ph=2*np.pi*np.cumsum(f)/SR
    x=(np.sign(np.sin(ph))*0.6+0.4*np.sin(2*ph)); x=lp(x,400)
    if stutter:
        env=np.ones_like(t)
        for k in np.arange(0.3,d,0.55): env*=1-0.85*np.exp(-((t-k-rng.uniform(0,0.15))/0.05)**2)
        x*=env
    return x*np.minimum(1,t/0.2)*np.minimum(1,(d-t)/0.3)
def click(): t=T(0.08); return bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*60)
def clink(): t=T(0.6); return (np.sin(2*np.pi*3200*t)+0.5*np.sin(2*np.pi*5100*t))*np.exp(-t*9)
def notif(): t=T(0.35); return np.sin(2*np.pi*np.where(t<0.15,988,1319)*t)*np.exp(-t*6)
def honk(): t=T(0.45); x=np.sign(np.sin(2*np.pi*420*t))+np.sign(np.sin(2*np.pi*500*t)); return lp(x,2500)*np.minimum(1,t/0.02)*np.minimum(1,(0.45-t)/0.05)
def whoosh(d=0.35):
    t=T(d); n=rng.standard_normal(len(t)); return bp(n,800,4000)*np.sin(np.pi*t/d)**2
sfx=np.zeros(N)
add(sfx,engine(4.6),S['S1'],0.35)
add(sfx,notif(),S['S2']+0.05,0.22)
add(sfx,clink(),S['S3']+0.3,0.22)
add(sfx,engine(3.9),S['S4'],0.22)
add(sfx,engine(1.4),S['S7'],0.25); add(sfx,click(),S['S7']+1.4,0.6); add(sfx,engine(2.6,False),S['S7']+1.45,0.22)
add(sfx,honk(),S['S9']+2.4,0.35)
for k in ['S2','S3','S4','S5','S6','S7','S8','S9']: add(sfx,whoosh(),S[k]-0.18,0.10)
sfx=sfx/np.max(np.abs(sfx))*0.7
wavfile.write('sfx.wav',SR,(np.stack([sfx,sfx],1)*32767).astype(np.int16))
v=np.zeros(N)
for (vid,s,off,spk,txt) in LINES:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{VOICE}/{vid}_t2.ogg','-af','highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=80','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    seg=np.frombuffer(raw,np.int16).astype(float)/32768; fl=int(0.02*SR); seg[:fl]*=np.linspace(0,1,fl); seg[-fl:]*=np.linspace(1,0,fl)
    add(v,seg,S[s]+off,1.0)
v=v/np.max(np.abs(v))*0.9
wavfile.write('voice.wav',SR,(np.stack([v,v],1)*32767).clip(-32767,32767).astype(np.int16))
open('timeline.txt','w').write('\n'.join(f'{k} wide {S[k]:.2f} {S[k]+1:.2f}' for k in S)+f'\nx {C["total"]}\n')
print('ok',C['total'])
