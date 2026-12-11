#!/usr/bin/env python3
"""
Generate every asset of the Bangladesh GRUB theme into ../theme/bangladesh/

Background: a dusk view of the National Martyrs' Memorial (Jatiyo Smriti
Soudho, Savar), drawn procedurally — seven folded triangular planes in front
of the red sun of the flag, mirrored in the reflecting pool.

Requires: Python 3, Pillow (with libraqm for Bengali text), Noto fonts,
grub-mkfont (only with --fonts).
    python3 tools/build.py            # images + icons
    python3 tools/build.py --fonts    # also regenerate the .pf2 fonts
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
HZ = 610                                   # horizon / pool edge
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "theme", "bangladesh")
os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)

GREEN = (0, 106, 78)
RED = (244, 42, 65)
FONT_DIRS = ["/usr/share/fonts/truetype/noto/", "/usr/share/fonts/noto/",
             "/usr/share/fonts/google-noto/", "/usr/share/fonts/TTF/"]


def font_path(name):
    for d in FONT_DIRS:
        if os.path.exists(d + name):
            return d + name
    sys.exit(f"font {name} not found (install Noto fonts)")


def font(name, size, raqm=False):
    kw = {"layout_engine": ImageFont.Layout.RAQM} if raqm else {}
    return ImageFont.truetype(font_path(name), size, **kw)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def vgradient(w, h, stops):
    """stops: [(pos 0..1, rgb), ...] -> RGB image"""
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / (h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                px[0, y] = lerp(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
                break
    return col.resize((w, h))


def radial(size, color, alpha, falloff=2.0):
    """soft round glow, returns RGBA of size x size"""
    m = Image.new("L", (size, size))
    px = m.load()
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            d = min(1.0, math.hypot(x - c, y - c) / c)
            px[x, y] = int(alpha * (1 - d) ** falloff)
    g = Image.new("RGBA", (size, size), color + (0,))
    g.putalpha(m)
    return g


# ======================================================================
#  SKY
# ======================================================================
sky = vgradient(W, HZ, [(0.00, (1, 14, 12)), (0.35, (3, 42, 33)),
                        (0.70, (40, 58, 44)), (0.88, (150, 62, 48)),
                        (1.00, (236, 120, 70))]).convert("RGBA")

random.seed(1971)
stars = Image.new("RGBA", (W, HZ), (0, 0, 0, 0))
sd = ImageDraw.Draw(stars)
for _ in range(320):
    x, y = random.randrange(W), int(random.random() ** 1.6 * HZ * 0.62)
    r = random.choice([0.8, 1, 1, 1.4, 2])
    a = int(random.randrange(40, 200) * (1 - y / (HZ * 0.7)))
    sd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 244, 220, max(0, a)))
sky = Image.alpha_composite(sky, stars)

# the sun of the flag, sitting low behind the memorial
SUN_X, SUN_Y, SUN_R = W // 2, 400, 205
glow = radial(1100, (255, 90, 70), 150, 2.2)
sky.alpha_composite(glow, (SUN_X - 550, SUN_Y - 550))
sun = Image.new("RGBA", (SUN_R * 4, SUN_R * 4), (0, 0, 0, 0))
sdraw = ImageDraw.Draw(sun)
for i in range(SUN_R * 2, 0, -1):                     # subtle vertical shading
    t = i / (SUN_R * 2)
    sdraw.ellipse((SUN_R * 2 - i, SUN_R * 2 - i, SUN_R * 2 + i, SUN_R * 2 + i),
                  fill=lerp((255, 120, 90), RED, t ** 0.6) + (255,))
sun = sun.resize((SUN_R * 2, SUN_R * 2), Image.LANCZOS)
sky.alpha_composite(sun, (SUN_X - SUN_R, SUN_Y - SUN_R))

# thin cloud streaks crossing the sun
clouds = Image.new("RGBA", (W, HZ), (0, 0, 0, 0))
cd = ImageDraw.Draw(clouds)
for y, x0, x1, a in [(352, 600, 1080, 45), (470, 1060, 1560, 40), (520, 420, 900, 35)]:
    cd.ellipse((x0, y, x1, y + 14), fill=(70, 22, 28, a))
sky = Image.alpha_composite(sky, clouds.filter(ImageFilter.GaussianBlur(6)))

# birds
bd = ImageDraw.Draw(sky)
for bx, by, s in [(1390, 175, 13), (1425, 160, 9), (1450, 196, 11), (1490, 182, 7),
                  (470, 230, 9), (500, 245, 7)]:
    bd.line([(bx - s, by - s * 0.45), (bx - s * 0.4, by - s * 0.1), (bx, by)],
            fill=(10, 16, 14, 230), width=2, joint="curve")
    bd.line([(bx, by), (bx + s * 0.4, by - s * 0.1), (bx + s, by - s * 0.45)],
            fill=(10, 16, 14, 230), width=2, joint="curve")

# ======================================================================
#  LANDSCAPE: tree line + memorial
# ======================================================================
land = Image.new("RGBA", (W, HZ), (0, 0, 0, 0))
ld = ImageDraw.Draw(land)
random.seed(52)
TREE = (6, 22, 17, 255)
x = -40
while x < W + 40:                                     # rounded tree canopy
    r = random.randint(16, 46)
    near_center = abs(x - W / 2) < 430
    top = HZ - random.randint(18, 60) - (0 if near_center else random.randint(0, 40))
    ld.ellipse((x - r, top - r, x + r, top + r), fill=TREE)
    x += random.randint(14, 34)
ld.rectangle((0, HZ - 42, W, HZ), fill=TREE)
for px_ in range(0, W, 140):                          # a few tall palms
    if abs(px_ - W / 2) < 520 or random.random() < 0.45:
        continue
    tx, th = px_ + random.randint(-30, 30), random.randint(110, 170)
    ld.line([(tx, HZ - 30), (tx + 6, HZ - th)], fill=TREE, width=5)
    for ang in range(0, 360, 40):
        a = math.radians(ang + random.randint(-10, 10))
        ld.line([(tx + 6, HZ - th), (tx + 6 + math.cos(a) * 46, HZ - th + abs(math.sin(a)) * 22 - 8)],
                fill=TREE, width=4)

# --- Jatiyo Smriti Soudho: 7 folded triangular planes, tallest at the back ---
MX = W // 2
BASE = HZ - 26                                         # top of the plinth
PLANES = 7
for i in range(PLANES):                                # back (0) -> front (6)
    t = i / (PLANES - 1)
    h = int(470 - 300 * t ** 0.85)                     # 470 .. 170 px
    hw = int(58 + 270 * t ** 1.15)                     # half width 58 .. 328
    apex = (MX, BASE - h)
    bl, br = (MX - hw, BASE), (MX + hw, BASE)
    ridge = (MX, BASE)
    shade = 1 - t * 0.55
    lit = lerp((14, 30, 26), (58, 46, 44), shade)      # warm side catching the sky
    dark = lerp((4, 12, 10), (16, 18, 18), shade)
    ld.polygon([apex, bl, ridge], fill=lit + (255,))
    ld.polygon([apex, ridge, br], fill=dark + (255,))
    # rim light from the sun on the outer edges
    ld.line([apex, bl], fill=(255, 140, 100, 150 - i * 12), width=2)
    ld.line([apex, br], fill=(255, 110, 90, 110 - i * 10), width=2)
    ld.line([apex, ridge], fill=(255, 150, 110, 40), width=1)
# plinth and steps
ld.rectangle((MX - 380, BASE, MX + 380, HZ - 12), fill=(10, 22, 18, 255))
ld.rectangle((MX - 420, HZ - 12, MX + 420, HZ), fill=(16, 30, 25, 255))
ld.line([(MX - 380, BASE), (MX + 380, BASE)], fill=(255, 150, 110, 80), width=2)

sky = Image.alpha_composite(sky, land)

# ======================================================================
#  REFLECTING POOL
# ======================================================================
bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
bg.paste(sky, (0, 0))
PH = H - HZ
refl = sky.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, W, PH))
rip = Image.new("RGBA", (W, PH))
for y in range(PH):                                    # horizontal ripple, growing with depth
    k = y / PH
    off = int(math.sin(y * 0.21) * (1 + 7 * k) + math.sin(y * 0.047) * 3 * k)
    rip.paste(refl.crop((0, y, W, y + 1)), (off, y))
rip = rip.filter(ImageFilter.GaussianBlur(1.2))
water = vgradient(W, PH, [(0, (16, 30, 26)), (1, (1, 10, 8))]).convert("RGBA")
fade = vgradient(1, PH, [(0, (150, 150, 150)), (0.6, (70, 70, 70)), (1, (25, 25, 25))]).convert("L").resize((W, PH))
water.paste(rip, (0, 0), fade)
spark = Image.new("RGBA", (W, PH), (0, 0, 0, 0))
wd = ImageDraw.Draw(spark)
random.seed(7)
for _ in range(110):                                   # sun glitter on the water
    y = int(random.random() ** 1.5 * PH * 0.8)
    cx = SUN_X + random.gauss(0, 70 + y * 0.35)
    ln = random.randint(6, 34)
    wd.line([(cx - ln, y), (cx + ln, y)], fill=(255, 130, 100, random.randint(25, 90)), width=1)
water = Image.alpha_composite(water, spark.filter(ImageFilter.GaussianBlur(0.6)))
bg.paste(water, (0, HZ))
ImageDraw.Draw(bg).line([(0, HZ), (W, HZ)], fill=(255, 160, 120, 60), width=1)

# vignette
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(60):
    a = int(170 * (1 - i / 60) ** 2)
    vd.rectangle((i * 6, i * 4, W - i * 6, H - i * 4), outline=a, width=6)
bg = Image.alpha_composite(bg, Image.merge("RGBA", (Image.new("L", (W, H)),) * 3 + (vig.filter(ImageFilter.GaussianBlur(30)),)))

# ======================================================================
#  CAPTION
# ======================================================================
td = ImageDraw.Draw(bg)
BN = font("NotoSansBengali-Regular.ttf", 30, raqm=True)
EN = font("NotoSans-Regular.ttf", 15)


def centered(text, f, y, fill):
    w = td.textlength(text, font=f)
    td.text(((W - w) / 2 + 1, y + 2), text, font=f, fill=(0, 0, 0, 150))
    td.text(((W - w) / 2, y), text, font=f, fill=fill)


centered("জাতীয় স্মৃতিসৌধ", BN, 26, (255, 236, 225, 235))
centered("N A T I O N A L   M A R T Y R S '   M E M O R I A L   ·   S A V A R", EN, 76, (240, 200, 185, 170))
td.rectangle((W / 2 - 90, 104, W / 2, 106), fill=GREEN + (255,))
td.rectangle((W / 2, 104, W / 2 + 90, 106), fill=RED + (255,))

bg.convert("RGB").save(os.path.join(OUT, "background.png"), optimize=True)


# ======================================================================
#  WIDGET PIXMAPS
# ======================================================================
def nine(prefix, fill, border, radius=14, size=48, outline_w=2):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, size - 1, size - 1), radius, fill=fill,
                                          outline=border, width=outline_w)
    c = radius + 2
    for k, b in {"nw": (0, 0, c, c), "n": (c, 0, size - c, c), "ne": (size - c, 0, size, c),
                 "w": (0, c, c, size - c), "c": (c, c, size - c, size - c), "e": (size - c, c, size, size - c),
                 "sw": (0, size - c, c, size), "s": (c, size - c, size - c, size),
                 "se": (size - c, size - c, size, size)}.items():
        img.crop(b).save(os.path.join(OUT, f"{prefix}_{k}.png"))


nine("menu", (2, 18, 14, 165), (255, 140, 110, 70))
nine("select", (244, 42, 65, 215), (255, 150, 150, 255), radius=10)
nine("term", (2, 16, 12, 238), (60, 160, 120, 160))


def bar(prefix, fill):
    img = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, 23, 11), 5, fill=fill)
    for k, b in {"w": (0, 0, 6, 12), "c": (6, 0, 18, 12), "e": (18, 0, 24, 12)}.items():
        img.crop(b).save(os.path.join(OUT, f"{prefix}_{k}.png"))


bar("progress_bg", (255, 255, 255, 40))
bar("progress_hl", RED + (255,))


# ======================================================================
#  ICONS  (monograms, one file per GRUB --class)
# ======================================================================
def icon(names, ring, letter, fg=(255, 255, 255)):
    S = 192
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((8, 8, S - 8, S - 8), fill=ring)
    d.ellipse((22, 22, S - 22, S - 22), outline=(255, 255, 255, 90), width=4)
    f = font("NotoSans-Bold.ttf", 92 if len(letter) == 1 else 64)
    bb = d.textbbox((0, 0), letter, font=f)
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], (S - (bb[3] - bb[1])) / 2 - bb[1]), letter, font=f, fill=fg)
    small = img.resize((48, 48), Image.LANCZOS)
    for n in names.split():
        small.save(os.path.join(OUT, "icons", n + ".png"))


def omarchy_icon():
    """Omarchy: dark tile, square-ish 'O' ring in Tokyo-Night blue."""
    S = 192
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, S - 8, S - 8), 40, fill=(26, 27, 38, 255), outline=(122, 162, 247, 255), width=6)
    d.rounded_rectangle((50, 50, S - 50, S - 50), 26, outline=(122, 162, 247, 255), width=20)
    d.rounded_rectangle((84, 84, S - 84, S - 84), 6, fill=(187, 154, 247, 255))  # violet core
    img.resize((48, 48), Image.LANCZOS).save(os.path.join(OUT, "icons", "omarchy.png"))


omarchy_icon()
icon("debian", (255, 255, 255, 255), "D", fg=(200, 20, 60))
icon("ubuntu kubuntu xubuntu", (233, 84, 32, 255), "U")
icon("linuxmint mint", (135, 207, 62, 255), "M")
icon("fedora", (60, 110, 180, 255), "F")
icon("arch", (23, 147, 209, 255), "A")
icon("manjaro", (53, 191, 92, 255), "M")
icon("endeavouros", (127, 63, 191, 255), "E")
icon("opensuse suse", (115, 186, 37, 255), "S")
icon("pop pop-os", (72, 185, 199, 255), "P")
icon("elementary", (40, 40, 48, 255), "e")
icon("zorin", (21, 166, 240, 255), "Z")
icon("kali", (37, 120, 200, 255), "K")
icon("gentoo", (84, 72, 122, 255), "G")
icon("void", (71, 128, 97, 255), "V")
icon("nixos", (82, 119, 195, 255), "N")
icon("centos rhel rocky almalinux", (160, 30, 40, 255), "R")
icon("windows windows10 windows11", (0, 120, 212, 255), "W")
icon("macosx macos", (160, 160, 170, 255), "X")
icon("memtest", (110, 110, 120, 255), "M")
icon("efi uefi", (90, 90, 100, 255), "U")
icon("recovery", (210, 150, 40, 255), "R")
icon("os unknown", GREEN + (255,), "?")
icon("gnu-linux linux", GREEN + (255,), "L")

# ======================================================================
#  FONTS (optional)
# ======================================================================
if "--fonts" in sys.argv:
    for src, size, out in [("NotoSans-Regular.ttf", 18, "noto_sans_regular_18"),
                           ("NotoSans-Regular.ttf", 22, "noto_sans_regular_22"),
                           ("NotoSans-Bold.ttf", 26, "noto_sans_bold_26"),
                           ("NotoSansMono-Regular.ttf", 16, "noto_sans_mono_16")]:
        subprocess.run(["grub-mkfont", "-s", str(size), "-o", os.path.join(OUT, out + ".pf2"),
                        font_path(src)], check=True)

print("theme assets written to", OUT)
