import sys, os, subprocess, math, random
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *

FPS = 30
SR = 44100
GAP = 0.3
# (line id, speaker, shot, caption)
SCRIPT = [
    ("C1", "cemil", "wide", "Ahmet'im, bu araba kışa tam hazır! Kar, buz, vız gelir!"),
    ("A1", "ahmet", "wide", "Abi, bir çalıştırsana?"),
    ("C2", "cemil", "wide_shine", "Marş biraz nazlı... Sabah sporu yapıyor, ısınıyor!"),
    ("B1", "bidik", "close", "Psst... Akümle ben aynı yaştayız. İkimiz de yorgunuz."),
    ("B2", "bidik", "title", "Kışa hazırlık: üç kontrol!"),
    ("B3", "bidik", "tip1", "Marş ağır dönüyorsa ya da akü kutup başları beyazlaştıysa, aküyü test ettir!"),
    ("B4", "bidik", "tip2", "Silecek iz bırakıyorsa değiştir. Cam suyuna da kışlık sıvı koy!"),
    ("B5", "bidik", "tip3", "Antifriz seviyesine motor soğukken bak, donma derecesini ölçtür."),
    ("A2", "ahmet", "wide2", "Abi, cam suyu donmuş, silecek de kopmuş!"),
    ("C3", "cemil", "wide3", "O buz değil Ahmet'im, kış paketi! Benden hediye!"),
    ("B6", "bidik", "end", None),
]
END_HOLD = 1.6

# ---------- assemble voice + timeline ----------
clips, timeline, t = [], [], 0.25
for lid, spk, shot, cap in SCRIPT:
    sr, x = wavfile.read(f"lines/{lid}.wav")
    x = x.astype(np.float32) / 32768
    timeline.append(dict(id=lid, spk=spk, shot=shot, cap=cap, start=t, end=t + len(x) / SR, data=x))
    t += len(x) / SR + GAP
DUR = t - GAP + END_HOLD
N = int(DUR * SR)
voice = np.zeros(N, np.float32)
env = {s: np.zeros(int(DUR * FPS) + 2) for s in ("cemil", "ahmet", "bidik")}
for seg in timeline:
    i = int(seg["start"] * SR)
    voice[i:i + len(seg["data"])] += seg["data"]
    # per-frame loudness for lip sync
    hop = SR // FPS
    for k in range(0, len(seg["data"]), hop):
        rms = float(np.sqrt(np.mean(seg["data"][k:k + hop] ** 2) + 1e-12))
        fi = int((seg["start"] + k / SR) * FPS)
        env[seg["spk"]][fi] = rms
for s in env:  # normalise + smooth -> mouth opening 0..1
    e = env[s]
    e = np.clip((20 * np.log10(e + 1e-6) + 42) / 26, 0, 1)
    sm = np.copy(e)
    for i in range(1, len(e)):
        sm[i] = max(e[i], sm[i - 1] * 0.55)
    env[s] = sm
wavfile.write("voice_track.wav", SR, (np.clip(voice, -1, 1) * 32767).astype(np.int16))
with open("timeline.txt", "w") as f:
    for seg in timeline:
        f.write(f'{seg["id"]} {seg["shot"]} {seg["start"]:.2f} {seg["end"]:.2f}\n')
    f.write(f"DUR {DUR:.2f}\n")

# ---------- static pieces ----------
BG = make_bg()
def blur_bg():
    from PIL import ImageFilter, ImageEnhance
    b = BG.filter(ImageFilter.GaussianBlur(14))
    return ImageEnhance.Brightness(b).enhance(0.7)
BG_BLUR = blur_bg()
PANEL = (24, 26, 36)

def badge(d):
    f = font("Black", 38)
    txt = "GALERİCİ HİKÂYELERİ · BÖLÜM 14"
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([60, 70, 60 + w + 50, 140], radius=35, fill=YEL, outline=INK, width=5)
    d.text((85, 84), txt, font=f, fill=INK)

def heading(d, y, txt, col=YEL, size=88):
    lines = txt.split("\n")
    while max(d.textlength(ln, font=font("Black", size)) for ln in lines) > W - 140:
        size -= 4
    f = font("Black", size)
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2 + 5, y + 5), ln, font=f, fill=INK)
        d.text(((W - w) / 2, y), ln, font=f, fill=col)
        y += int(size * 1.1)
    return y

def sparkle(d, x, y, r, col=WHITE):
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25),
               (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=col)


def ease(x): return 1 - (1 - min(max(x, 0), 1)) ** 3


def music_note(d, x, y, s, col=YEL):
    d.ellipse([x - s * 0.55, y - s * 0.38, x + s * 0.35, y + s * 0.38], fill=col, outline=INK, width=4)
    d.line([x + s * 0.3, y, x + s * 0.3, y - s * 1.6], fill=col, width=max(4, int(s * 0.16)))
    d.polygon([(x + s * 0.3, y - s * 1.6), (x + s * 0.95, y - s * 1.2), (x + s * 0.95, y - s * 0.9), (x + s * 0.3, y - s * 1.25)], fill=col)


