from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1080, 1920
F = "/usr/share/fonts/opentype/inter/InterDisplay-{}.otf"
def font(w, s): return ImageFont.truetype(F.format(w), s)

BG = (14, 16, 22)
RED = (255, 59, 59)
YEL = (255, 204, 0)
WHITE = (245, 245, 247)
GRAY = (150, 155, 165)
GREEN = (52, 211, 120)
OUT = "/home/claude/vid/frames"
os.makedirs(OUT, exist_ok=True)

def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if d.textlength(t, font=f) <= maxw:
                cur = t
            else:
                lines.append(cur); cur = word
        lines.append(cur)
    return lines

def text_block(d, x, y, text, f, fill, maxw, gap=1.18, center=False):
    for line in wrap(d, text, f, maxw):
        if center:
            lw = d.textlength(line, font=f)
            d.text(((W - lw) / 2, y), line, font=f, fill=fill)
        else:
            d.text((x, y), line, font=f, fill=fill)
        y += int(f.size * gap)
    return y

def warn_icon(d, cx, cy, size, color=YEL):
    h = size * 0.87
    d.polygon([(cx, cy - h/2), (cx - size/2, cy + h/2), (cx + size/2, cy + h/2)], fill=color)
    f = font("Black", int(size * 0.62))
    tw = d.textlength("!", font=f)
    d.text((cx - tw/2, cy - h/2 + size*0.22), "!", font=f, fill=BG)

def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # subtle top/bottom accent bars
    d.rectangle([0, 0, W, 14], fill=RED)
    return im, d

def label(d, y, text, color=RED):
    f = font("Black", 50)
    tw = d.textlength(text, font=f)
    pad = 28
    d.rounded_rectangle([(W - tw)/2 - pad, y, (W + tw)/2 + pad, y + 86], radius=43, fill=color)
    d.text(((W - tw)/2, y + 14), text, font=f, fill=BG if color == YEL else WHITE)

