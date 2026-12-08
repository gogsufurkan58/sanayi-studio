import json,subprocess,sys,os
sys.path.insert(0,'.')
from plan import SHOTS
C=json.load(open('cues.json')); VD=sys.argv[1]
parts=[]
for s,cd,dur in SHOTS:
    src=os.path.join(VD,f'{s}.mkv'); out=f'shot_{s}.mp4'
    vf=f"trim=0:{cd},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration={max(0,dur-cd):.3f},trim=0:{dur}"
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out],check=True); parts.append(out)
open('list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','list.txt','-c','copy','base.mp4'],check=True)
cues=C['cues']; fixed=[]
for i,(f,st,en) in enumerate(cues):
    if i+1<len(cues): en=min(en,cues[i+1][1]-0.05)
    fixed.append((f,st,en))
ins=['-i','base.mp4','-i','badge.png','-i','hook.png','-i','info.png']+sum([['-i',f] for f,_,_ in fixed],[])
fc=["[0:v][1:v]overlay=0:0[v1]","[v1][2:v]overlay=0:0:enable='between(t,0.2,3.4)'[v2]",f"[v2][3:v]overlay=0:0:enable='between(t,{C['info'][0]:.2f},{C['info'][1]:.2f})'[v3]"]
last='v3'
for i,(f,st,en) in enumerate(fixed):
    fc.append(f"[{last}][{4+i}:v]overlay=0:0:enable='between(t,{st:.2f},{en:.2f})'[s{i}]"); last=f's{i}'
subprocess.run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','video.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i','video.mp4','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[vo][sc];[2:a]volume=0.32[mu];[mu][sc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[duck];[3:a]volume=0.8[fx];[vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-shortest','-movflags','+faststart','sanayi_b01_v2.mp4'],check=True)
print('done')