def pill(d, cx, y, lab, size=56, fill=YEL, fg=INK):
    f = font("Black", size)
    w = d.textlength(lab, font=f)
    d.rounded_rectangle([cx - w / 2 - 38, y, cx + w / 2 + 38, y + size * 1.75], radius=size, fill=fill, outline=INK, width=6)
    d.text((cx - w / 2, y + size * 0.3), lab, font=f, fill=fg)


def check(d, x, y, s, col=GREEN):
    d.line([(x - s, y), (x - s * 0.3, y + s * 0.7), (x + s, y - s * 0.8)], fill=col, width=int(s * 0.38))


def cross(d, x, y, s, col=RED):
    d.line([x - s, y - s, x + s, y + s], fill=col, width=int(s * 0.35))
    d.line([x - s, y + s, x + s, y - s], fill=col, width=int(s * 0.35))


BLUE_P = (90, 170, 255)
ORANGE_P = (255, 150, 60)
PURPLE_P = (180, 110, 230)
PAPER = (250, 248, 240)
TEAR = (120, 190, 255)
CONF = [RED, YEL, GREEN, BLUE_P, ORANGE_P, PURPLE_P]

def text_c(d, cx, y, txt, f, col, sh=4):
    w = d.textlength(txt, font=f)
    if sh: d.text((cx - w / 2 + sh, y + sh), txt, font=f, fill=INK)
    d.text((cx - w / 2, y), txt, font=f, fill=col)

def price_tag(d, cx, cy, s, top="SON FİYAT", price="500 BİN TL", slash=False, rot_shake=0.0, col=YEL):
    """A hanging price tag (rounded card with a hole and string)."""
    w, h = 400 * s, 210 * s
    x0, y0 = cx - w / 2 + rot_shake, cy - h / 2
    d.line([cx, y0 - 70 * s, cx + rot_shake, y0 + 30 * s], fill=INK, width=max(3, int(6 * s)))
    d.rounded_rectangle([x0 + 9 * s, y0 + 11 * s, x0 + w + 9 * s, y0 + h + 11 * s], radius=int(30 * s), fill=(15, 15, 22))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(30 * s), fill=col, outline=INK, width=6)
    d.ellipse([cx + rot_shake - 14 * s, y0 + 18 * s, cx + rot_shake + 14 * s, y0 + 46 * s], fill=(34, 40, 74), outline=INK, width=4)
    ft = font("Black", int(34 * s)); fp = font("Black", int(66 * s))
    text_c(d, cx + rot_shake, y0 + 58 * s, top, ft, INK, 0)
    text_c(d, cx + rot_shake, y0 + 104 * s, price, fp, INK, 0)
    if slash:
        d.line([x0 + 20 * s, y0 + h - 30 * s, x0 + w - 20 * s, y0 + 100 * s], fill=RED, width=int(14 * s))

def tear(d, x, y, r):
    d.polygon([(x, y - r * 1.6), (x - r * 0.9, y), (x + r * 0.9, y)], fill=TEAR)
    d.ellipse([x - r, y - r, x + r, y + r], fill=TEAR)

def listing_card(d, x, y, price, hi=False, k=0):
    """Tip 1: a phone-style listing card with car thumb + price."""
    w, h = 270, 380
    d.rounded_rectangle([x + 8, y + 10, x + w + 8, y + h + 10], radius=30, fill=(12, 12, 18))
    d.rounded_rectangle([x, y, x + w, y + h], radius=30, fill=PAPER, outline=INK, width=6)
    d.rounded_rectangle([x + 18, y + 20, x + w - 18, y + 160], radius=18, fill=(150, 205, 235), outline=INK, width=4)
    cx = x + w / 2
    body = [(122, 196, 186), (230, 120, 120), (240, 200, 90)][k % 3]
    d.rounded_rectangle([cx - 80, y + 70, cx + 80, y + 130], radius=22, fill=body, outline=INK, width=4)
    d.rounded_rectangle([cx - 50, y + 45, cx + 50, y + 85], radius=14, fill=body, outline=INK, width=4)
    for dx in (-48, 48):
        d.ellipse([cx + dx - 18, y + 115, cx + dx + 18, y + 151], fill=INK)
    fs = font("Bold", 30)
    d.text((x + 24, y + 180), "Aynı model", font=fs, fill=INK)
    d.text((x + 24, y + 218), "Aynı yıl", font=fs, fill=INK)
    fp = font("Black", 46)
    d.text((cx - d.textlength(price, font=fp) / 2, y + 285), price, font=fp, fill=RED if hi else (40, 140, 80))

