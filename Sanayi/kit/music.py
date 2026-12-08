import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
tl = [l.split() for l in open("timeline.txt")]
DUR = float(tl[-1][1]); N = int(DUR * SR)
segs = [(a[0], a[1], float(a[2]), float(a[3])) for a in tl[:-1]]
rng = np.random.default_rng(5)
def T(d): return np.arange(int(SR * d)) / SR
def add(b, s, at, g=1.0):
    i = int(at * SR); j = min(len(b), i + len(s))
    if 0 <= i < len(b): b[i:j] += s[:j - i] * g
def hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def note(m): return 440 * 2 ** ((m - 69) / 12)
music = np.zeros(N); sfx = np.zeros(N)
BPM = 112; beat = 60 / BPM; bar = 4 * beat
def pluck(m, d=0.35):
    t = T(d); f = note(m)
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*2*f*t) + 0.2*np.sin(2*np.pi*3*f*t)) * np.exp(-t*9)
def kick():
    t = T(0.25); return np.sin(2*np.pi*np.cumsum(50+90*np.exp(-t*35))/SR) * np.exp(-t*12)
def clap():
    t = T(0.15); return bp(rng.standard_normal(len(t)), 1200, 5000) * np.exp(-t*25)
def hat():
    t = T(0.04); return hp(rng.standard_normal(len(t)), 8000) * np.exp(-t*90)
prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]  # C G Am F
melody = [72, 76, 79, 76, 74, 71, 74, 79, 72, 76, 81, 76, 77, 76, 74, 72]
t0, k = 0.0, 0
while t0 < DUR:
    root, ch = prog[k % 4]
    for b in range(4):
        tb = t0 + b * beat
        add(music, kick(), tb, 0.55 if b in (0, 2) else 0.0)
        if b in (1, 3): add(music, clap(), tb, 0.25)
        add(music, hat(), tb + beat / 2, 0.08)
        add(music, pluck(root - 12, 0.3), tb, 0.35)                    # bass bounce
        add(music, pluck(root - 12 + 12, 0.2), tb + beat / 2, 0.15)
        add(music, pluck(melody[(k * 4 + b) % 16], 0.3), tb + (beat / 2 if b % 2 else 0), 0.10)
    for m in ch:
        tt = T(bar); add(music, np.sin(2*np.pi*note(m)*tt) * np.minimum(1, tt/0.3) * np.minimum(1, (bar-tt)/0.2), t0, 0.03)
    t0 += bar; k += 1
# SFX
def whoosh(d=0.4):
    t = T(d); n = rng.standard_normal(len(t)); out = np.zeros_like(n)
    for i in range(0, len(n), 512):
        fc = 500 + 4000 * i / len(n); out[i:i+512] = bp(n[i:i+768], fc, fc*1.8)[:len(n[i:i+512])]
    return out * np.sin(np.pi * t / d) ** 2
def pop():
    t = T(0.12); return np.sin(2*np.pi*(300+900*np.exp(-t*50))*t) * np.exp(-t*30)
def ding():
    t = T(0.8); return (np.sin(2*np.pi*1568*t) + 0.4*np.sin(2*np.pi*3136*t)) * np.exp(-t*5)
def thud():
    t = T(0.3); return np.sin(2*np.pi*(55+70*np.exp(-t*40))*t) * np.exp(-t*12) + lp(rng.standard_normal(len(t)),2000)*np.exp(-t*35)*0.5
def boing():
    t = T(0.5); f = 220 + 120*np.sin(2*np.pi*7*t)*np.exp(-t*4); return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*5)
prev = None
for sid, shot, st, en in segs:
    if shot != prev and st > 0.5: add(sfx, whoosh(), st - 0.3, 0.3)
    prev = shot
    if shot == "title": add(sfx, pop(), st + 1.2, 0.35)
    if shot == "tip1": add(sfx, ding(), st + 0.2, 0.25); add(sfx, pop(), st + 1.4, 0.3)
    if shot == "tip2": add(sfx, pop(), st + 1.4, 0.3)
    if shot == "tip3": add(sfx, thud(), st + 1.2, 0.5)
    if shot == "wide2": add(sfx, boing(), st + 0.1, 0.25)
    if shot in ("wide_sun", "wide_radio", "wide_rep", "wide_shine"): add(sfx, ding(), st + 0.1, 0.2)
    if shot == "wide3": add(sfx, pop(), st + 0.2, 0.2)
    if shot == "end": add(sfx, pop(), st + 2.0, 0.35)
fade = np.ones(N); fl = int(SR*1.5); fade[-fl:] = np.linspace(1, 0, fl)
music = lp(music, 9000) * fade
def w(name, x, pk):
    x = x / np.max(np.abs(x)) * pk; wavfile.write(name, SR, (np.stack([x, x], 1) * 32767).astype(np.int16))
w("music.wav", music, 0.6); w("sfx.wav", sfx, 0.6); print("ok", DUR)
