#!/usr/bin/env python3
"""Render the 19.2s SLOP C2 0.0.2 release film (PIL + ffmpeg).

Uses the Bloodshot-generated anime hero, the pixel hacker sprite poses, and the
blood-sound `bgrep_dark_sub` score. Fast jump-cut compositor for hosts without
a hardware GPU.
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
ASSETS = HERE / "bloodshot" / "assets"
FONTS = ROOT / "media" / "fonts"
OUT = ROOT / "media" / "release-0.0.2.mp4"
AUDIO = ASSETS / "slop_release.wav"
FPS = 30
DURATION = 19.2
W, H = 1920, 1080

F_NOS = str(FONTS / "Nosifer-Regular.ttf")
F_CREEP = str(FONTS / "Creepster-Regular.ttf")
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BG = (8, 3, 5)
PANEL = (18, 12, 13)
BORDER = (110, 38, 44)
RED = (255, 77, 77)
RED_TEXT = (255, 160, 160)
RED_DEEP = (190, 24, 32)
FG = (240, 221, 224)
MUTED = (205, 185, 190)
OK = (56, 211, 159)
GOLD = (255, 214, 84)
CYAN = (120, 245, 255)
WHITE = (255, 250, 235)

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def ramp(t: float, start: float, dur: float) -> float:
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return clamp01((t - start) / dur)


def flash(t: float, at: float, decay: float) -> float:
    if t < at or decay <= 0:
        return 0.0
    return max(0.0, 1.0 - (t - at) / decay)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


def make_background() -> Image.Image:
    # Precompute a dark crimson radial gradient once; reused for every frame.
    sw, sh = 480, 270
    im = Image.new("RGB", (sw, sh))
    px = im.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x - sw / 2) / (sw * 0.60)
            dy = (y - sh * 0.42) / (sh * 0.65)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            u = d ** 1.4
            px[x, y] = (
                int(lerp(78, 8, u)),
                int(lerp(10, 3, u)),
                int(lerp(14, 5, u)),
            )
    return im.resize((W, H), Image.Resampling.BICUBIC).convert("RGBA")


BG_IMG = make_background()

_sprite_cache: dict[str, Image.Image] = {}


def sprite_img(pose: str) -> Image.Image:
    if pose not in _sprite_cache:
        _sprite_cache[pose] = Image.open(ASSETS / f"slop_sprite_{pose}.png").convert("RGBA")
    return _sprite_cache[pose]


ANIME = Image.open(ASSETS / "slop_anime.png").convert("RGBA")


def paste_sprite(im: Image.Image, pose: str, cx: float, cy: float, scale: float, alpha: float = 1.0, flip: bool = False) -> None:
    if alpha <= 0.001:
        return
    src = sprite_img(pose)
    if flip:
        src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    h = int(512 * scale)
    w = int(src.width * h / src.height)
    s = src.resize((w, h), Image.Resampling.NEAREST)
    if alpha < 0.999:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s.putalpha(a)
    # soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - w * 0.34, cy + h * 0.40, cx + w * 0.34, cy + h * 0.50], fill=(0, 0, 0, int(110 * alpha)))
    im.alpha_composite(sh)
    im.alpha_composite(s, (int(cx - w / 2), int(cy - h / 2)))


def panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 24, fill=PANEL, outline=BORDER, width: int = 3, alpha: float = 1.0) -> None:
    if alpha <= 0.001:
        return
    f = tuple(int(c * alpha) if i < 3 else int(255 * alpha) for i, c in enumerate(fill))
    o = tuple(int(c * alpha) if i < 3 else int(255 * alpha) for i, c in enumerate(outline))
    draw.rounded_rectangle(box, radius=radius, fill=f, outline=o, width=width)


def text_center(draw: ImageDraw.ImageDraw, y: int, s: str, fnt: ImageFont.FreeTypeFont, fill, stroke: int = 0, stroke_fill=None, alpha: float = 1.0) -> None:
    if alpha <= 0.001:
        return
    if alpha < 0.999:
        fill = tuple(int(c * alpha) if i < 3 else int(255 * alpha) for i, c in enumerate(fill))
    draw.text((W // 2, y), s, font=fnt, fill=fill, anchor="ma", stroke_width=stroke, stroke_fill=stroke_fill)


def text(draw: ImageDraw.ImageDraw, x: int, y: int, s: str, fnt: ImageFont.FreeTypeFont, fill, alpha: float = 1.0) -> None:
    if alpha <= 0.001:
        return
    if alpha < 0.999:
        fill = tuple(int(c * alpha) if i < 3 else int(255 * alpha) for i, c in enumerate(fill))
    draw.text((x, y), s, font=fnt, fill=fill)


def blood_pic(draw: ImageDraw.ImageDraw, baseline: int, size: int, fill, stroke: int = 3, stroke_fill=(40, 6, 8)) -> None:
    """Draw BLOOD -> PIC with the arrow in a font that has the glyph (Creepster does not)."""
    f_creep = font(F_CREEP, size)
    f_arrow = font(F_SANS, int(size * 0.80))
    parts = [("BLOOD", f_creep), ("→", f_arrow), ("PIC", f_creep)]
    gap = int(size * 0.22)
    widths = [draw.textlength(txt, font=f) for txt, f in parts]
    total = sum(widths) + gap * 2
    x = (W - total) / 2
    for (txt, f), w in zip(parts, widths):
        draw.text((x, baseline), txt, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=stroke_fill)
        x += w + gap


def hop(t: float, hz: float, amp: float) -> float:
    return abs(math.sin(t * hz)) * amp


def draw_frame(im: Image.Image, t: float) -> None:
    im.alpha_composite(BG_IMG)
    d = ImageDraw.Draw(im)
    anime_phase = 13.44 <= t < 17.28
    # red / gold soft vignette overlay
    if anime_phase:
        d.ellipse([W * 0.12, H * 0.02, W * 0.88, H * 0.98], fill=(255, 205, 70, 16))
    else:
        d.ellipse([W * 0.08, H * 0.00, W * 0.92, H * 1.0], fill=(190, 24, 32, 26))

    if t < 1.20:
        # disclaimer
        text_center(d, 300, "FOR EDUCATIONAL", font(F_NOS, 122), FG, 3, (40, 6, 8))
        text_center(d, 510, "PURPOSES ONLY", font(F_NOS, 108), RED, 3, (40, 6, 8))
        text_center(d, 790, "SLOP C2  ·  0.0.2  ·  PIC RELEASE", font(F_BOLD, 30), RED_TEXT)
        return

    if t < 3.84:
        text_center(d, 92, "SLOP C2  ·  0.0.2  ·  PIC RELEASE", font(F_BOLD, 34), RED_TEXT)
        text_center(d, 150, "SLOP C2", font(F_NOS, 150), FG, 3, (40, 6, 8))
        text_center(d, 350, "0.0.2", font(F_NOS, 110), RED_TEXT, 3, (40, 6, 8))
        blood_pic(d, 620, 106, RED_TEXT)
        text_center(d, 680, "raw x86_64 position-independent payloads", font(F_SANS, 32), MUTED)
        u = ramp(t, 1.2, 2.2)
        x = lerp(300, 1620, u)
        y = 930 - hop(t, 9.0, 55)
        pose = "jump" if hop(t, 9.0, 55) > 22 else "land"
        paste_sprite(im, pose, x, y, 0.50, 1.0, flip=(math.cos(t * 9.0) < 0))
        return

    if t < 5.28:
        text_center(d, 64, "HELLO WORLD  ·  BLOOD", font(F_BOLD, 42), RED_TEXT)
        panel(d, (110, 160, 1810, 900), 24)
        text(d, 150, 190, "pic/examples/hello/src/hello.blood", font(F_MONO, 26), MUTED)
        lines = [
            ('@c_fn("pic_entry", signal_safe: true)', RED_TEXT),
            ('pub fn entry(mut out: [u8]) -> i32 {', FG),
            ('    let msg = [104u8, 101u8, 108u8, 108u8, 111u8, ...]', GOLD),
            ('    let n = if out.len() < msg.len() { out.len() } else { msg.len() }', FG),
            ('    for i in 0..n { out[i] = msg[i] }', FG),
            ('    n.to_i32()', FG),
            ('}', FG),
            ('// returns 21 bytes: hello from Blood PIC\\n', MUTED),
        ]
        y = 270
        for s, col in lines:
            text(d, 150, y, s, font(F_MONO, 29), col)
            y += 62
        paste_sprite(im, "sit", 1640, 132 - hop(t, 7.0, 16), 0.40, 1.0)
        return

    if t < 6.72:
        text_center(d, 64, "EMIT  ·  BLOOD → PIC", font(F_BOLD, 42), RED_TEXT)
        panel(d, (110, 170, 1810, 860), 24)
        rows = [
            ("$ python3 pic/emit.py --package pic/examples/hello --target linux", FG),
            ("  --out hello-linux.bin --manifest hello-linux.json", FG),
            ("wrote hello-linux.bin (384 bytes, entry offset 0, x86_64-unknown-linux-musl)", OK),
            ("$ python3 pic/emit.py --package pic/examples/hello --target windows", FG),
            ("  --out hello-win.bin --manifest hello-win.json", FG),
            ("wrote hello-win.bin (412 bytes, entry offset 0, x86_64-pc-windows-msvc)", OK),
            ("raw flat x86_64 blob · no imports · no relocations", MUTED),
        ]
        y = 230
        for s, col in rows:
            text(d, 150, y, s, font(F_MONO, 27), col)
            y += 72
        paste_sprite(im, "jump" if hop(t, 8.0, 24) > 10 else "land", 1640, 142 - hop(t, 8.0, 24), 0.42, 1.0)
        return

    if t < 7.68:
        text_center(d, 260, "hello from Blood PIC", font(F_BOLD, 92), OK, 3, (8, 40, 30))
        text_center(d, 420, "21 bytes  ·  returned by pic_entry(out_ptr, out_len)", font(F_SANS, 34), MUTED)
        paste_sprite(im, "cheer", 960, 850 - hop(t, 10.0, 55), 0.72, 1.0)
        return

    if t < 9.60:
        text_center(d, 64, "IMPLANT  ·  PIC LOADER", font(F_BOLD, 42), RED_TEXT)
        panel(d, (110, 160, 1810, 900), 24)
        text(d, 150, 190, "OP_PIC 13  ·  raw blob in task.arg1  ·  64 KiB output buffer", font(F_MONO, 25), MUTED)
        rows = [
            ("1. mmap / VirtualAlloc  RW  (page-rounded code buffer)", FG),
            ("2. copy blob bytes  ->  code", FG),
            ("3. mprotect / VirtualProtect  RX", GOLD),
            ("4. call pic_entry(outmem, 65536)  via indirect call", CYAN),
            ("5. read result  ·  munmap / VirtualFree", FG),
            ("nothing written to disk  ·  Linux + Windows beacon", MUTED),
        ]
        y = 280
        for s, col in rows:
            text(d, 150, y, s, font(F_MONO, 31), col)
            y += 78
        paste_sprite(im, "sit", 1640, 136 - hop(t, 7.5, 18), 0.40, 1.0)
        return

    if t < 11.52:
        text_center(d, 64, "OPERATOR  ·  RUN PIC", font(F_BOLD, 42), RED_TEXT)
        panel(d, (110, 150, 935, 760), 24)
        panel(d, (985, 150, 1810, 760), 24)
        text(d, 150, 180, "linux x86_64  ·  pic", font(F_MONO, 25), MUTED)
        text(d, 1025, 180, "windows x86_64  ·  pic", font(F_MONO, 25), MUTED)
        text(d, 150, 250, "alpha ❯ pic <beacon_id> hello-linux.bin", font(F_MONO, 26), FG)
        text(d, 1025, 250, "alpha ❯ pic <beacon_id> hello-win.bin", font(F_MONO, 26), FG)
        text(d, 150, 340, "┌─ result #12 · status 0 · 21 B", font(F_MONO, 25), MUTED)
        text(d, 1025, 340, "┌─ result #13 · status 0 · 21 B", font(F_MONO, 25), MUTED)
        text(d, 190, 420, "hello from Blood PIC", font(F_MONO_B, 34), OK)
        text(d, 1065, 420, "hello from Blood PIC", font(F_MONO_B, 34), OK)
        text(d, 150, 590, "beacon executes raw blob in-memory", font(F_MONO, 24), MUTED)
        text(d, 1025, 590, "same ABI · Linux + Windows", font(F_MONO, 24), MUTED)
        paste_sprite(im, "jump" if hop(t, 9.0, 42) > 20 else "cheer", 960, 930 - hop(t, 9.0, 42), 0.44, 1.0)
        return

    if t < 13.44:
        text_center(d, 90, "POWERING UP", font(F_BOLD, 54), FG, 3, (40, 6, 8))
        u = ramp(t, 11.52, 1.92)
        s = 1.55 + 0.70 * u
        # gold/red glow
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        r = int(430 * s)
        gd.ellipse([960 - r, 540 - r, 960 + r, 540 + r], fill=(255, 214, 84, int(55 + 55 * u)))
        r2 = int(310 * s)
        gd.ellipse([960 - r2, 540 - r2, 960 + r2, 540 + r2], fill=(255, 60, 60, int(70 + 55 * u)))
        glow = glow.filter(ImageFilter.GaussianBlur(35))
        im.alpha_composite(glow)
        d = ImageDraw.Draw(im)
        shake = 8.0 * u * math.sin(t * 55.0)
        paste_sprite(im, "jump" if u > 0.55 else "stand", 960 + shake, 610, 0.82 * s, 1.0)
        text_center(d, 910, "SUPER SAIYAN  ·  ANIME UPDATE", font(F_CREEP, 50), GOLD, 3, (40, 6, 8), alpha=u)
        return

    if t < 17.28:
        zoom = t >= 15.36
        sz = int(1010 if zoom else 920)
        y0 = 0 if zoom else 20
        anime = ANIME.resize((sz, sz), Image.Resampling.LANCZOS)
        # soft gold glow behind character
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W * 0.16, H * 0.03, W * 0.84, H * 0.97], fill=(255, 200, 60, 34))
        glow = glow.filter(ImageFilter.GaussianBlur(80))
        im.alpha_composite(glow)
        im.alpha_composite(anime, ((W - sz) // 2, y0))
        d = ImageDraw.Draw(im)
        fl = flash(t, 13.44, 0.32)
        if fl > 0:
            d.rectangle([0, 0, W, H], fill=(255, 250, 235, int(120 * fl)))
        text_center(d, 948, "SUPER SAIYAN  ·  ANIME UPDATE", font(F_CREEP, 56), GOLD, 3, (40, 6, 8))
        if zoom:
            text_center(d, 36, "SLOP C2 0.0.2", font(F_NOS, 52), FG, 2, (40, 6, 8))
        return

    # outro
    text_center(d, 210, "SLOP C2 0.0.2", font(F_NOS, 112), FG, 3, (40, 6, 8))
    blood_pic(d, 530, 96, RED_TEXT)
    text_center(d, 650, "github.com/syndrowm/slopC2", font(F_BOLD, 42), FG)
    text_center(d, 740, "for authorized red-team use only", font(F_SANS, 30), MUTED)


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    audio = Path(sys.argv[2]) if len(sys.argv) > 2 else AUDIO
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = int(round(DURATION * FPS))
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
        str(out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(frames):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw_frame(im, t)
        proc.stdin.write(im.convert("RGB").tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{frames}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    print(f"wrote {out} ({frames} frames, {DURATION:.1f}s @ {FPS}fps), ffmpeg rc {rc}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