def draw_market(d, cx, cy, t):
    """Tip 1: research comparable listings, know the average."""
    prices = [("455 BİN", False), ("470 BİN", False), ("460 BİN", False)]
    for k, (p, hi) in enumerate(prices):
        a = ease((t - 0.3 - k * 0.45) / 0.4)
        if a > 0.02:
            yy = cy - 300 + (1 - a) * 120
            listing_card(d, cx - 435 + k * 300, yy, p, hi, k)
    if t > 2.0:
        a = ease((t - 2.0) / 0.5)
        y = cy + 160
        d.rounded_rectangle([cx - 430, y, cx - 430 + 860 * a, y + 22], radius=11, fill=YEL, outline=INK, width=4)
        if a > 0.95:
            f = font("Black", 54)
            text_c(d, cx, y + 45, "ORTALAMA ≈ 460 BİN", f, WHITE)
    if t > 3.4:
        f2 = font("Bold", 34)
        lab = "(örnek rakamlar)"
        d.text((cx - d.textlength(lab, font=f2) / 2, cy + 255), lab, font=f2, fill=(190, 190, 205))
        pill(d, cx, cy + 310, "Ortalamayı bil!", 54, YEL)

def draw_flaws(d, cx, cy, t):
    """Tip 2: every documented flaw is a bargaining chip."""
    x0, y0, w = cx - 400, cy - 330, 800
    d.rounded_rectangle([x0 + 10, y0 + 12, x0 + w + 10, y0 + 500 + 12], radius=28, fill=(12, 12, 18))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 500], radius=28, fill=PAPER, outline=INK, width=8)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 80], radius=28, fill=(70, 80, 110), outline=INK, width=8)
    text_c(d, cx, y0 + 14, "EKSPERTİZ NOTLARI", font("Black", 46), WHITE, 0)
    rows = ["Boyalı parça", "Eski lastikler", "Bakımı gelmiş"]
    f = font("Bold", 48)
    for k, lab in enumerate(rows):
        if t > 0.4 + k * 0.55:
            yy = y0 + 120 + k * 120
            d.text((x0 + 50, yy), "• " + lab, font=f, fill=INK)
            a = ease((t - 0.7 - k * 0.55) / 0.35)
            if a > 0.05:
                bx = x0 + w - 170
                d.rounded_rectangle([bx, yy - 6, bx + 130 * a, yy + 66], radius=20, fill=GREEN, outline=INK, width=5)
                if a > 0.9:
                    fk = font("Black", 40)
                    d.text((bx + 22, yy + 6), "KOZ", font=fk, fill=INK)
    if t > 2.6:
        # price going down arrow
        a = ease((t - 2.6) / 0.6)
        ax = cx + 430
        d.line([ax, cy - 220, ax, cy - 220 + 300 * a], fill=INK, width=30)
        d.line([ax, cy - 220, ax, cy - 220 + 300 * a], fill=GREEN, width=18)
        if a > 0.9:
            d.polygon([(ax - 40, cy + 70), (ax + 40, cy + 70), (ax, cy + 130)], fill=GREEN, outline=INK)
    if t > 3.4:
        pill(d, cx, cy + 260, "Her kusur = pazarlık kozu", 48, GREEN)

def wallet(d, cx, cy, s):
    d.rounded_rectangle([cx - 150 * s + 8, cy - 100 * s + 10, cx + 150 * s + 8, cy + 100 * s + 10], radius=int(30 * s), fill=(12, 12, 18))
    d.rounded_rectangle([cx - 150 * s, cy - 100 * s, cx + 150 * s, cy + 100 * s], radius=int(30 * s), fill=(150, 95, 60), outline=INK, width=7)
    d.rounded_rectangle([cx - 135 * s, cy - 130 * s, cx + 100 * s, cy - 60 * s], radius=int(12 * s), fill=(110, 200, 130), outline=INK, width=5)
    d.rounded_rectangle([cx + 40 * s, cy - 35 * s, cx + 160 * s, cy + 35 * s], radius=int(20 * s), fill=(120, 75, 45), outline=INK, width=6)
    d.ellipse([cx + 75 * s, cy - 14 * s, cx + 103 * s, cy + 14 * s], fill=YEL, outline=INK, width=4)

def door(d, x, y, s, open_a):
    d.rectangle([x - 90 * s, y - 180 * s, x + 90 * s, y + 180 * s], fill=(40, 44, 60), outline=INK, width=6)
    d.rectangle([x - 80 * s, y - 170 * s, x + 80 * s, y + 170 * s], fill=(255, 236, 170))
    dw = 160 * s * (1 - 0.7 * open_a)
    d.polygon([(x - 80 * s, y - 170 * s), (x - 80 * s + dw, y - 170 * s + 25 * s * open_a),
               (x - 80 * s + dw, y + 170 * s - 25 * s * open_a), (x - 80 * s, y + 170 * s)], fill=(160, 100, 60), outline=INK)
    d.ellipse([x - 80 * s + dw - 30 * s, y - 8 * s, x - 80 * s + dw - 12 * s, y + 10 * s], fill=YEL, outline=INK, width=3)
    f = font("Black", int(34 * s))
    d.rounded_rectangle([x - 70 * s, y - 250 * s, x + 70 * s, y - 200 * s], radius=10, fill=GREEN, outline=INK, width=4)
    d.text((x - d.textlength("ÇIKIŞ", font=f) / 2, y - 246 * s), "ÇIKIŞ", font=f, fill=WHITE)

