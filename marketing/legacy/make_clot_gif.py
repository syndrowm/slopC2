#!/usr/bin/env python3
"""Generate media/clot/clot.gif: looping Clot mascot animation."""
from __future__ import annotations

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from make_sprite import draw_sprite  # noqa: E402

W = H = 512
OUT = os.path.join(ROOT, "media", "clot", "clot.gif")
FPS_MS = 80


def background():
    sw, sh = 128, 128
    im = Image.new("RGB", (sw, sh))
    px = im.load()
    top, mid = (8, 3, 5), (86, 10, 15)
    for y in range(sh):
        for x in range(sw):
            dx = (x - sw / 2) / (sw * 0.55)
            dy = (y - sh * 0.42) / (sh * 0.60)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            t = d ** 1.35
            px[x, y] = tuple(int(mid[i] + (top[i] - mid[i]) * t) for i in range(3))
    im = im.resize((W, H), Image.Resampling.BICUBIC).convert("RGBA")
    noise = Image.effect_noise((W, H), 14).convert("L").filter(ImageFilter.GaussianBlur(5))
    dark = Image.new("RGB", (W, H), (0, 0, 0)).convert("RGBA")
    im = Image.composite(im, dark, noise.point(lambda v: 205 + int(v * 0.2)))
    glow = Image.new("RGBA", (W, H), (255, 55, 25, 0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([W * 0.10, H * 0.06, W * 0.90, H * 0.82], fill=70)
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(90)))
    im.alpha_composite(glow)
    return im


BG = background()
SPRITE_CACHE: dict[tuple[str, int, bool, bool, int], Image.Image] = {}


def sprite(pose, frame, flip=False, blink=False, height=330):
    key = (pose, frame, flip, blink, height)
    if key not in SPRITE_CACHE:
        sp = draw_sprite(pose, frame, flip=flip, blink=blink)
        scale = height / sp.height
        SPRITE_CACHE[key] = sp.resize((max(1, int(sp.width * scale)), height), Image.Resampling.NEAREST)
    return SPRITE_CACHE[key]


# (pose, frame, dx, dy, flip, blink, height)
SEQ = [
    ("stand", 0, 0, 0, False, False, 330),
    ("stand", 1, 0, -4, False, False, 330),
    ("stand", 0, 0, 0, False, True, 330),
    ("jump", 0, -70, -20, False, False, 300),
    ("jump", 0, -25, -60, False, False, 300),
    ("jump", 0, 45, -70, False, False, 300),
    ("jump", 0, 95, -35, True, False, 300),
    ("land", 0, 95, 0, True, False, 320),
    ("sit", 0, 95, 0, True, False, 320),
    ("sit", 1, 95, 0, True, False, 320),
    ("sit", 0, 95, 0, True, False, 320),
    ("sit", 1, 95, 0, True, False, 320),
    ("sit", 0, 95, 0, True, False, 320),
    ("stand", 0, 95, 0, True, False, 330),
    ("stand", 1, 0, -4, False, False, 330),
    ("cheer", 0, 0, -8, False, False, 340),
    ("cheer", 1, 0, -32, False, False, 340),
    ("cheer", 0, 0, -48, False, False, 340),
    ("cheer", 1, 0, -32, False, False, 340),
    ("cheer", 0, 0, -8, False, False, 340),
    ("land", 0, 0, 0, False, False, 320),
    ("stand", 0, 0, 0, False, False, 330),
    ("stand", 1, 0, -4, False, False, 330),
    ("stand", 0, 0, 0, False, True, 330),
]


def render_frame(pose, frame, dx, dy, flip, blink, height):
    im = BG.copy()
    # soft halo behind the character
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([W * 0.20, H * 0.20, W * 0.80, H * 0.86], fill=(255, 55, 25, 65))
    halo = halo.filter(ImageFilter.GaussianBlur(55))
    im.alpha_composite(halo)
    sp = sprite(pose, frame, flip, blink, height)
    cx = W // 2 + dx
    baseline = H - 96
    # contact shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sw = sp.width * 0.36
    sd.ellipse([cx - sw, baseline - 10, cx + sw, baseline + 16], fill=(0, 0, 0, 125))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    # sprite
    im.alpha_composite(sp, (cx - sp.width // 2, baseline - sp.height + dy))
    # subtle frame vignette
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=36, outline=(92, 30, 36), width=2)
    return im.convert("RGB")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    frames = [render_frame(*item) for item in SEQ]
    # Convert to adaptive palette once so the GIF stays small and colors stable.
    pal_frames = [f.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    pal_frames[0].save(
        OUT,
        save_all=True,
        append_images=pal_frames[1:],
        duration=FPS_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"wrote {OUT} ({len(frames)} frames, {len(frames) * FPS_MS / 1000:.2f}s)")


if __name__ == "__main__":
    main()
