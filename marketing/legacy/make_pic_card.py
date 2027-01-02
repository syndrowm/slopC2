#!/usr/bin/env python3
"""Generate media/pic-release.png: Twitter card for DRACCULA 0.0.2 "PIC release"."""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT_DIR = os.path.join(ROOT, "media", "fonts")
F_NOS = os.path.join(FONT_DIR, "Nosifer-Regular.ttf")
F_CREEP = os.path.join(FONT_DIR, "Creepster-Regular.ttf")
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

W, H = 1600, 900
OUT = os.path.join(ROOT, "media", "pic-release.png")

BG_TOP = (8, 3, 5)
BG_MID = (74, 9, 13)
RED = (255, 77, 77)
RED_DEEP = (190, 24, 32)
FG = (240, 221, 224)
MUTED = (160, 133, 140)
OK = (56, 211, 159)
PANEL = (18, 12, 13)
PANEL_BAR = (30, 20, 23)
BORDER = (58, 36, 41)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background():
    sw, sh = 320, 180
    im = Image.new("RGB", (sw, sh))
    px = im.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x - sw / 2) / (sw * 0.55)
            dy = (y - sh * 0.42) / (sh * 0.60)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            px[x, y] = lerp(BG_MID, BG_TOP, d ** 1.35)
    im = im.resize((W, H), Image.BICUBIC).convert("RGBA")
    # subtle fog/noise
    noise = Image.effect_noise((W, H), 16).convert("L").filter(ImageFilter.GaussianBlur(5))
    dark = Image.new("RGB", (W, H), (0, 0, 0)).convert("RGBA")
    im = Image.composite(im, dark, noise.point(lambda v: 205 + int(v * 0.2)))
    # red glow center
    glow = Image.new("RGBA", (W, H), (255, 55, 25, 0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([W * 0.10, H * 0.04, W * 0.90, H * 0.78], fill=58)
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(130)))
    im.alpha_composite(glow)
    return im


def draw_bat(d, cx, cy, size, alpha=255):
    c = (6, 2, 4, alpha)
    d.ellipse([cx - size * 0.07, cy - size * 0.12, cx + size * 0.07, cy + size * 0.13], fill=c)
    d.polygon(
        [(cx - size * 0.05, cy - size * 0.02), (cx - size * 0.55, cy - size * 0.30),
         (cx - size * 0.30, cy - size * 0.02), (cx - size * 0.42, cy + size * 0.16),
         (cx - size * 0.14, cy + size * 0.06)],
        fill=c,
    )
    d.polygon(
        [(cx + size * 0.05, cy - size * 0.02), (cx + size * 0.55, cy - size * 0.30),
         (cx + size * 0.30, cy - size * 0.02), (cx + size * 0.42, cy + size * 0.16),
         (cx + size * 0.14, cy + size * 0.06)],
        fill=c,
    )
    d.polygon([(cx - size * 0.06, cy - size * 0.10), (cx - size * 0.13, cy - size * 0.28),
               (cx - size * 0.01, cy - size * 0.13)], fill=c)
    d.polygon([(cx + size * 0.06, cy - size * 0.10), (cx + size * 0.13, cy - size * 0.28),
               (cx + size * 0.01, cy - size * 0.13)], fill=c)