def draw_budget(d, cx, cy, t):
    """Tip 3: set your budget first; be ready to walk away."""
    a = ease((t - 0.2) / 0.5)
    if a > 0.02:
        wallet(d, cx - 230, cy - 160, 1.05 * a)
    if t > 0.9:
        f = font("Black", 60)
        d.text((cx + 20, cy - 290), "BÜTÇE:", font=f, fill=WHITE)
        d.text((cx + 20, cy - 215), "BELLİ", font=f, fill=YEL)
        check(d, cx + 330, cy - 175, 34)
    if t > 2.2:
        a2 = ease((t - 2.2) / 0.8)
        door(d, cx + 250, cy + 150, 1.0, a2)
        # little walking arrow
        xs = cx - 280 + 360 * a2
        curve_arrow(d, cx - 330, cy + 220, xs + 40, cy + 120, YEL)
    if t > 3.4:
        pill(d, cx, cy + 380, "Zorlanırsan kalkıp git!", 50, RED, WHITE)

def curve_arrow(d, x0, y0, x1, y1, col, w=14):
    pts = []
    for k in range(21):
        u = k / 20
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u * u))
    d.line(pts, fill=INK, width=w + 8)
    d.line(pts, fill=col, width=w)
    ax, ay = pts[-1]; bx, by = pts[-3]
    ang = math.atan2(ay - by, ax - bx)
    L = 44
    d.polygon([(ax + L * 0.6 * math.cos(ang), ay + L * 0.6 * math.sin(ang)),
               (ax + L * math.cos(ang + 2.4), ay + L * math.sin(ang + 2.4)),
               (ax + L * math.cos(ang - 2.4), ay + L * math.sin(ang - 2.4))], fill=col, outline=INK)

def trophy(d, cx, cy, s):
    d.pieslice([cx - 90 * s, cy - 150 * s, cx + 90 * s, cy + 30 * s], 0, 180, fill=YEL, outline=INK, width=6)
    d.rectangle([cx - 90 * s, cy - 150 * s, cx + 90 * s, cy - 60 * s], fill=YEL, outline=INK, width=6)
    for sd in (-1, 1):
        d.arc([cx + sd * 90 * s - 40 * s, cy - 130 * s, cx + sd * 90 * s + 40 * s, cy - 50 * s], 0, 360, fill=INK, width=int(12 * s))
    d.rectangle([cx - 18 * s, cy + 25 * s, cx + 18 * s, cy + 80 * s], fill=YEL, outline=INK, width=5)
    d.rounded_rectangle([cx - 70 * s, cy + 75 * s, cx + 70 * s, cy + 115 * s], radius=10, fill=(150, 95, 60), outline=INK, width=5)
    sparkle(d, cx - 30 * s, cy - 110 * s, 18 * s)

def confetti(d, tt, n=40, seed=7):
    rr = random.Random(seed)
    for k in range(n):
        x0 = rr.uniform(0, W); sp = rr.uniform(160, 320); ph = rr.uniform(0, H)
        y = (ph + tt * sp) % (H + 100) - 50
        x = x0 + 30 * math.sin(tt * 2 + k)
        c = CONF[k % len(CONF)]
        a = tt * 4 + k
        dx, dy = 14 * math.cos(a), 6 + 6 * abs(math.sin(a))
        d.polygon([(x - dx, y - dy), (x + dx, y - dy), (x + dx * 0.8, y + dy), (x - dx * 0.8, y + dy)], fill=c)
# ---------- frame renderer ----------
random.seed(3)
blink_times = {s: sorted(random.uniform(0, DUR) for _ in range(int(DUR / 2.6))) for s in ("cemil", "ahmet", "bidik")}
def blinking(s, tt):
    return any(0 <= tt - b < 0.12 for b in blink_times[s])

def seg_at(tt):
    cur = timeline[0]
    for seg in timeline:
        if tt >= seg["start"] - GAP * 0.5:
            cur = seg
    return cur

def ease(x): return 1 - (1 - min(max(x, 0), 1)) ** 3


# ---------- Bölüm 14: kışa hazırlık (akü, silecek, antifriz) · sezon 2 finali ----------
ICE = (190, 230, 255)
GLASS = (150, 205, 235)
COOL = (255, 110, 170)   # coolant colour (illustrative)
SNOW = (250, 252, 255)

def snow(d, tt, n=46, seed=12, ymax=H):
    rr = random.Random(seed)
    for k in range(n):
        x0 = rr.uniform(0, W); sp = rr.uniform(60, 150); ph = rr.uniform(0, ymax); r = rr.uniform(4, 10)
        y = (ph + tt * sp) % (ymax + 40) - 20
        x = x0 + 22 * math.sin(tt * 1.3 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=SNOW)

def flake(d, x, y, r, col=ICE, w=6):
    for k in range(3):
        a = math.radians(k * 60)
        dx, dy = r * math.cos(a), r * math.sin(a)
        d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=w)
        for sgn in (-1, 1):
            bx, by = x + sgn * dx * 0.6, y + sgn * dy * 0.6
            base = a if sgn > 0 else a + math.pi
            for t2 in (-0.7, 0.7):
                d.line([bx, by, bx + r * 0.3 * math.cos(base + t2), by + r * 0.3 * math.sin(base + t2)], fill=col, width=max(2, w - 2))