def sms_card(im, d, y, sender, body, link):
    x0, x1 = 90, 990
    # phone-like header
    d.rounded_rectangle([x0, y, x1, y + 760], radius=48, fill=(28, 31, 40))
    d.ellipse([x0 + 40, y + 40, x0 + 140, y + 140], fill=(70, 75, 90))
    fi = font("Bold", 46)
    initial = sender[0]
    iw = d.textlength(initial, font=fi)
    d.text((x0 + 90 - iw/2, y + 63), initial, font=fi, fill=WHITE)
    d.text((x0 + 170, y + 48), sender, font=font("Bold", 46), fill=WHITE)
    d.text((x0 + 170, y + 104), "SMS · şimdi", font=font("Medium", 34), fill=GRAY)
    # bubble
    fb = font("Medium", 44)
    lines = wrap(d, body, fb, 720)
    by = y + 190
    bh = len(lines) * 56 + 56 + 70
    d.rounded_rectangle([x0 + 40, by, x1 - 60, by + bh], radius=36, fill=(52, 56, 68))
    ty = by + 30
    for ln in lines:
        d.text((x0 + 80, ty), ln, font=fb, fill=WHITE); ty += 56
    d.text((x0 + 80, ty + 6), link, font=font("SemiBold", 44), fill=(90, 170, 255))
    lw = d.textlength(link, font=font("SemiBold", 44))
    d.line([x0 + 80, ty + 58, x0 + 80 + lw, ty + 58], fill=(90, 170, 255), width=3)
    im.info["pre"] = im.copy()
    # stamp
    stamp = Image.new("RGBA", (620, 150), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([6, 6, 614, 144], radius=20, outline=RED + (255,), width=10)
    fs = font("Black", 74)
    tw = sd.textlength("DOLANDIRICI", font=fs)
    sd.text(((620 - tw)/2, 28), "DOLANDIRICI", font=fs, fill=RED + (255,))
    stamp = stamp.rotate(-12, expand=True, resample=Image.BICUBIC)
    im.paste(stamp, (W - stamp.width - 150, y + 560), stamp)

def save(im, name): im.save(f"{OUT}/{name}.png")

# 1 hook
im, d = base()
warn_icon(d, W/2, 520, 260)
y = text_block(d, 0, 760, "BU SMS\nGELİRSE", font("Black", 150), WHITE, 960, gap=1.05, center=True)
save(im, "s1_0")
y = text_block(d, 0, y + 10, "SAKIN\nTIKLAMA!", font("Black", 150), RED, 960, gap=1.05, center=True)
text_block(d, 0, y + 50, "Dolandırıcıların en çok kullandığı 4 mesaj", font("SemiBold", 46), GRAY, 900, center=True)
save(im, "s1")

scams = [
    ("1 · KARGO TUZAĞI", "Kargo Bilgi",
     "Kargonuz adres eksikliği nedeniyle teslim edilemedi. 24 saat içinde güncellemezseniz iade edilecektir:",
     "kargo-teslim.***/adres",
     "Gerçek kargo firmaları ödeme ya da kart bilgisi için link atmaz."),
    ("2 · BANKA BLOKE", "Bankaniz",
     "Hesabınız güvenlik nedeniyle geçici olarak bloke edilmiştir. Kaldırmak için hemen giriş yapın:",
     "guvenli-giris.***/onay",
     "Banka asla şifreni ya da SMS kodunu sormaz."),
    ("3 · HEDİYE PUAN", "Puan Merkezi",
     "Tebrikler! Kartınıza 2.500 TL hediye puan tanımlandı. Bugün son gün, hemen kullanın:",
     "puan-kazan.***/al",
     "Bedava para için kart bilgisi istiyorsa tuzaktır."),
    ("4 · CEZA / BORÇ", "Bilgi Servisi",
     "Adınıza ödenmemiş ceza kaydı bulunmaktadır. Ödenmezse yasal işlem başlatılacaktır:",
     "borc-sorgu.***/ode",
     "Borcunu sadece resmi uygulamadan ya da e-Devlet'ten kontrol et."),
]
for i, (lab, sender, body, link, tip) in enumerate(scams, start=2):
    im, d = base()
    label(d, 230, lab)
    sms_card(im, d, 400, sender.replace("Bankaniz", "Bankanız"), body, link)
    d.rounded_rectangle([90, 1230, 990, 1236], radius=3, fill=(40, 44, 55))
    pre = im.info.pop("pre")
    # tip shown with stamp; pre-stamp frame has no stamp and no tip
    text_block(d, 0, 1280, tip, font("Bold", 54), YEL, 800, center=True)
    pd = ImageDraw.Draw(pre)
    save(pre, f"s{i}_0")
    save(im, f"s{i}")

# 6 common signs
im, d = base()
label(d, 230, "ORTAK NOKTALARI", YEL)
items = [("Acele ettirir", "“24 saat içinde”, “bugün son gün”"),
         ("Link içerir", "Garip, kısaltılmış adresler"),
         ("Bilgi ister", "Kart, şifre ya da SMS kodu"),
         ("Korkutur ya da sevindirir", "Ceza, bloke, hediye, ödül")]
y = 420
save(im, "s6_0")
for n, (t, s) in enumerate(items, 1):
    d.ellipse([110, y + 8, 170, y + 68], fill=RED)
    d.text((126, y + 6), "!", font=font("Black", 52), fill=WHITE)
    d.text((210, y), t, font=font("Black", 64), fill=WHITE)
    d.text((210, y + 84), s, font=font("Medium", 44), fill=GRAY)
    y += 230
    save(im, f"s6_{n}")

# 7 what to do
im, d = base()
label(d, 230, "NE YAPMALI?", GREEN)
items = ["Linke asla tıklama",
         "Uygulamayı kendin aç, oradan kontrol et",
         "Kimseyle SMS kodu paylaşma",
         "Numarayı engelle, mesajı sil",
         "Tıkladıysan: bankanı ara"]
y = 420
save(im, "s7_0")
for n, t in enumerate(items, 1):
    d.ellipse([110, y + 4, 174, y + 68], fill=GREEN)
    d.line([128, y + 38, 140, y + 52], fill=BG, width=9)
    d.line([140, y + 52, 160, y + 20], fill=BG, width=9)
    y = text_block(d, 210, y, t, font("Bold", 54), WHITE, 720, gap=1.15) + 74
    save(im, f"s7_{n}")

# 8 CTA
im, d = base()
y = text_block(d, 0, 620, "Bu videoyu\nailene gönder", font("Black", 120), WHITE, 960, gap=1.08, center=True)
text_block(d, 0, y + 30, "Annen, baban, büyüklerin\nen çok bu tuzaklara düşüyor.", font("SemiBold", 52), GRAY, 900, center=True)
label(d, y + 260, "TAKİP ET · DAHASI GELİYOR", YEL)
save(im, "s8")
print("ok")
