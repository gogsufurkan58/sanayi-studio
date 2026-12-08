import sys; sys.path.insert(0,'.')
import json,numpy as np,subprocess
from scipy.io import wavfile
from plan import LINES,VOICE
SR=44100; C=json.load(open('cues.json')); S=C['start']; TOT=C['total']; N=int(TOT*SR)
SFX='/home/claude/b02/sfx'
def load(name):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{SFX}/{name}.flac','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(float)/32768; return x/(np.abs(x).max()+1e-9)
def fade(x,a=0.05,b=0.3):
    x=x.copy(); fa=int(a*SR); fb=int(b*SR)
    if fa: x[:fa]*=np.linspace(0,1,fa)
    if fb: x[-fb:]*=np.linspace(1,0,fb)
    return x
def add(b,s,at,g=1.0):
    i=int(at*SR); j=min(len(b),i+len(s))
    if 0<=i<len(b): b[i:j]+=s[:j-i]*g
def cut(x,a,b): return x[int(a*SR):int(b*SR)]
sfx=np.zeros(N)
amb=load('amb_7'); reps=int(np.ceil(N/len(amb)))+1; amb=np.tile(amb,reps)[:N]; add(sfx,fade(amb,0.5,1.5),0,0.16)
idle=load('idle_7'); add(sfx,fade(cut(idle,0,S['S3']+0.5),0.3,0.8),0,0.30)
sq=load('squeal_8'); add(sfx,fade(cut(sq,0.3,3.6),0.02,0.6),S['S1']+0.5,0.85)
pd=load('pedal_7'); add(sfx,fade(cut(pd,0,2.6),0.05,0.4),S['S3']+1.9,0.7)
ck=load('clink_7'); add(sfx,fade(ck,0.01,0.3),S['S4']+2.2,0.55)
tea=load('tea_7'); add(sfx,fade(cut(tea,0,3.0),0.02,0.5),S['S9']+0.1,0.6)
sfx=sfx/np.max(np.abs(sfx))*0.7
wavfile.write('sfx.wav',SR,(np.stack([sfx,sfx],1)*32767).astype(np.int16))
v=np.zeros(N)
for (vid,s,off,spk,txt) in LINES:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{VOICE}/{vid}.wav','-af','highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    seg=np.frombuffer(raw,np.int16).astype(float)/32768; fl=int(0.02*SR); seg[:fl]*=np.linspace(0,1,fl); seg[-fl:]*=np.linspace(1,0,fl)
    add(v,seg,S[s]+off,1.0)
v=v/np.max(np.abs(v))*0.9
wavfile.write('voice.wav',SR,(np.stack([v,v],1)*32767).clip(-32767,32767).astype(np.int16))
open('timeline.txt','w').write(f'x {TOT}\n')
print('ok',TOT)