def battery(d, cx, cy, s, level=1.0, crust=0.0):
    w, h = 300 * s, 200 * s
    x0, y0 = cx - w / 2, cy - h / 2
    for tx, lab in ((-0.27, "+"), (0.27, "−")):
        px = cx + tx * w
        d.rounded_rectangle([px - 26 * s, y0 - 34 * s, px + 26 * s, y0 + 4], radius=int(8 * s), fill=(170, 170, 180), outline=INK, width=5)
        text_c(d, px, y0 + 18 * s, lab, font("Black", int(48 * s)), WHITE, 0)
        if crust > 0.02:  # white oxide crust on terminals
            rr = random.Random(int(px))
            for k in range(9):
                ox, oy = rr.uniform(-36, 36) * s, rr.uniform(-48, -10) * s
                r = rr.uniform(9, 17) * s * crust
                d.ellipse([px + ox - r, y0 + oy - r, px + ox + r, y0 + oy + r], fill=(245, 245, 240), outline=(200, 200, 205))
    d.rounded_rectangle([x0 + 9, y0 + 11, x0 + w + 9, y0 + h + 11], radius=int(22 * s), fill=(12, 12, 18))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(22 * s), fill=(60, 64, 80), outline=INK, width=6)
    # charge bar
    bx0, by0, bx1, by1 = x0 + 34 * s, y0 + 110 * s, x0 + w - 34 * s, y0 + 160 * s
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(12 * s), fill=(30, 32, 42), outline=INK, width=4)
    col = GREEN if level > 0.55 else (YEL if level > 0.3 else RED)
    if level > 0.03:
        d.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 6 + (bx1 - bx0 - 12) * level, by1 - 6], radius=int(8 * s), fill=col)
    text_c(d, cx, y0 + 30 * s, "AKÜ", font("Black", int(52 * s)), YEL, 3)

def draw_battery_tip(d, cx, cy, t):
    """Tip 1: slow cranking or white crust on terminals -> get the battery tested."""
    a = ease((t - 0.2) / 0.45)
    lvl = 0.9 - 0.6 * ease((t - 0.8) / 1.4)
    crust = ease((t - 1.6) / 0.6)
    if a > 0.02:
        battery(d, cx - 190, cy - 100 + (1 - a) * 120, 1.25, lvl, crust)
    if t > 0.8:
        flake(d, cx - 400, cy - 330, 46 + 6 * math.sin(t * 3))
    if t > 1.0:  # slow crank "RIR... RIR..."
        f = font("Black", 50)
        for k in range(3):
            if t > 1.0 + k * 0.35:
                d.text((cx + 120 + 12 * math.sin(t * 9 + k), cy - 320 + k * 90), "RIR...", font=f, fill=WHITE)
    if t > 2.0:
        # highlight the crust
        d.ellipse([cx - 420, cy - 300, cx + 40, cy - 150], outline=RED, width=8)
    if t > 2.6:
        check(d, cx + 210, cy + 130, 44)
        text_c(d, cx + 330, cy + 100, "TEST", font("Black", 56), GREEN, 3)
    if t > 3.0:
        pill(d, cx - 40, cy + 220, "Ağır marş + beyaz uç = TEST", 42, YEL)

