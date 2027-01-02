#!/usr/bin/env python3
"""Generate Clot mascot reference images.

Outputs:
  media/clot/clot-reference-sheet.png  — 1600x900 character sheet
  media/clot/clot-portrait.png         — 1024x1024 avatar/portrait
  media/clot/clot-poses.png            — 1600x900 pose sheet
"""
from __future__ import annotations

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from make_sprite import draw_sprite  # noqa: E402

FONT_DIR = os.path.join(ROOT, "media", "fonts")
F_NOS = os.path.join(FONT_DIR, "Nosifer-Regular.ttf")
F_CREEP = os.path.join(FONT_DIR, "Creepster-Regular.ttf")
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

OUT_DIR = os.path.join(ROOT, "media", "clot")
os.makedirs(OUT_DIR, exist_ok=True)

BG_TOP = (8, 3, 5)
BG_MID = (74, 9, 13)
RED = (255, 77, 77)
DEEP_RED = (190, 24, 32)
PINK = (255, 150, 150)
SKIN = (242, 207, 186)
VISOR = (18, 18, 26)
CYAN = (214, 246, 255)
PANTS = (30, 30, 42)
SHOE = (238, 238, 246)
LAPTOP = (42, 42, 56)
SCREEN = (255, 96, 96)
SCREEN2 = (255, 176, 140)
GOLD = (255, 214, 102)
FG = (240, 221, 224)
MUTED = (170, 142, 148)
PANEL = (18, 12, 14)
BORDER = (104, 34, 40)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(w, h):
    sw, sh = 320, 180
    im = Image.new("RGB", (sw, sh))
    px = im.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x - sw / 2) / (sw * 0.55)
            dy = (y - sh * 0.42) / (sh * 0.60)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            px[x, y] = lerp(BG_MID, BG_TOP, d ** 1.35)
    im = im.resize((w, h), Image.BICUBIC).convert("RGBA")
    noise = Image.effect_noise((w, h), 14).convert("L").filter(ImageFilter.GaussianBlur(5))
    dark = Image.new("RGB", (w, h), (0, 0, 0)).convert("RGBA")
    im = Image.composite(im, dark, noise.point(lambda v: 205 + int(v * 0.2)))
    glow = Image.new("RGBA", (w, h), (255, 55, 25, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([w * 0.08, h * 0.02, w * 0.92, h * 0.82], fill=62)
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(130)))
    im.alpha_composite(glow)
    return im


