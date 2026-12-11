#!/usr/bin/env python3
"""Render screenshots/preview.png: the background with a mock boot menu (approximation of GRUB)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "theme", "bangladesh")
N = "/usr/share/fonts/truetype/noto/"
bg = Image.open(os.path.join(T, "background.png")).convert("RGBA")
W, H = bg.size


def box(prefix, x, y, w, h):
    p = {k: Image.open(os.path.join(T, f"{prefix}_{k}.png")).convert("RGBA") for k in
         "nw n ne w c e sw s se".split()}
    c = p["nw"].width
    layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    layer.paste(p["nw"], (x, y)); layer.paste(p["ne"], (x + w - c, y))
    layer.paste(p["sw"], (x, y + h - c)); layer.paste(p["se"], (x + w - c, y + h - c))
    layer.paste(p["n"].resize((w - 2 * c, c)), (x + c, y)); layer.paste(p["s"].resize((w - 2 * c, c)), (x + c, y + h - c))
    layer.paste(p["w"].resize((c, h - 2 * c)), (x, y + c)); layer.paste(p["e"].resize((c, h - 2 * c)), (x + w - c, y + c))
    layer.paste(p["c"].resize((w - 2 * c, h - 2 * c)), (x + c, y + c))
    bg.alpha_composite(layer)


mx, my, mw, mh = W // 2 - 380, int(H * .60), 760, int(H * .26)
box("menu", mx, my, mw, mh)
items = [("debian", "Debian GNU/Linux"), ("omarchy", "Omarchy"),
         ("debian", "Advanced options for Debian GNU/Linux"), ("uefi", "UEFI Firmware Settings")]
d = ImageDraw.Draw(bg)
reg, bold = ImageFont.truetype(N + "NotoSans-Regular.ttf", 22), ImageFont.truetype(N + "NotoSans-Bold.ttf", 26)
y = my + 16
for i, (ic, label) in enumerate(items):
    if i == 0:
        box("select", mx + 12, y, mw - 24, 52)
    bg.alpha_composite(Image.open(os.path.join(T, "icons", ic + ".png")).convert("RGBA").resize((36, 36)), (mx + 30, y + 8))
    f = bold if i == 0 else reg
    d.text((mx + 84, y + 26), label, font=f, fill="#ffffff" if i == 0 else "#f0ddd6", anchor="lm")
    y += 60
track = Image.new("RGBA", bg.size, (0, 0, 0, 0))
ImageDraw.Draw(track).rounded_rectangle((W // 2 - 300, int(H * .88), W // 2 + 300, int(H * .88) + 11), 5, fill=(255, 255, 255, 40))
bg.alpha_composite(track)
d.rounded_rectangle((W // 2 - 300, int(H * .88), W // 2 + 80, int(H * .88) + 11), 5, fill=(244, 42, 65))
s = ImageFont.truetype(N + "NotoSans-Regular.ttf", 18)
d.text((W // 2, int(H * .90) + 10), "Booting in 4 seconds", font=s, fill="#e8c9bd", anchor="mt")
d.text((W // 2, int(H * .95) + 10), "Up/Down  select      Enter  boot      e  edit entry      c  command line", font=s, fill="#9a8a84", anchor="mt")
os.makedirs(os.path.join(ROOT, "screenshots"), exist_ok=True)
bg.convert("RGB").save(os.path.join(ROOT, "screenshots", "preview.png"), optimize=True)
print("wrote screenshots/preview.png")