def windshield(d, cx, cy, w, h, streak=0.0, iced=0.0):
    d.polygon([(cx - w / 2 + 9, cy + h / 2 + 11), (cx + w / 2 + 9, cy + h / 2 + 11), (cx + w * 0.38 + 9, cy - h / 2 + 11), (cx - w * 0.38 + 9, cy - h / 2 + 11)], fill=(12, 12, 18))
    d.polygon([(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2), (cx + w * 0.38, cy - h / 2), (cx - w * 0.38, cy - h / 2)], fill=GLASS, outline=INK)
    d.line([(cx - w / 2, cy + h / 2), (cx - w * 0.38, cy - h / 2), (cx + w * 0.38, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=INK, width=8)
    d.line([cx + w * 0.15, cy - h * 0.35, cx + w * 0.28, cy - h * 0.1], fill=WHITE, width=10)
    if streak > 0.02:  # streaks left behind by worn wiper
        px, py = cx, cy + h / 2 - 10
        for k, rr in enumerate((0.55, 0.7, 0.85)):
            R = h * rr
            pts = [(px + R * math.cos(math.radians(a)), py - R * math.sin(math.radians(a))) for a in range(165, 165 - int(150 * streak), -5)]
            if len(pts) > 1: d.line(pts, fill=(110, 140, 160), width=5)
    if iced > 0.02:
        rr = random.Random(4)
        for k in range(int(14 * iced)):
            x = cx + rr.uniform(-0.36, 0.36) * w; y = cy + rr.uniform(-0.35, 0.35) * h
            flake(d, x, y, rr.uniform(14, 26), WHITE, 4)

def wiper(d, px, py, L, ang, broken=False):
    ex, ey = px + L * math.cos(ang), py - L * math.sin(ang)
    d.line([px, py, ex, ey], fill=INK, width=16)
    d.line([px, py, ex, ey], fill=(70, 72, 84), width=8)
    d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=INK)
    if broken:  # rubber blade hanging off
        d.line([ex, ey, ex + 40, ey + 70], fill=INK, width=8)

def bottle(d, cx, cy, s, label, col, frozen=False):
    d.rounded_rectangle([cx - 80 * s + 8, cy - 110 * s + 10, cx + 80 * s + 8, cy + 120 * s + 10], radius=int(26 * s), fill=(12, 12, 18))
    d.rounded_rectangle([cx - 26 * s, cy - 150 * s, cx + 26 * s, cy - 100 * s], radius=int(8 * s), fill=(80, 84, 100), outline=INK, width=4)
    d.rounded_rectangle([cx - 80 * s, cy - 110 * s, cx + 80 * s, cy + 120 * s], radius=int(26 * s), fill=col, outline=INK, width=6)
    d.rounded_rectangle([cx - 68 * s, cy - 10 * s, cx + 68 * s, cy + 60 * s], radius=int(10 * s), fill=PAPER, outline=INK, width=3)
    fs = int(32 * s)
    while d.textlength(label, font=font("Black", fs)) > 124 * s: fs -= 2
    text_c(d, cx, cy + 25 * s - fs * 0.6, label, font("Black", fs), INK, 0)
    if frozen:
        d.rounded_rectangle([cx - 76 * s, cy - 106 * s, cx + 76 * s, cy - 20 * s], radius=int(20 * s), fill=WHITE)
        flake(d, cx, cy - 62 * s, 30 * s, (120, 190, 255), 5)

def draw_wiper_tip(d, cx, cy, t):
    """Tip 2: replace wipers that streak; use winter washer fluid."""
    a = ease((t - 0.1) / 0.4)
    if a < 0.02: return
    wy = cy - 170
    sw = ease((t - 0.5) / 1.4)
    windshield(d, cx, wy, 760 * a, 340 * a, streak=sw)
    ang = math.radians(165 - 150 * (0.5 - 0.5 * math.cos(math.pi * sw)))
    wiper(d, cx, wy + 160, 300 * a, ang)
    if 1.9 < t < 2.7:
        pill(d, cx, wy + 40, "İz bırakıyorsa değiştir!", 42, RED, WHITE)
    if t > 2.5:
        bottle(d, cx - 220, cy + 200, 0.85, "SADE SU", (160, 200, 230), frozen=True)
        cross(d, cx - 70, cy + 120, 36)
    if t > 3.0:
        bottle(d, cx + 220, cy + 200, 0.85, "KIŞLIK", (90, 150, 240))
        check(d, cx + 370, cy + 110, 40)

def draw_coolant_tip(d, cx, cy, t):
    """Tip 3: check coolant level when the engine is cold; have freeze protection measured."""
    a = ease((t - 0.2) / 0.45)
    if a > 0.02:
        x0, y0, w, h = cx - 400, cy - 300 + (1 - a) * 120, 330, 380
        d.rounded_rectangle([x0 + 9, y0 + 11, x0 + w + 9, y0 + h + 11], radius=40, fill=(12, 12, 18))
        d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=40, fill=(230, 232, 238), outline=INK, width=7)
        d.rounded_rectangle([x0 + w / 2 - 50, y0 - 50, x0 + w / 2 + 50, y0 + 6], radius=14, fill=YEL, outline=INK, width=5)
        lv = 0.55 * ease((t - 0.6) / 0.8)
        top = y0 + h - 20 - (h - 40) * lv
        if lv > 0.01:
            d.rounded_rectangle([x0 + 18, top, x0 + w - 18, y0 + h - 18], radius=26, fill=COOL)
        fl = font("Black", 34)
        for lab, fr in (("MAX", 0.72), ("MIN", 0.28)):
            yy = y0 + h - 20 - (h - 40) * fr
            d.line([x0 + w - 110, yy, x0 + w - 14, yy], fill=INK, width=6)
            d.text((x0 + w + 16, yy - 20), lab, font=fl, fill=WHITE)
        if t > 1.5:
            check(d, x0 + w + 60, y0 + h * 0.55, 30)
    if t > 1.2:  # cold engine thermometer
        tx, ty = cx + 300, cy - 300
        d.rounded_rectangle([tx - 24, ty, tx + 24, ty + 230], radius=24, fill=WHITE, outline=INK, width=6)
        d.ellipse([tx - 46, ty + 200, tx + 46, ty + 292], fill=(90, 170, 255), outline=INK, width=6)
        d.rectangle([tx - 11, ty + 160, tx + 11, ty + 215], fill=(90, 170, 255))
        text_c(d, tx, ty + 304, "MOTOR", font("Black", 36), WHITE, 3)
        text_c(d, tx, ty + 344, "SOĞUK", font("Black", 36), (120, 190, 255), 3)
    if t > 2.4:  # freeze-point tester
        a2 = ease((t - 2.4) / 0.4)
        bx, by = cx + 40, cy + 110
        d.rounded_rectangle([bx - 300 + 8, by + 8, bx + 300 + 8, by + 110 + 8], radius=30, fill=(12, 12, 18))
        d.rounded_rectangle([bx - 300, by, bx - 300 + 600 * a2, by + 110], radius=30, fill=(40, 44, 60), outline=INK, width=6)
        if a2 > 0.9:
            flake(d, bx - 230, by + 55, 34, ICE, 6)
            d.text((bx - 170, by + 26), "DONMA DERECESİ", font=font("Black", 46), fill=YEL)
    if t > 3.0:
        pill(d, cx, cy + 250, "Motor soğukken bak!", 46, YEL)

