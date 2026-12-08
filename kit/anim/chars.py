"""3D-look ('clay / toy') version of the Galerici Hikâyeleri characters.
Same API as the flat chars.py: draw_car / draw_cemil / draw_ahmet / make_bg / bubble / font ...
Each character state is rendered flat at 2x, thin outlines are replaced by soft dark edges,
every colour region gets a bevel + diffuse + specular shading, then cached as an RGBA sprite."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars_flat as F
from chars_flat import font, W, H, SKY, SKY2, GROUND, WHITE, INK, YEL, RED, GREEN, SKIN, SKIN_D, ellipse, bubble

LIGHT = np.array([-0.45, -0.65, 0.62]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)
SS = 2  # supersampling

def _shade_regions(rgba, strength=1.0):
    arr = np.array(rgba).astype(np.float32)
    rgb, a = arr[..., :3], arr[..., 3]
    solid = a > 0
    # 1) thin dark outlines -> soft occlusion edges
    ink = solid & (np.abs(rgb - np.array(INK, np.float32)).sum(-1) < 30)
    k = 27
    thick = cv2.dilate(cv2.erode(ink.astype(np.uint8), np.ones((k, k), np.uint8)), np.ones((k, k), np.uint8)) > 0
    thin = ink & ~thick
    if thin.any():
        src = rgb.astype(np.uint8).copy()
        filled = cv2.inpaint(src, thin.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
        rgb[thin] = filled[thin] * 0.62
        rim = thin & ~(cv2.dilate((solid & ~ink).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
        rgb[rim] = rgb[rim] * 0.5
        a[thin & (filled.sum(-1) < 5)] = 0
    out = rgb.copy()
    # 2) per colour region bevel shading
    key = (rgb[..., 0].astype(np.int32) // 6) * 10000 + (rgb[..., 1].astype(np.int32) // 6) * 100 + (rgb[..., 2].astype(np.int32) // 6)
    key[~solid] = -1
    edge_dark = np.zeros(a.shape, np.float32)
    for kv in np.unique(key):
        if kv < 0: continue
        m = (key == kv).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            if area < 30: continue
            pad = 4
            x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(m.shape[1], x + w + pad), min(m.shape[0], y + h + pad)
            mm = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
            filled = mm.copy()
            cnts, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(filled, cnts, -1, 1, thickness=-1)
            mm = mm.astype(np.float32)
            sig = float(np.clip(min(w, h) * 0.18, 2.0, 70.0))
            hgt = cv2.GaussianBlur(filled.astype(np.float32), (0, 0), sig)
            gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
            bump = 2.2 * sig
            nx, ny, nz = -gx * bump, -gy * bump, np.ones_like(gx)
            nl = np.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / nl, ny / nl, nz / nl
            diff = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
            spec = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** 14
            base = rgb[y0:y1, x0:x1]
            lum = base.mean(-1, keepdims=True) / 255.0
            shade = (0.58 + 0.55 * diff)[..., None]
            col = base * (1 + (shade - 1) * strength) + 255 * (0.28 * spec * (0.4 + 0.6 * lum.squeeze(-1)))[..., None] * strength
            sel = mm > 0
            out[y0:y1, x0:x1][sel] = col[sel]
    out = np.clip(out, 0, 255)
    res = np.dstack([out, a]).astype(np.uint8)
    return Image.fromarray(res, "RGBA")

_cache = {}
def _sprite(kind, key, w, h, ax, ay, draw_fn):
    k = (kind,) + key
    if k in _cache: return _cache[k]
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(big), ax * SS, ay * SS, SS)
    sh = _shade_regions(big)
    spr = sh.resize((w, h), Image.LANCZOS)
    _cache[k] = (spr, ax, ay)
    if len(_cache) > 1500: _cache.pop(next(iter(_cache)))
    return _cache[k]

_shadow_cache = {}
def _shadow(rx, ry, op=110):
    k = (rx, ry, op)
    if k not in _shadow_cache:
        im = Image.new("RGBA", (rx * 2 + 80, ry * 2 + 80), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([40, 40, 40 + 2 * rx, 40 + 2 * ry], fill=(0, 0, 0, op))
        _shadow_cache[k] = im.filter(ImageFilter.GaussianBlur(18))
    return _shadow_cache[k]

def _paste(d, spr, x, y):
    img = d._image
    base = Image.frombytes("RGB", img.size, bytes(img)) if not isinstance(img, Image.Image) else img
    return spr

def _target(d):
    # ImageDraw keeps a reference to the PIL image it draws on
    return d._image if isinstance(getattr(d, "_image", None), Image.Image) else None

def _put(d, spr, x, y):
    tgt = _target(d)
    tgt.paste(spr, (int(round(x)), int(round(y))), spr)

def _ground_shadow(d, cx, gy, rx, ry, op=110):
    sh = _shadow(int(rx), int(ry), op)
    _put(d, sh, cx - sh.width / 2, gy - sh.height / 2)

def q(v, n=7): return round(float(v) * (n - 1)) / (n - 1)

T = 0.0  # current time in seconds, set by the renderer each frame

def _put_xf(d, spr, ax, ay, x, y, sx=1.0, sy=1.0, rot=0.0):
    """paste sprite so that its anchor (ax, ay) lands on (x, y), with squash/stretch and rotation around the anchor"""
    if abs(sx - 1) > 1e-3 or abs(sy - 1) > 1e-3:
        nw, nh = max(1, int(spr.width * sx)), max(1, int(spr.height * sy))
        spr = spr.resize((nw, nh), Image.BILINEAR); ax, ay = ax * sx, ay * sy
    if abs(rot) > 0.05:
        big = Image.new("RGBA", (spr.width * 2, spr.height * 2), (0, 0, 0, 0))
        ox, oy = int(spr.width - ax), int(spr.height - ay)
        big.paste(spr, (ox, oy))
        spr = big.rotate(rot, resample=Image.BICUBIC, center=(spr.width, spr.height))
        ax, ay = spr.width / 2, spr.height / 2
    _put(d, spr, x - ax, y - ay)

# ---------------- characters ----------------
def draw_car(d, cx, cy, mouth=0.0, blink=False, look=0, s=1.0, mood="normal", shadow=True):
    s = round(s * 20) / 20
    mq = q(mouth, 5)
    w, h = int(680 * s) + 20, int(520 * s) + 20
    ax, ay = w / 2, int(290 * s) + 10
    spr, ax, ay = _sprite("car", (mq, bool(blink), int(look), s, mood), w, h, ax, ay,
                          lambda dd, x, y, k: F.draw_car(dd, x, y, mouth=mq, blink=blink, look=look, s=s * k, mood=mood))
    if shadow: _ground_shadow(d, cx, cy + 215 * s, 330 * s, 38 * s)
    talk = float(mouth)
    sy = 1 - 0.035 * talk + 0.008 * math.sin(T * 5.0)
    sx = 1 + 0.02 * talk
    rot = (1.6 * math.sin(T * 7.0)) * talk + 0.6 * math.sin(T * 1.3)
    gy = cy - ay + h - 10  # wheels on the ground
    _put_xf(d, spr, ax, h - 10, cx, gy, sx, sy, rot)

def draw_cemil(d, cx, base_y, mouth=0.0, blink=False, bounce=0.0, arm=0.0, s=1.0):
    mq, aq = q(mouth, 5), q(arm, 4)
    w, h = int(560 * s), int(820 * s)
    ax, ay = w / 2, int(790 * s)
    spr, ax, ay = _sprite("cemil", (mq, bool(blink), aq, s), w, h, ax, ay,
                          lambda dd, x, y, k: F.draw_cemil(dd, x, y, mouth=mq, blink=blink, bounce=0, arm=aq, s=s * k))
    _ground_shadow(d, cx, base_y + 5, 170 * s, 30 * s)
    br = math.sin(T * 2 * math.pi * 0.6)
    sy = 1 + 0.012 * br + 0.04 * mouth
    sx = 1 - 0.006 * br - 0.02 * mouth
    rot = 2.2 * math.sin(T * 4.1) * min(1, mouth * 2) + 0.8 * math.sin(T * 0.9)
    _put_xf(d, spr, ax, ay, cx, base_y - bounce * s * 0.4, sx, sy, rot)

def draw_ahmet(d, cx, base_y, mouth=0.0, blink=False, bounce=0.0, surprise=False, s=1.0):
    mq = q(mouth, 5)
    w, h = int(420 * s), int(860 * s)
    ax, ay = w / 2, int(840 * s)
    spr, ax, ay = _sprite("ahmet", (mq, bool(blink), bool(surprise), s), w, h, ax, ay,
                          lambda dd, x, y, k: F.draw_ahmet(dd, x, y, mouth=mq, blink=blink, bounce=0, surprise=surprise, s=s * k))
    _ground_shadow(d, cx, base_y + 5, 120 * s, 24 * s)
    br = math.sin(T * 2 * math.pi * 0.7 + 1.0)
    sy = 1 + 0.012 * br + 0.035 * mouth + (0.05 if surprise else 0)
    sx = 1 - 0.006 * br - 0.02 * mouth - (0.025 if surprise else 0)
    rot = -2.0 * math.sin(T * 4.6) * min(1, mouth * 2) - 0.8 * math.sin(T * 1.1 + 2)
    _put_xf(d, spr, ax, ay, cx, base_y - bounce * s * 0.5, sx, sy, rot)

# ---------------- background ----------------
def make_bg():
    flat = F.make_bg().convert("RGBA")
    arr = np.array(flat)
    # shade only the props (sign, posts, flags), not the big sky / ground areas
    props = Image.new("RGBA", flat.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(props)
    pd.rounded_rectangle([170, 560, 910, 700], radius=24, fill=(240, 180, 40), outline=INK, width=8)
    f = font("Black", 84); t = "CEMİL OTO"
    pd.text(((W - pd.textlength(t, font=f)) / 2, 578), t, font=f, fill=INK)
    big = props.resize((W * 1, H * 1))
    shaded = _shade_regions(big)
    # sky: soft radial glow; ground: perspective floor gradient + vignette
    out = flat.copy()
    g = np.array(out).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 500) / 500) ** 2))
    g[..., :3] += (glow[..., None] * np.array([40, 40, 60]))
    floor = yy > 1100
    t = np.clip((yy - 1100) / 820, 0, 1)
    g[..., :3][floor] = (np.array(GROUND, np.float32) * (1.25 - 0.55 * t[..., None]))[floor]
    for x in range(-200, W + 200, 260):  # perspective floor lines
        pass
    vig = 1 - 0.35 * np.clip(((xx - 540) / 760) ** 2 + ((yy - 960) / 1250) ** 2, 0, 1)
    g[..., :3] *= vig[..., None]
    out = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA")
    od = ImageDraw.Draw(out)
    for x in range(-600, W + 700, 180):
        od.line([(540 + (x - 540) * 0.25, 1100), (x, H)], fill=(80, 82, 94, 255), width=4)
    # flags with a little shading
    cols = [RED, YEL, GREEN, (90, 170, 255)]
    pts = [(x, 790 + 40 * math.sin(x / 1080 * math.pi)) for x in range(0, 1081, 10)]
    od.line(pts, fill=WHITE, width=4)
    for k, x in enumerate(range(30, 1080, 70)):
        y = 790 + 40 * math.sin(x / 1080 * math.pi)
        od.polygon([(x - 22, y), (x + 22, y), (x, y + 46)], fill=cols[k % 4])
        od.polygon([(x, y), (x + 22, y), (x, y + 46)], fill=tuple(int(c * 0.75) for c in cols[k % 4]))
    # sign posts + shaded sign + its shadow on the sky
    od.rectangle([243, 700, 257, 1100], fill=(40, 40, 52)); od.rectangle([823, 700, 837, 1100], fill=(40, 40, 52))
    sh = Image.new("RGBA", flat.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([190, 585, 930, 725], radius=24, fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(shaded)
    return out.convert("RGB")
