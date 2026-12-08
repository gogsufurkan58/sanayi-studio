"""Original characters for the 'Galerici Hikayeleri' series (all drawn from simple shapes)."""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1080, 1920
F = "/usr/share/fonts/opentype/inter/InterDisplay-{}.otf"
def font(w, s): return ImageFont.truetype(F.format(w), s)

SKY = (34, 40, 74)
SKY2 = (52, 58, 104)
GROUND = (58, 60, 70)
WHITE = (245, 245, 247)
INK = (20, 20, 28)
YEL = (255, 204, 0)
RED = (255, 70, 70)
GREEN = (52, 211, 120)
SKIN = (241, 194, 150)
SKIN_D = (214, 160, 118)

def make_bg():
    im = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(im)
    for y in range(0, 1100, 8):  # simple vertical gradient
        t = y / 1100
        c = tuple(int(SKY[i] * (1 - t) + SKY2[i] * t) for i in range(3))
        d.rectangle([0, y, W, y + 8], fill=c)
    # showroom sign (fictional)
    d.rounded_rectangle([170, 560, 910, 700], radius=24, fill=(240, 180, 40), outline=INK, width=8)
    f = font("Black", 84)
    t = "CEMİL OTO"
    d.text(((W - d.textlength(t, font=f)) / 2, 578), t, font=f, fill=INK)
    d.line([250, 700, 250, 760], fill=INK, width=10)
    d.line([830, 700, 830, 760], fill=INK, width=10)
    # bunting flags
    cols = [RED, YEL, GREEN, (90, 170, 255)]
    pts = [(x, 790 + 40 * math.sin(x / 1080 * math.pi)) for x in range(0, 1081, 10)]
    d.line(pts, fill=WHITE, width=4)
    for k, x in enumerate(range(30, 1080, 70)):
        y = 790 + 40 * math.sin(x / 1080 * math.pi)
        d.polygon([(x - 22, y), (x + 22, y), (x, y + 46)], fill=cols[k % 4])
    # ground
    d.rectangle([0, 1100, W, H], fill=GROUND)
    for x in range(-200, W + 200, 260):
        d.polygon([(x, 1100), (x + 40, 1100), (x - 80, H), (x - 120, H)], fill=(66, 68, 78))
    return im

def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)

def draw_car(d, cx, cy, mouth=0.0, blink=False, look=0, s=1.0, mood="normal"):
    """Bıdık: a boxy little old sedan seen from the front. cx,cy = center of body."""
    def S(v): return v * s
    body = (122, 196, 186)
    dark = (78, 140, 132)
    # wheels
    for dx in (-210, 210):
        d.rounded_rectangle([cx + S(dx) - S(55), cy + S(110), cx + S(dx) + S(55), cy + S(230)], radius=S(26), fill=INK)
    # roof / windshield
    d.rounded_rectangle([cx - S(190), cy - S(260), cx + S(190), cy - S(60)], radius=S(50), fill=body, outline=INK, width=int(S(10)))
    d.rounded_rectangle([cx - S(150), cy - S(225), cx + S(150), cy - S(80)], radius=S(30), fill=(176, 222, 240), outline=INK, width=int(S(8)))
    d.line([cx + S(60), cy - S(200), cx + S(110), cy - S(110)], fill=WHITE, width=int(S(12)))
    # main body
    d.rounded_rectangle([cx - S(280), cy - S(90), cx + S(280), cy + S(170)], radius=S(60), fill=body, outline=INK, width=int(S(10)))
    # dents / patch (old car)
    d.ellipse([cx + S(170), cy + S(70), cx + S(240), cy + S(120)], fill=dark)
    d.rectangle([cx - S(250), cy + S(40), cx - S(195), cy + S(80)], fill=(200, 200, 200), outline=INK, width=int(S(4)))
    # headlight eyes
    for side in (-1, 1):
        ex = cx + side * S(170)
        ey = cy - S(10)
        ellipse(d, ex, ey, S(72), S(72), fill=WHITE, outline=INK, width=int(S(10)))
        if blink:
            d.line([ex - S(55), ey, ex + S(55), ey], fill=INK, width=int(S(12)))
        else:
            ellipse(d, ex + S(18) * look, ey + S(6), S(28), S(28), fill=INK)
            ellipse(d, ex + S(18) * look + S(9), ey - S(4), S(9), S(9), fill=WHITE)
        # eyelid: tired look
        if mood == "tired" and not blink:
            d.chord([ex - S(72), ey - S(72), ex + S(72), ey + S(72)], 180, 360, fill=body, outline=INK, width=int(S(10)))
        if mood == "smug" and not blink:
            d.line([ex - S(60), ey - S(90), ex + S(55), ey - S(70) if side > 0 else ey - S(105)], fill=INK, width=int(S(12)))
    # grille mouth
    mh = S(14) + S(70) * mouth
    d.rounded_rectangle([cx - S(100), cy + S(70), cx + S(100), cy + S(70) + mh], radius=S(16), fill=INK)
    if mouth > 0.25:
        d.rounded_rectangle([cx - S(60), cy + S(70) + mh * 0.55, cx + S(60), cy + S(70) + mh - S(6)], radius=S(12), fill=(230, 90, 100))
    # bumper + plate
    d.rounded_rectangle([cx - S(300), cy + S(155), cx + S(300), cy + S(195)], radius=S(18), fill=(150, 150, 160), outline=INK, width=int(S(8)))