def key_icon(d, x, y, s):
    d.ellipse([x - 40 * s, y - 40 * s, x + 40 * s, y + 40 * s], fill=YEL, outline=INK, width=5)
    d.ellipse([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], fill=(34, 40, 74), outline=INK, width=3)
    d.rectangle([x + 36 * s, y - 10 * s, x + 150 * s, y + 10 * s], fill=YEL, outline=INK, width=4)
    for k in (100, 130):
        d.rectangle([x + k * s, y + 8 * s, x + (k + 14) * s, y + 32 * s], fill=YEL, outline=INK, width=3)

def gift_box(d, cx, cy, s, tt):
    d.rounded_rectangle([cx - 120 * s + 8, cy - 80 * s + 10, cx + 120 * s + 8, cy + 110 * s + 10], radius=14, fill=(12, 12, 18))
    d.rounded_rectangle([cx - 120 * s, cy - 80 * s, cx + 120 * s, cy + 110 * s], radius=14, fill=ICE, outline=INK, width=6)
    d.rectangle([cx - 18 * s, cy - 80 * s, cx + 18 * s, cy + 110 * s], fill=RED)
    d.rounded_rectangle([cx - 135 * s, cy - 120 * s, cx + 135 * s, cy - 70 * s], radius=12, fill=ICE, outline=INK, width=6)
    d.rectangle([cx - 18 * s, cy - 120 * s, cx + 18 * s, cy - 70 * s], fill=RED)
    for sd in (-1, 1):
        d.ellipse([cx + sd * 70 * s - 50 * s, cy - 170 * s, cx + sd * 70 * s + 50 * s, cy - 110 * s], outline=RED, width=int(16 * s))
    text_c(d, cx, cy + 20 * s, "KIŞ PAKETİ", font("Black", int(36 * s)), INK, 0)
    flake(d, cx - 160 * s, cy - 150 * s, 26 * s + 4 * math.sin(tt * 4), WHITE, 5)
    flake(d, cx + 170 * s, cy - 40 * s, 22 * s, WHITE, 5)