def glow_text(base, pos, text, font, fill, glow_color=(255, 40, 20), radius=18, anchor="mm", stroke=0, stroke_fill=(40, 6, 8)):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(pos, text, font=font, fill=glow_color + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=glow_color + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(layer)
    ImageDraw.Draw(base).text(pos, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def scale_sprite(pose, frame, target_h, flip=False, blink=False):
    sp = draw_sprite(pose, frame, flip=flip, blink=blink)
    s = target_h / sp.height
    return sp.resize((max(1, int(sp.width * s)), target_h), Image.Resampling.NEAREST)


def panel(d, box, fill=PANEL, outline=BORDER, radius=18, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_reference_sheet():
    W, H = 1600, 900
    im = background(W, H)
    d = ImageDraw.Draw(im)

    # header
    f_eye = ImageFont.truetype(F_MONO_B, 22)
    d.text((64, 30), "DRACCULA  ·  MASCOT REFERENCE", font=f_eye, fill=RED)
    glow_text(im, (64, 62), "CLOT", ImageFont.truetype(F_NOS, 124), FG, radius=18, anchor="lt", stroke=4, stroke_fill=(38, 5, 8))
    d = ImageDraw.Draw(im)
    d.text((70, 228), "CLOT  ·  PIXEL HACKER  ·  RED HOODIE  ·  CYAN VISOR  ·  LAPTOP", font=ImageFont.truetype(F_MONO_B, 21), fill=MUTED)
    d.line([(64, 274), (W - 64, 274)], fill=(92, 30, 36), width=2)

    # hero sprite
    hero = scale_sprite("cheer", 0, 470)
    hero_x = 380
    hero_y = 304
    # glow halo
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([hero_x - 40, hero_y + 40, hero_x + hero.width + 40, hero_y + hero.height - 20], fill=(255, 55, 25, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(70))
    im.alpha_composite(halo)
    im.alpha_composite(hero, (hero_x, hero_y))

    # callouts to the right
    f_call = ImageFont.truetype(F_MONO_B, 22)
    f_body = ImageFont.truetype(F_SANS, 19)
    callouts = [
        ("RED HOODIE", "Signature draccula-red hoodie with dark trim."),
        ("CYAN VISOR", "Two-pixel glowing eyes on a black visor."),
        ("PIXEL LAPTOP", "Closed on the back; open on the lap."),
        ("RED SNEAKERS", "White shoes with red pixel accents."),
    ]
    cy = 306
    for title, body in callouts:
        panel(d, (760, cy, 1520, cy + 92), fill=(17, 11, 13), radius=14)
        d.rectangle([760, cy + 18, 768, cy + 74], fill=RED)
        d.text((790, cy + 16), title, font=f_call, fill=RED)
        d.text((790, cy + 50), body, font=f_body, fill=MUTED)
        cy += 112

    # palette (left bottom, clear of the callout column)
    d.text((70, 742), "PALETTE", font=f_eye, fill=RED)
    swatches = [
        ("DRACCULA RED", RED), ("DEEP RED", DEEP_RED), ("PINK", PINK), ("SKIN", SKIN),
        ("VISOR", VISOR), ("CYAN", CYAN), ("PANTS", PANTS), ("SHOE", SHOE),
    ]
    sx = 70
    for name, col in swatches:
        d.rounded_rectangle([sx, 776, sx + 52, 828], radius=8, fill=col, outline=(90, 60, 64), width=2)
        d.text((sx, 838), name, font=ImageFont.truetype(F_MONO, 13), fill=MUTED)
        sx += 80

    # footer
    d.text((70, 870), "Reference sheet  ·  front view  ·  original pixel art  ·  DRACCULA", font=ImageFont.truetype(F_MONO, 16), fill=(140, 112, 118))

    out = os.path.join(OUT_DIR, "clot-reference-sheet.png")
    im.convert("RGB").save(out)
    return out


def make_portrait():
    S = 1024
    im = background(S, S)
    d = ImageDraw.Draw(im)
    # frame
    d.rounded_rectangle([36, 36, S - 36, S - 36], radius=54, outline=BORDER, width=4)
    # halo
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([S * 0.16, S * 0.10, S * 0.84, S * 0.78], fill=(255, 55, 25, 90))
    halo = halo.filter(ImageFilter.GaussianBlur(80))
    im.alpha_composite(halo)
    hero = scale_sprite("cheer", 0, 700)
    im.alpha_composite(hero, ((S - hero.width) // 2, 120))
    d = ImageDraw.Draw(im)
    glow_text(im, (S // 2, 856), "CLOT", ImageFont.truetype(F_NOS, 128), FG, radius=18, stroke=4, stroke_fill=(38, 5, 8))
    d = ImageDraw.Draw(im)
    d.text((S // 2, 954), "DRACCULA  ·  CLOT", font=ImageFont.truetype(F_MONO_B, 26), fill=RED, anchor="mm")
    out = os.path.join(OUT_DIR, "clot-portrait.png")
    im.convert("RGB").save(out)
    return out


def make_pose_sheet():
    W, H = 1600, 900
    im = background(W, H)
    d = ImageDraw.Draw(im)
    f_eye = ImageFont.truetype(F_MONO_B, 22)
    d.text((64, 30), "DRACCULA  ·  CLOT POSE SHEET", font=f_eye, fill=RED)
    glow_text(im, (64, 62), "CLOT", ImageFont.truetype(F_NOS, 124), FG, radius=18, anchor="lt", stroke=4, stroke_fill=(38, 5, 8))
    d = ImageDraw.Draw(im)
    d.text((70, 228), "ANIMATION POSES  ·  STAND  /  SIT  /  JUMP  /  CHEER  /  LAND", font=ImageFont.truetype(F_MONO_B, 21), fill=MUTED)
    d.line([(64, 274), (W - 64, 274)], fill=(92, 30, 36), width=2)

    poses = [("stand", 0, "STAND"), ("sit", 0, "SIT · TYPING"), ("jump", 0, "JUMP"), ("cheer", 0, "CHEER"), ("land", 0, "LAND")]
    n = len(poses)
    cell_w = (W - 128) // n
    for i, (pose, frame, label) in enumerate(poses):
        cx = 64 + cell_w * i + cell_w // 2
        sp = scale_sprite(pose, frame, 390)
        # shadow
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse([cx - sp.width * 0.32, 650, cx + sp.width * 0.32, 680], fill=(0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        im.alpha_composite(sp, (cx - sp.width // 2, 650 - sp.height))
        d = ImageDraw.Draw(im)
        d.text((cx, 704), label, font=ImageFont.truetype(F_MONO_B, 21), fill=FG, anchor="mm")
        d.text((cx, 736), f"{pose}  ·  frame {frame}", font=ImageFont.truetype(F_MONO, 16), fill=MUTED, anchor="mm")

    # blink / alt row
    blink = scale_sprite("stand", 1, 96, blink=True)
    im.alpha_composite(blink, (70, 754))
    d = ImageDraw.Draw(im)
    d.text((206, 786), "IDLE BLINK  ·  FRAME 1", font=ImageFont.truetype(F_MONO_B, 18), fill=RED)
    d.text((206, 820), "Clot blinks on idle frames; flips horizontally when jumping left.", font=ImageFont.truetype(F_SANS, 18), fill=MUTED)
    out = os.path.join(OUT_DIR, "clot-poses.png")
    im.convert("RGB").save(out)
    return out


def main():
    print(make_reference_sheet())
    print(make_portrait())
    print(make_pose_sheet())


if __name__ == "__main__":
    main()