def draw_cemil(d, cx, base_y, mouth=0.0, blink=False, bounce=0.0, arm=0.0, s=1.0):
    """Galerici Cemil: round, slick hair, sunglasses, big mustache, purple suit, gold chain."""
    def S(v): return v * s
    by = base_y - S(bounce)
    suit = (120, 70, 170)
    # legs
    d.rounded_rectangle([cx - S(90), by - S(170), cx - S(25), by], radius=S(20), fill=INK)
    d.rounded_rectangle([cx + S(25), by - S(170), cx + S(90), by], radius=S(20), fill=INK)
    # belly / body
    ellipse(d, cx, by - S(330), S(185), S(210), fill=suit, outline=INK, width=int(S(10)))
    d.polygon([(cx - S(55), by - S(520)), (cx + S(55), by - S(520)), (cx, by - S(380))], fill=WHITE, outline=INK)
    # gold chain
    d.arc([cx - S(70), by - S(560), cx + S(70), by - S(400)], 20, 160, fill=YEL, width=int(S(12)))
    ellipse(d, cx, by - S(402), S(18), S(18), fill=YEL, outline=INK, width=int(S(4)))
    # arms
    ang = -0.6 - 1.0 * arm
    ax, ay = cx + S(165), by - S(420)
    hx, hy = ax + S(150) * math.cos(ang), ay + S(150) * math.sin(ang) * -1 * -1
    hx, hy = ax + S(130), ay - S(130) * arm + S(60) * (1 - arm)
    d.line([ax, ay, hx, hy], fill=suit, width=int(S(52)))
    ellipse(d, hx, hy, S(32), S(32), fill=SKIN, outline=INK, width=int(S(6)))
    d.line([cx - S(165), by - S(420), cx - S(210), by - S(280)], fill=suit, width=int(S(52)))
    ellipse(d, cx - S(210), by - S(280), S(32), S(32), fill=SKIN, outline=INK, width=int(S(6)))
    # head
    hy0 = by - S(640)
    ellipse(d, cx, hy0, S(125), S(120), fill=SKIN, outline=INK, width=int(S(10)))
    # slick hair
    d.chord([cx - S(128), hy0 - S(126), cx + S(128), hy0 + S(40)], 190, 350, fill=INK)
    d.pieslice([cx - S(70), hy0 - S(150), cx + S(70), hy0 - S(60)], 180, 360, fill=INK)
    # sunglasses
    d.rounded_rectangle([cx - S(100), hy0 - S(35), cx - S(10), hy0 + S(20)], radius=S(14), fill=INK)
    d.rounded_rectangle([cx + S(10), hy0 - S(35), cx + S(100), hy0 + S(20)], radius=S(14), fill=INK)
    d.line([cx - S(10), hy0 - S(20), cx + S(10), hy0 - S(20)], fill=INK, width=int(S(8)))
    d.line([cx - S(85), hy0 - S(25), cx - S(55), hy0 - S(25)], fill=(110, 110, 130), width=int(S(6)))
    # mouth (under mustache)
    mh = S(8) + S(40) * mouth
    d.rounded_rectangle([cx - S(40), hy0 + S(55), cx + S(40), hy0 + S(55) + mh], radius=S(12), fill=(120, 30, 40))
    # mustache
    d.chord([cx - S(95), hy0 + S(25), cx + S(5), hy0 + S(85)], 180, 360, fill=INK)
    d.chord([cx - S(5), hy0 + S(25), cx + S(95), hy0 + S(85)], 180, 360, fill=INK)
    d.ellipse([cx - S(110), hy0 + S(40), cx - S(80), hy0 + S(64)], fill=INK)
    d.ellipse([cx + S(80), hy0 + S(40), cx + S(110), hy0 + S(64)], fill=INK)

