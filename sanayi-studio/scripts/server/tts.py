import os, json, re, difflib, sys
import numpy as np, torch, torchaudio, librosa
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel

OUT = '/workspace/voice'; os.makedirs(OUT, exist_ok=True)
REF = {'B': '/workspace/bayram_ref.ogg', 'R': '/workspace/rifat_ref.ogg'}
PAR = {'B': dict(exaggeration=0.8, cfg_weight=0.4, temperature=0.8),
       'R': dict(exaggeration=0.35, cfg_weight=0.3, temperature=0.7)}
LINES = [
 ('L1', 'B', 'Usta! Kasa kuş gibi ötüyor!'),
 ('L2', 'B', 'İnternette yazıyor, kaliper gitmiş! Dört bin lira!'),
 ('L3', 'R', 'Fren pedalına bas bakayım.'),
 ('L5', 'R', 'Balata bitmiş. O ses, ikaz sacı.'),
 ('L6', 'B', 'Yani araba bize haber mi veriyor?'),
 ('L7', 'R', 'Araba konuşur evlat. Sen dinlemezsin.'),
 ('L8', 'B', 'Usta, araba benim hakkımda ne diyor?'),
 ('L9', 'R', 'Çay koy diyor.'),
]
TAKES = int(sys.argv[1]) if len(sys.argv) > 1 else 4

def norm(s):
    s = s.lower().replace('i̇', 'i')
    return re.sub(r'[^a-zçğıöşü ]', '', s).strip()

model = ChatterboxMultilingualTTS.from_pretrained(device='cuda')
wm = WhisperModel('small', device='cpu', compute_type='int8')
best = {}
for lid, who, text in LINES:
    cands = []
    for t in range(TAKES):
        torch.manual_seed(1000 + t)
        wav = model.generate(text, language_id='tr', audio_prompt_path=REF[who], **PAR[who])
        p = f'{OUT}/{lid}_{t}.wav'
        torchaudio.save(p, wav.cpu(), model.sr)
        a, _ = librosa.load(p, sr=16000)
        segs, _ = wm.transcribe(a, language='tr', beam_size=5)
        hyp = ' '.join(s.text for s in segs)
        sc = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio()
        cands.append((round(sc, 3), len(a) / 16000, p, hyp))
        print(lid, t, round(sc, 3), round(len(a) / 16000, 2), hyp, flush=True)
    top = max(c[0] for c in cands)
    ok = [c for c in cands if c[0] >= top - 0.05]
    ok.sort(key=lambda c: c[1])
    best[lid] = dict(who=who, text=text, path=ok[0][2], score=ok[0][0], dur=ok[0][1], hyp=ok[0][3])
json.dump(best, open(f'{OUT}/best.json', 'w'), ensure_ascii=False, indent=1)
print('TTSDONE', flush=True)
