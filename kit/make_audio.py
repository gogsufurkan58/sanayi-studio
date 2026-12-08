import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
DUR = 43.5
N = int(SR * DUR)
rng = np.random.default_rng(7)

def t_arr(d): return np.arange(int(SR * d)) / SR
def add(buf, sig, at, gain=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[: j - i] * gain
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def note(m): return 440.0 * 2 ** ((m - 69) / 12)

music = np.zeros(N)
sfx = np.zeros(N)

BPM = 100
beat = 60 / BPM
bar = beat * 4

# drums
def kick():
    t = t_arr(0.35)
    f = 45 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def snare():
    t = t_arr(0.22)
    n = bp(rng.standard_normal(len(t)), 900, 6000) * np.exp(-t * 18)
    return n * 0.7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4
def hat():
    t = t_arr(0.05)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 80)

K, S, Hh = kick(), snare(), hat()
start_music = 2.9  # beat drops after the hook
t0 = start_music
while t0 < DUR:
    for b in range(4):
        tb = t0 + b * beat
        if b in (0, 2): add(music, K, tb, 0.9)
        if b == 2 and False: pass
        if b in (1, 3): add(music, S, tb, 0.45)
        add(music, Hh, tb, 0.18); add(music, Hh, tb + beat / 2, 0.12)
    add(music, K, t0 + 3.5 * beat, 0.5)
    t0 += bar

# bass + pad: Am - F - C - G
prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [67, 71, 74])]
t0, k = 0.0, 0
while t0 < DUR:
    root, chord = prog[k % 4]
    t = t_arr(bar)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (bar - t) / 0.3)
    pad = sum(np.sin(2 * np.pi * note(m) * t) + 0.3 * np.sin(2 * np.pi * note(m) * 2.003 * t) for m in chord)
    add(music, pad * env, t0, 0.05 if t0 < start_music else 0.07)
    if t0 >= start_music - 0.01:
        for b in range(4):
            tb = t_arr(beat * 0.9)
            bs = np.sin(2 * np.pi * note(root - 12) * tb) + 0.4 * np.sin(2 * np.pi * note(root) * tb)
            add(music, bs * np.exp(-tb * 3) * np.minimum(1, tb / 0.01), t0 + b * beat, 0.35)
    t0 += bar; k += 1

# riser into the drop
t = t_arr(1.5)
r = hp(rng.standard_normal(len(t)), 2000) * (t / 1.5) ** 2
add(music, r, start_music - 1.5, 0.25)

# --- sound effects ---
def whoosh(d=0.45):
    t = t_arr(d)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(n)
    seg = 512
    for i in range(0, len(n), seg):
        fc = 400 + 5000 * (i / len(n))
        out[i:i+seg] = bp(n[i:i+seg+256], fc, fc * 1.8)[:len(n[i:i+seg])]
    env = np.sin(np.pi * t / d) ** 2
    return out * env
def ding():  # SMS arrival
    out = np.zeros(int(SR * 0.6))
    for i, (m, at) in enumerate([(88, 0.0), (93, 0.12)]):
        t = t_arr(0.45)
        s = (np.sin(2 * np.pi * note(m) * t) + 0.3 * np.sin(2 * np.pi * note(m) * 3 * t)) * np.exp(-t * 9)
        a = int(at * SR); out[a:a+len(s)] += s[: len(out) - a]
    return out
def stamp():
    t = t_arr(0.3)
    thud = np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 40)) * t) * np.exp(-t * 14)
    crack = lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 35)
    return thud + crack * 0.6
def alarm():
    out = np.zeros(int(SR * 1.0))
    for k in range(3):
        t = t_arr(0.16)
        s = np.sign(np.sin(2 * np.pi * 880 * t)) * 0.4 * np.minimum(1, (0.16 - t) / 0.02)
        a = int(k * 0.28 * SR); out[a:a+len(s)] += lp(s, 3000)
    return out
def pop():
    t = t_arr(0.12)
    return np.sin(2 * np.pi * (300 + 900 * np.exp(-t * 50)) * t) * np.exp(-t * 30)

cuts = [0, 2.9, 9.3, 14.6, 20.0, 25.6, 30.45, 39.2]
stamps = [5.4, 11.72, 16.75, 22.05]
pops = [27.46, 28.5, 29.32, 29.9, 32.1, 33.24, 34.69, 36.0, 37.19]
add(sfx, stamp(), 1.15, 0.55)
for c in cuts[1:]:
    add(sfx, whoosh(), c - 0.25, 0.3)
for c in cuts[1:5]:
    add(sfx, ding(), c + 0.02, 0.22)
for st in stamps:
    add(sfx, stamp(), st, 0.6)
for p in pops:
    add(sfx, pop(), p, 0.22)
fade = np.ones(N); fl = int(SR * 2.0); fade[-fl:] = np.linspace(1, 0, fl)
music = lp(music, 9000) * fade
def w(name, x, peak):
    x = x / np.max(np.abs(x)) * peak
    wavfile.write(name, SR, (np.stack([x, x], 1) * 32767).astype(np.int16))
w("/home/claude/vid/music.wav", music, 0.6)
w("/home/claude/vid/sfx.wav", sfx, 0.6)
print("ok")