def draw_ahmet(d, cx, base_y, mouth=0.0, blink=False, bounce=0.0, surprise=False, s=1.0):
    """Ahmet: lanky young guy, red cap, big hopeful eyes, green t-shirt."""
    def S(v): return v * s
    by = base_y - S(bounce)
    shirt = (60, 170, 110)
    d.rounded_rectangle([cx - S(60), by - S(250), cx - S(12), by], radius=S(16), fill=(50, 70, 120))
    d.rounded_rectangle([cx + S(12), by - S(250), cx + S(60), by], radius=S(16), fill=(50, 70, 120))
    d.rounded_rectangle([cx - S(95), by - S(560), cx + S(95), by - S(230)], radius=S(50), fill=shirt, outline=INK, width=int(S(10)))
    d.line([cx - S(90), by - S(500), cx - S(140), by - S(330)], fill=shirt, width=int(S(40)))
    d.line([cx + S(90), by - S(500), cx + S(140), by - S(330)], fill=shirt, width=int(S(40)))
    ellipse(d, cx - S(140), by - S(325), S(26), S(26), fill=SKIN, outline=INK, width=int(S(6)))
    ellipse(d, cx + S(140), by - S(325), S(26), S(26), fill=SKIN, outline=INK, width=int(S(6)))
    d.rectangle([cx - S(22), by - S(600), cx + S(22), by - S(550)], fill=SKIN)
    hy0 = by - S(700)
    ellipse(d, cx, hy0, S(105), S(115), fill=SKIN, outline=INK, width=int(S(10)))
    # cap
    d.chord([cx - S(108), hy0 - S(125), cx + S(108), hy0 + S(10)], 180, 360, fill=RED, outline=INK, width=int(S(8)))
    d.rounded_rectangle([cx - S(10), hy0 - S(70), cx + S(170), hy0 - S(45)], radius=S(12), fill=RED, outline=INK, width=int(S(8)))
    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * S(42), hy0 + S(10)
        r = S(30) if surprise else S(24)
        if blink:
            d.line([ex - S(22), ey, ex + S(22), ey], fill=INK, width=int(S(8)))
        else:
            ellipse(d, ex, ey, r, r + S(4), fill=WHITE, outline=INK, width=int(S(6)))
            ellipse(d, ex, ey + S(4), S(11), S(11), fill=INK)
            ellipse(d, ex + S(4), ey, S(4), S(4), fill=WHITE)
    # brows
    lift = S(18) if surprise else 0
    d.line([cx - S(65), hy0 - S(32) - lift, cx - S(22), hy0 - S(38) - lift], fill=INK, width=int(S(8)))
    d.line([cx + S(22), hy0 - S(38) - lift, cx + S(65), hy0 - S(32) - lift], fill=INK, width=int(S(8)))
    # mouth
    if mouth < 0.15 and not surprise:
        d.arc([cx - S(32), hy0 + S(35), cx + S(32), hy0 + S(80)], 20, 160, fill=INK, width=int(S(7)))
    else:
        mh = S(10) + S(40) * max(mouth, 0.5 if surprise else 0)
        ellipse(d, cx, hy0 + S(65), S(22), mh / 2 + S(4), fill=(120, 30, 40), outline=INK, width=int(S(5)))

def bubble(d, x, y, w, text, who_col, tail_x=None, fsize=50):
    f = font("Bold", fsize)
    words, lines, cur = text.split(" "), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= w - 60: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur)
    h = len(lines) * int(fsize * 1.2) + 50
    d.rounded_rectangle([x, y, x + w, y + h], radius=34, fill=WHITE, outline=who_col, width=8)
    if tail_x is not None:
        d.polygon([(tail_x - 25, y + h - 4), (tail_x + 25, y + h - 4), (tail_x, y + h + 45)], fill=WHITE)
        d.line([(tail_x - 25, y + h), (tail_x, y + h + 45), (tail_x + 25, y + h)], fill=who_col, width=8)
    ty = y + 25
    for ln in lines:
        d.text((x + (w - d.textlength(ln, font=f)) / 2, ty), ln, font=f, fill=INK)
        ty += int(fsize * 1.2)
    return h
