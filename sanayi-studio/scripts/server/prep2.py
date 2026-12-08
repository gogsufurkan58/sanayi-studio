import json, math, os, subprocess
import numpy as np, librosa, soundfile as sf
best = json.load(open('/workspace/voice/best.json'))
OUT = '/workspace/ComfyUI/input/B02'; os.makedirs(OUT, exist_ok=True)
os.makedirs('/workspace/voice/final', exist_ok=True)
LEAD = {'L1': 0.1, 'L2': 0.3, 'L3': 0.35, 'L5': 0.3, 'L6': 0.25, 'L7': 0.35, 'L8': 0.25, 'L9': 0.45}
TAIL = 0.45
info = {}
for lid, b in best.items():
    src = b['path']
    tmp = f'/workspace/voice/final/{lid}_t.wav'
    if b['who'] == 'B':
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', 'atempo=1.15', tmp], check=True)
    else:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, tmp], check=True)
    a, sr = librosa.load(tmp, sr=24000)
    a, _ = librosa.effects.trim(a, top_db=35)
    a = a / (np.abs(a).max() + 1e-6) * 0.89
    sf.write(f'/workspace/voice/final/{lid}.wav', a, 24000)
    pad = np.concatenate([np.zeros(int(LEAD[lid] * 24000)), a, np.zeros(int(TAIL * 24000))])
    p16 = librosa.resample(pad, orig_sr=24000, target_sr=16000)
    sf.write(f'{OUT}/{lid}.wav', p16, 16000)
    tot = len(pad) / 24000
    fr = math.ceil(tot * 25); fr = fr + ((1 - fr) % 4)
    info[lid] = dict(speech=round(len(a) / 24000, 3), total=round(tot, 3), frames=fr, lead=LEAD[lid])
json.dump(info, open('/workspace/voice/prep.json', 'w'), indent=1)
# sample reel for the user
seq = ['L1', 'L2', 'L3', 'L5', 'L6', 'L7', 'L8', 'L9']
gap = np.zeros(int(0.45 * 24000))
reel = np.concatenate(sum([[sf.read(f'/workspace/voice/final/{l}.wav')[0], gap] for l in seq], []))
sf.write('/workspace/voice/reel.wav', reel, 24000)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/workspace/voice/reel.wav', '-c:a', 'libmp3lame', '-b:a', '96k', '/workspace/voice/chatterbox_ornek.mp3'], check=True)
print(json.dumps(info))
