"""Make 'beep-speak' lines (game-style gibberish voices) whose length matches reading time of each caption."""
import numpy as np, re, os
from scipy.io import wavfile
SR = 44100
rng = np.random.default_rng(11)
VOICE = {"cemil": (150, 0.10, "saw"), "ahmet": (260, 0.08, "sq"), "bidik": (420, 0.07, "sine")}
LINES = {
 "C1": ("cemil", "Ahmet'im, bu araba kışa tam hazır! Kar, buz, vız gelir!"),
 "A1": ("ahmet", "Abi, bir çalıştırsana?"),
 "C2": ("cemil", "Marş biraz nazlı... Sabah sporu yapıyor, ısınıyor!"),
 "B1": ("bidik", "Psst... Akümle ben aynı yaştayız. İkimiz de yorgunuz."),
 "B2": ("bidik", "Kışa hazırlık: üç kontrol!"),
 "B3": ("bidik", "Marş ağır dönüyorsa ya da akü kutup başları beyazlaştıysa, aküyü test ettir!"),
 "B4": ("bidik", "Silecek iz bırakıyorsa değiştir. Cam suyuna da kışlık sıvı koy!"),
 "B5": ("bidik", "Antifriz seviyesine motor soğukken bak, donma derecesini ölçtür."),
 "A2": ("ahmet", "Abi, cam suyu donmuş, silecek de kopmuş!"),
 "C3": ("cemil", "O buz değil Ahmet'im, kış paketi! Benden hediye!"),
 "B6": ("bidik", "Sezon finali bu kadar! Yarın yeni sezon: şasi numarası. Takipte kal!"),
}
def tone(f, d, kind):
    t = np.arange(int(SR * d)) / SR
    ph = 2 * np.pi * np.cumsum(np.full(len(t), f)) / SR
    if kind == "sq": w = np.sign(np.sin(ph)) * 0.6 + 0.4 * np.sin(ph)
    elif kind == "saw": w = 2 * ((ph / (2 * np.pi)) % 1) - 1
    else: w = np.sin(ph) + 0.3 * np.sin(2 * ph)
    env = np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)
    return w * env
os.makedirs("lines", exist_ok=True)
for lid, (spk, text) in LINES.items():
    base, syl, kind = VOICE[spk]
    words = re.findall(r"\w+|[.!?,…]", text)
    dur = max(1.8, len(text) / 13.6 + 0.6)      # reading time
    out = np.zeros(int(SR * dur))
    pos = 0.0
    speak_len = dur - 0.5
    while pos < speak_len:
        if rng.random() < 0.13:  # small pause between "words"
            pos += 0.12; continue
        d = syl * rng.uniform(0.8, 1.25)
        f = base * 2 ** (rng.uniform(-3, 4) / 12)
        s = tone(f, d, kind) * 0.35
        i = int(pos * SR); out[i:i + len(s)] += s[:len(out) - i]
        pos += d + 0.025
    out = np.clip(out, -1, 1)
    from scipy.signal import butter, sosfilt
    out = sosfilt(butter(2, 3500, fs=SR, output="sos"), out)
    wavfile.write(f"lines/{lid}.wav", SR, (out * 32767 * 0.8).astype(np.int16))
    print(lid, round(dur, 2))