def frame(fi):
    tt = fi / FPS
    seg = seg_at(tt)
    shot, local = seg["shot"], tt - seg["start"]
    m = {s: float(env[s][min(fi, len(env[s]) - 1)]) for s in env}
    if shot.startswith("wide"):
        im = BG.copy(); d = ImageDraw.Draw(im)
        snow(d, tt, ymax=1100)
        idle = math.sin(tt * 3) * 6
        draw_cemil(d, 255, 1480, mouth=m["cemil"], blink=blinking("cemil", tt),
                   bounce=(idle + (14 * math.sin(tt * 9) if seg["spk"] == "cemil" else 0)),
                   arm=(0.6 + 0.4 * math.sin(tt * 5)) if seg["spk"] == "cemil" else 0.2)
        if shot == "wide3":  # nervous sweat drops
            for k in range(2):
                yy = 760 + ((local + k * 0.5) * 120) % 140
                xx = 370 + k * 30
                d.polygon([(xx, yy), (xx - 18, yy + 40), (xx + 18, yy + 40)], fill=TEAR)
                d.ellipse([xx - 18, yy + 22, xx + 18, yy + 58], fill=TEAR)
        draw_ahmet(d, 830, 1480, mouth=m["ahmet"], blink=blinking("ahmet", tt),
                   bounce=idle * 0.7 + (10 * abs(math.sin(tt * 8)) if seg["spk"] == "ahmet" else 0),
                   surprise=(shot == "wide2"))
        look = -1 if seg["spk"] == "cemil" else 1
        shake = 6 * math.sin(tt * 40) if shot == "wide_shine" and local > 0.3 else 0
        draw_car(d, 560 + shake, 1250, mouth=0.0, blink=blinking("bidik", tt), look=look, s=0.62,
                 mood="smug" if shot in ("wide2", "wide3") else ("tired" if shot == "wide_shine" else "normal"))
        if seg["id"] == "C1":
            for k, (dx, dy) in enumerate([(-190, 140), (190, 140), (-150, 60), (160, 80)]):
                sparkle(d, 560 + dx, 1250 + dy, 20 + 10 * math.sin(tt * 8 + k * 1.7), CONF[k % len(CONF)])
            if local > 0.4: pill(d, 560, 900, "KIŞA TAM HAZIR!", 44, GREEN)
        if seg["id"] == "A1" and local > 0.4:
            key_icon(d, 470, 960, 1.0 + 0.05 * math.sin(tt * 6))
            text_c(d, 700, 900, "?", font("Black", 80), YEL, 4)
        if shot == "wide_shine":
            battery(d, 560, 930, 0.55, level=0.18 + 0.05 * math.sin(tt * 5))
            f = font("Black", 46)
            for k in range(3):
                if local > 0.4 + k * 0.5:
                    d.text((300 + k * 170 + 6 * math.sin(tt * 11 + k), 1040 - 20 * k), "RIR..", font=f, fill=WHITE)
            if local > 1.6: pill(d, 560, 760, "SABAH SPORU?!", 42, (180, 90, 200))
        if shot == "wide2":
            windshield(d, 560, 600, 460, 200, iced=ease(local / 0.8))
            wiper(d, 560, 690, 200, math.radians(150), broken=True)
            if local > 1.0: pill(d, 560, 720, "DONMUŞ!", 40, (90, 170, 255), WHITE)
        if shot == "wide3":
            gift_box(d, 560, 900, 0.85 + 0.03 * math.sin(tt * 5), tt)
        tail = 300 if seg["spk"] == "cemil" else 820
        col = (120, 70, 170) if seg["spk"] == "cemil" else (60, 170, 110)
        if tt <= seg["end"] + 0.25:
            bubble(d, 70, 230, 940, seg["cap"], col, tail_x=tail)
    elif shot == "close":
        im = BG_BLUR.copy(); d = ImageDraw.Draw(im)
        snow(d, tt, n=30, seed=5)
        sc = 1.15 + 0.25 * ease(local / 0.5)
        draw_car(d, 540, 1150, mouth=m["bidik"], blink=blinking("bidik", tt), look=0, s=sc, mood="tired")
        if int(tt * 3) % 2: battery(d, 860, 640, 0.45, level=0.12)
        bubble(d, 70, 230, 940, seg["cap"], (122, 196, 186), tail_x=540)
    elif shot in ("title", "tip1", "tip2", "tip3"):
        im = Image.new("RGB", (W, H), PANEL); d = ImageDraw.Draw(im)
        for y in range(0, H, 6):  # subtle stripes
            if (y // 6) % 2: d.line([0, y, W, y], fill=(28, 30, 42))
        if shot == "title":
            snow(d, tt, n=26, seed=9)
            y = heading(d, 520, "KIŞA\nHAZIRLIK", WHITE, 120)
            lab_f = font("Black", 70)
            txt = "3 KONTROL"
            if local > 1.0:
                w = d.textlength(txt, font=lab_f)
                d.rounded_rectangle([(W - w) / 2 - 40, y + 60, (W + w) / 2 + 40, y + 170], radius=55, fill=YEL, outline=INK, width=6)
                d.text(((W - w) / 2, y + 74), txt, font=lab_f, fill=INK)
        elif shot == "tip1":
            heading(d, 330, "1 · AKÜ", YEL, 80)
            draw_battery_tip(d, 540, 800, local)
        elif shot == "tip2":
            heading(d, 330, "2 · SİLECEK", YEL, 80)
            draw_wiper_tip(d, 540, 800, local)
        else:
            heading(d, 330, "3 · ANTİFRİZ", YEL, 80)
            draw_coolant_tip(d, 540, 800, local)
        if seg["cap"] and shot != "title":
            bubble(d, 70, 1180, 940, seg["cap"], (122, 196, 186), tail_x=540, fsize=44)
        draw_car(d, 540, 1490, mouth=m["bidik"], blink=blinking("bidik", tt), look=0, s=0.42)
    else:  # end card · season finale
        im = BG_BLUR.copy(); d = ImageDraw.Draw(im)
        confetti(d, tt)
        wink = 0.3 < local < 0.9
        draw_car(d, 540, 1170, mouth=m["bidik"], blink=wink, look=0, s=1.2, mood="smug")
        y = heading(d, 230, "SEZON 2 FİNALİ!", WHITE, 76)
        y = heading(d, y + 20, "YARIN · YENİ SEZON:", YEL, 64)
        heading(d, y + 10, "Şasi numarası\neşleşiyor mu?", WHITE, 66)
        if local > 1.2:
            f = font("Black", 60)
            txt = "TAKİP ET · BÖLÜM 15"
            w = d.textlength(txt, font=f)
            d.rounded_rectangle([(W - w) / 2 - 36, 1530, (W + w) / 2 + 36, 1630], radius=50, fill=RED, outline=INK, width=6)
            d.text(((W - w) / 2, 1542), txt, font=f, fill=WHITE)
    badge(d)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for tt in [float(a) for a in sys.argv[2:]]:
            frame(int(tt * FPS)).resize((360, 640)).save(f"prev_{tt:.1f}.png")
        sys.exit()
    nf = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "tmp_video.mp4"], stdin=subprocess.PIPE)
    for fi in range(nf):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    print("frames", nf, "dur", DUR)