def glow_text(base, pos, text, font, fill, glow_color, glow_radius=18, anchor="mm", stroke=0, stroke_fill=None):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(pos, text, font=font, fill=glow_color + (255,), anchor=anchor,
                               stroke_width=stroke, stroke_fill=glow_color + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(glow_radius))
    base.alpha_composite(layer)
    ImageDraw.Draw(base).text(pos, text, font=font, fill=fill, anchor=anchor,
                              stroke_width=stroke, stroke_fill=stroke_fill)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def terminal(draw, box, title, lines):
    x0, y0, x1, y1 = box
    rounded(draw, box, 14, PANEL, BORDER, 2)
    # title bar
    draw.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 42], radius=12, fill=PANEL_BAR)
    draw.rectangle([x0 + 2, y0 + 28, x1 - 2, y0 + 42], fill=PANEL_BAR)
    for i, col in enumerate([(255, 95, 86), (245, 185, 66), (56, 211, 159)]):
        draw.ellipse([x0 + 18 + i * 20, y0 + 15, x0 + 30 + i * 20, y0 + 27], fill=col)
    f_title = ImageFont.truetype(F_MONO_B, 18)
    draw.text(((x0 + x1) // 2, y0 + 21), title, font=f_title, fill=MUTED, anchor="mm")
    f_mono = ImageFont.truetype(F_MONO, 20)
    f_mono_b = ImageFont.truetype(F_MONO_B, 20)
    y = y0 + 66
    for line in lines:
        kind, text = line
        if kind == "cmd":
            draw.text((x0 + 24, y), text, font=f_mono, fill=FG)
        elif kind == "prompt":
            draw.text((x0 + 24, y), "alpha \u276f ", font=f_mono_b, fill=RED)
            w = draw.textlength("alpha \u276f ", font=f_mono_b)
            draw.text((x0 + 24 + w, y), text, font=f_mono, fill=FG)
        elif kind == "result":
            draw.text((x0 + 24, y), text, font=f_mono, fill=MUTED)
        elif kind == "out":
            draw.text((x0 + 40, y), text, font=f_mono_b, fill=OK)
        y += 34


def main():
    im = background()
    d = ImageDraw.Draw(im)

    # bats
    draw_bat(d, 150, 120, 84, 200)
    draw_bat(d, 1465, 110, 96, 160)
    draw_bat(d, 1370, 820, 58, 140)
    draw_bat(d, 230, 800, 64, 130)

    # eyebrow
    f_eye = ImageFont.truetype(F_MONO_B, 22)
    d.text((W // 2, 62), "DRACCULA 0.0.2  \u00b7  PIC RELEASE", font=f_eye, fill=RED, anchor="mm")

    # headline
    f_head = ImageFont.truetype(F_NOS, 92)
    glow_text(im, (W // 2, 152), "DRACCULA 0.0.2", f_head, FG, (255, 40, 20), 20,
              stroke=3, stroke_fill=(40, 6, 8))

    # BLOOD -> PIC (Creepster has no arrow glyph; compose the wordmark with a drawn arrow)
    d = ImageDraw.Draw(im)
    f_pic = ImageFont.truetype(F_CREEP, 86)
    f_arrow = ImageFont.truetype(F_SANS, 74)
    word_l, word_r, arrow = "BLOOD", "PIC", "\u2192"
    wl = d.textlength(word_l, font=f_pic)
    wa = d.textlength(arrow, font=f_arrow)
    wr = d.textlength(word_r, font=f_pic)
    total_w = wl + 26 + wa + 26 + wr
    x = (W - total_w) / 2
    cy = 252
    glow_text(im, (x + wl / 2, cy), word_l, f_pic, RED, (255, 40, 20), 22,
              stroke=3, stroke_fill=(40, 6, 8))
    glow_text(im, (x + wl + 26 + wa / 2, cy - 2), arrow, f_arrow, FG, (255, 40, 20), 18,
              stroke=2, stroke_fill=(40, 6, 8))
    glow_text(im, (x + wl + 26 + wa + 26 + wr / 2, cy), word_r, f_pic, RED, (255, 40, 20), 22,
              stroke=3, stroke_fill=(40, 6, 8))

    # terminal panes
    d = ImageDraw.Draw(im)
    left = (70, 315, 775, 645)
    right = (825, 315, 1530, 645)
    terminal(d, left, "linux x86_64  \u00b7  pic", [
        ("prompt", "pic 1010101010101010101 payload-linux.bin"),
        ("result", "\u250c\u2500 result #3 \u00b7 status 0 \u00b7 21 B"),
        ("out", "hello from Blood PIC"),
        ("cmd", "raw flat x86_64 blob \u00b7 loaded in-memory"),
        ("cmd", "entry offset 0 \u00b7 pic_entry(out_ptr, out_len)"),
    ])
    terminal(d, right, "windows x86_64  \u00b7  pic", [
        ("prompt", "pic 2020202020202020202 payload-win.bin"),
        ("result", "\u250c\u2500 result #12 \u00b7 status 0 \u00b7 21 B"),
        ("out", "hello from Blood PIC"),
        ("cmd", "raw flat x86_64 blob \u00b7 loaded in-memory"),
        ("cmd", "entry offset 0 \u00b7 pic_entry(out_ptr, out_len)"),
    ])

    # feature bullets
    f_bul = ImageFont.truetype(F_BOLD, 24)
    f_small = ImageFont.truetype(F_MONO, 16)
    bullets = ["raw x86_64 PIC", "Linux + Windows", "in-memory beacon loader"]
    gap = 22
    widths = [d.textlength(b, font=f_bul) + 56 for b in bullets]
    total = sum(widths) + gap * (len(bullets) - 1)
    x = (W - total) // 2
    y0, y1 = 690, 746
    for b, bw in zip(bullets, widths):
        rounded(d, [x, y0, x + bw, y1], 28, (24, 14, 16), BORDER, 2)
        d.ellipse([x + 20, y0 + 21, x + 32, y0 + 33], fill=RED)
        d.text((x + 42, (y0 + y1) // 2 - 1), b, font=f_bul, fill=FG, anchor="lm")
        x += bw + gap

    # footer
    d.text((W // 2, 806), "Blood 0.0.30  \u00b7  source \u2192 flat PIC blob  \u00b7  pic_entry(out_ptr, out_len)",
           font=f_small, fill=MUTED, anchor="mm")
    d.text((W // 2, 846), "for authorized red-team use only", font=f_small, fill=(120, 96, 102), anchor="mm")

    im.convert("RGB").save(OUT, "PNG", optimize=True)
    print("saved", OUT, im.size)


if __name__ == "__main__":
    main()
