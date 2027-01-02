#!/usr/bin/env python3
"""Render the DRACCULA 0.0.2 release film.

Storyboard (aligned to the 140 BPM dubstep score, 12 bars / 20.571 s):
  0.00- 1.20  Halloween disclaimer card
  1.20- 3.43  original-style animated DRACCULA intro (no circle), bats + glow
  3.43- 5.63  high-level overview: MEMORY-ONLY PAYLOADS loader pipeline
  5.63- 8.23  hello.blood editor; pixel hacker jumps from line to line
  8.23- 9.43  package.blood editor; sprite jumps from line to line
  9.43-11.83  build terminal: Blood -> raw PIC blobs (Linux + Windows)
 11.83-17.14  real operator CLI recording: pic <beacon> hello-linux.bin;
              result lingers 1 s, then zooms in on the output
 17.14-20.57  original-style outro
"""
from __future__ import annotations

import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASSETS = ROOT / "marketing" / "bloodshot" / "assets"
FONTS = ROOT / "media" / "fonts"
OUT = ROOT / "media" / "release-0.0.2.mp4"
AUDIO = ASSETS / "draccula_dubstep.wav"
FPS = 30
DURATION = 20.5714
W, H = 1920, 1080

DISCLAIMER_END = 1.2
TITLE_END = 3.4286
MEMORY_END = 5.6286
HELLO_END = 8.2286
PACKAGE_END = 9.4286
EMIT_END = 11.8286
CLI_END = 17.1429

sys.path.insert(0, str(HERE))
from disclaimer_card import BG as HORROR_BG, draw_bat, text_layers  # noqa: E402

F_NOS = str(FONTS / "Nosifer-Regular.ttf")
F_CREEP = str(FONTS / "Creepster-Regular.ttf")
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

RED = (255, 77, 77)
RED_TEXT = (255, 160, 160)
RED_DEEP = (190, 24, 32)
FG = (240, 221, 224)
MUTED = (190, 164, 170)
OK = (72, 230, 170)
GOLD = (255, 214, 96)
CYAN = (120, 245, 255)
WHITE = (255, 250, 235)
EDITOR_BG = (15, 12, 16)
EDITOR_CHROME = (25, 18, 22)
EDITOR_GUTTER = (21, 16, 20)
TERM_BG = (9, 7, 9)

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


def ease_out(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def flash(t: float, at: float, decay: float) -> float:
    if t < at or decay <= 0:
        return 0.0
    return max(0.0, 1.0 - (t - at) / decay)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


def make_radial_glow(rgb: tuple[int, int, int]) -> Image.Image:
    sw, sh = 240, 135
    mask = Image.new("L", (sw, sh), 0)
    px = mask.load()
    cx, cy = sw * 0.5, sh * 0.48
    for y in range(sh):
        for x in range(sw):
            dx = (x - cx) / (sw * 0.5)
            dy = (y - cy) / (sh * 0.5)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            px[x, y] = int(max(0.0, 1.0 - d) ** 1.8 * 255)
    mask = mask.resize((W, H), Image.Resampling.BICUBIC)
    layer = Image.new("RGBA", (W, H), (*rgb, 0))
    layer.putalpha(mask)
    return layer


DISC_GLOW = make_radial_glow((255, 70, 20))
DISC_TEXT = text_layers(["FOR EDUCATIONAL", "PURPOSES ONLY"], F_NOS, 136, stroke=8, drips=False)
INTRO_LOGO = text_layers(["DRACCULA"], F_NOS, 176, stroke=10, drips=False)
MEM_TITLE = text_layers(["MEMORY-ONLY PAYLOADS"], F_CREEP, 104, stroke=6, drips=False)


def fit_image(im: Image.Image, max_w: int) -> Image.Image:
    if im.width <= max_w:
        return im
    s = max_w / im.width
    return im.resize((int(im.width * s), int(im.height * s)), Image.Resampling.LANCZOS)


INTRO_LOGO = fit_image(INTRO_LOGO, 1450)
MEM_TITLE = fit_image(MEM_TITLE, 1500)

_sprite_cache: dict[str, Image.Image] = {}
_resized_sprite_cache: dict[tuple[str, int, bool], Image.Image] = {}


def sprite_img(pose: str) -> Image.Image:
    if pose not in _sprite_cache:
        _sprite_cache[pose] = Image.open(ASSETS / "draccula" / f"clot_sprite_{pose}.png").convert("RGBA")
    return _sprite_cache[pose]


def paste_sprite_feet(
    im: Image.Image,
    pose: str,
    cx: float,
    feet_y: float,
    scale: float,
    alpha: float = 1.0,
    flip: bool = False,
) -> None:
    if alpha <= 0.001:
        return
    h = max(1, int(512 * scale))
    key = (pose, h, flip)
    s = _resized_sprite_cache.get(key)
    if s is None:
        src = sprite_img(pose)
        if flip:
            src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        w = max(1, int(src.width * h / src.height))
        s = src.resize((w, h), Image.Resampling.NEAREST)
        _resized_sprite_cache[key] = s
    if alpha < 0.999:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    w = s.width
    # soft contact shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse(
        [cx - w * 0.38, feet_y - 10, cx + w * 0.38, feet_y + 18],
        fill=(0, 0, 0, int(115 * alpha)),
    )
    im.alpha_composite(sh)
    im.alpha_composite(s, (int(cx - w / 2), int(feet_y - h)))


def dancing_sprite(im: Image.Image, t: float, cx: float, feet_y: float, scale: float) -> None:
    """Beat-synced bouncy mascot: hops left/right, alternates jump/cheer/land."""
    beat_hz = 140.0 / 60.0
    phase = (t * beat_hz) % 1.0
    bar_phase = (t * beat_hz / 4.0) % 1.0
    if phase < 0.28:
        pose = "jump"
    elif phase < 0.55:
        pose = "cheer"
    elif phase < 0.78:
        pose = "land"
    else:
        pose = "cheer"
    bounce = abs(math.sin(math.pi * phase)) * 46
    sway = math.sin(math.pi * 2.0 * t * 1.1) * 70
    # dance side-to-side more strongly during drops
    sway += math.sin(math.pi * 2.0 * bar_phase) * 26
    flip = sway < 0
    paste_sprite_feet(im, pose, cx + sway, feet_y - bounce, scale, 1.0, flip)


def draw_bats(im: Image.Image, t: float, alpha: float = 1.0) -> None:
    d = ImageDraw.Draw(im)
    bats = [
        (-140 + t * 470, 150 + 35 * math.sin(2 * math.pi * 1.2 * t), 95, 0.0),
        (W + 100 - t * 430, 210 + 40 * math.sin(2 * math.pi * 1.0 * t + 1.2), 110, 1.1),
        (W * 0.82 - t * 240, 820 + 30 * math.sin(2 * math.pi * 1.4 * t + 2.0), 75, 2.3),
        (170 + t * 200, 860 + 25 * math.sin(2 * math.pi * 1.1 * t + 0.4), 80, 3.0),
    ]
    for bx, by, bs, ph in bats:
        flap = 0.5 + 0.5 * math.sin(2 * math.pi * 6.0 * t + ph)
        draw_bat(d, bx, by, bs, flap)


def text_center(d: ImageDraw.ImageDraw, y: int, s: str, fnt: ImageFont.FreeTypeFont, fill, stroke: int = 0, stroke_fill=None, alpha: float = 1.0) -> None:
    if alpha <= 0.001:
        return
    if alpha < 0.999:
        fill = tuple(int(c * alpha) if i < 3 else int(255 * alpha) for i, c in enumerate(fill))
    d.text((W // 2, y), s, font=fnt, fill=fill, anchor="ma", stroke_width=stroke, stroke_fill=stroke_fill)


def draw_disclaimer(im: Image.Image, t: float) -> None:
    im.alpha_composite(HORROR_BG.convert("RGBA"))
    g = DISC_GLOW.copy()
    pulse = 0.55 + 0.45 * math.sin(2 * math.pi * 4.0 * t + 0.6)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.35 + 0.35 * pulse)))))
    im.alpha_composite(g)
    fl = 0.0
    if t < 0.10:
        fl = 0.7 * (1.0 - t / 0.10)
    elif 0.40 <= t < 0.47:
        fl = 0.32
    elif 0.83 <= t < 0.90:
        fl = 0.28
    elif t > 1.12:
        fl = 0.35
    if fl > 0:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 225, 200, int(200 * fl))))
    draw_bats(im, t)
    if t < 0.10:
        scale = 1.26 - 0.26 * ease_out(t / 0.10)
    else:
        scale = 1.0 + 0.012 * math.sin(2 * math.pi * 3.0 * t)
    amp = max(0.0, 16.0 * (1.0 - t / 0.28))
    dx = amp * math.sin(t * 95.0) + 1.5 * math.sin(t * 61.0)
    dy = amp * math.cos(t * 83.0) + 1.5 * math.cos(t * 47.0)
    ti = DISC_TEXT
    if abs(scale - 1.0) > 0.001:
        ti = ti.resize((max(1, int(ti.width * scale)), max(1, int(ti.height * scale))), Image.Resampling.LANCZOS)
    flick = 0.82 if t in (0.566, 0.60, 0.966) else 1.0 + 0.06 * math.sin(2 * math.pi * 7.0 * t)
    ti = ImageEnhance.Brightness(ti).enhance(flick)
    im.alpha_composite(ti, ((W - ti.width) // 2 + int(round(dx)), (H - ti.height) // 2 + int(round(dy))))


def draw_original_title(im: Image.Image, t: float, local: float, outro: bool = False) -> None:
    """Animated original-style title: radial red glow, bats, orange Nosifer logo, Creepster copy."""
    im.alpha_composite(HORROR_BG.convert("RGBA"))
    g = DISC_GLOW.copy()
    pulse = 0.50 + 0.50 * math.sin(2 * math.pi * 1.7 * local + 0.8)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.25 + 0.28 * pulse)))))
    im.alpha_composite(g)
    draw_bats(im, t)
    d = ImageDraw.Draw(im)
    # lightning / red pulse flashes
    if local < 0.08:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 225, 200, int(150 * (1 - local / 0.08)))))
        d = ImageDraw.Draw(im)
    elif 1.05 < local < 1.10:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 90, 40, 55)))
        d = ImageDraw.Draw(im)

    if outro:
        logo = INTRO_LOGO.resize((int(INTRO_LOGO.width * 0.78), int(INTRO_LOGO.height * 0.78)), Image.Resampling.LANCZOS)
        ly = 150
    else:
        logo = INTRO_LOGO
        ly = 170
        # slam-in scale on the intro card
        if local < 0.18:
            s = 1.16 - 0.16 * ease_out(local / 0.18)
            logo = logo.resize((max(1, int(logo.width * s)), max(1, int(logo.height * s))), Image.Resampling.LANCZOS)
    flick = 1.0 + 0.055 * math.sin(2 * math.pi * 5.0 * local)
    logo = ImageEnhance.Brightness(logo).enhance(flick)
    # subtle horizontal shake on slam
    shake = 9.0 * max(0.0, 1.0 - local / 0.20) * math.sin(local * 80.0) if not outro else 0.0
    im.alpha_composite(logo, ((W - logo.width) // 2 + int(shake), ly))
    d = ImageDraw.Draw(im)

    if outro:
        text_center(d, 520, "0.0.2", font(F_CREEP, 104), WHITE, 3, (40, 6, 8))
        text_center(d, 660, "MEMORY-ONLY PAYLOADS", font(F_CREEP, 68), (255, 176, 120), 3, (40, 6, 8))
        text_center(d, 780, "github.com/syndrowm/draccula", font(F_BOLD, 38), FG)
        text_center(d, 842, "for authorized red-team use only", font(F_SANS, 27), MUTED)
        dancing_sprite(im, t, 1620, 1030, 0.44)
    else:
        text_center(d, 500, "0.0.2", font(F_CREEP, 112), WHITE, 3, (40, 6, 8))
        text_center(d, 650, "INTRODUCING MEMORY-ONLY PAYLOADS", font(F_CREEP, 62), (255, 176, 120), 3, (40, 6, 8))
        text_center(d, 760, "Blood → raw PIC · Linux + Windows · nothing written to disk", font(F_SANS, 28), MUTED)
        dancing_sprite(im, t, 960, 1035, 0.44)


# ---------- editor ----------
KEYWORDS = {
    "namespace", "pub", "fn", "let", "mut", "if", "else", "for", "in", "return",
    "true", "false", "Package", "Ffi", "entry", "ffi", "name", "version", "symbols",
}
TYPES = {"u8", "i32", "str", "bool", "usize"}
TOKEN_RE = re.compile(r'("(?:[^"\\]|\\.)*"|//.*|\b\d+u8\b|\b\d+\b|[A-Za-z_@][A-Za-z0-9_@.]*)')


def tokenize_line(line: str) -> list[tuple[str, tuple[int, int, int]]]:
    if line.lstrip().startswith("//"):
        return [(line, (126, 104, 112))]
    out: list[tuple[str, tuple[int, int, int]]] = []
    pos = 0
    for m in TOKEN_RE.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], FG))
        tok = m.group(0)
        if tok.startswith("//"):
            out.append((tok, (126, 104, 112)))
        elif tok.startswith('"'):
            out.append((tok, OK))
        elif tok.endswith("u8") or tok.isdigit():
            out.append((tok, GOLD))
        elif tok.startswith("@"):
            out.append((tok, (255, 150, 220)))
        elif tok in KEYWORDS:
            out.append((tok, (255, 105, 105)))
        elif tok in TYPES:
            out.append((tok, CYAN))
        else:
            out.append((tok, FG))
        pos = m.end()
    if pos < len(line):
        out.append((line[pos:], FG))
    return out


HELLO_LINES = [
    'namespace hello',
    '',
    '@c_fn("pic_entry", signal_safe: true)',
    'pub fn entry(mut out: [u8]) -> i32 {',
    '    let msg = [104u8, 101u8, 108u8, 108u8, 111u8, 32u8, 102u8, 114u8, 111u8, 109u8,',
    '               32u8, 66u8, 108u8, 111u8, 111u8, 100u8, 32u8, 80u8, 73u8, 67u8, 10u8]',
    '    let n = if out.len() < msg.len() { out.len() } else { msg.len() }',
    '    for i in 0..n {',
    '        out[i] = msg[i]',
    '    }',
    '    n.to_i32()',
    '}',
    '',
    'pub fn main() {',
    '    let buf = [0u8, 0u8, 0u8, 0u8, 0u8, 0u8, 0u8, 0u8, 0u8, 0u8]',
    '    let n = entry(mut buf)',
    '    let _ = n',
    '}',
]
PKG_LINES = [
    'Package {',
    '    name: "hello"',
    '    version: "0.0.1"',
    '    entry: "hello.main"',
    '    ffi: Ffi { symbols: ["pic_entry"] }',
    '}',
]
HELLO_TOKENS = [tokenize_line(s) for s in HELLO_LINES]
PKG_TOKENS = [tokenize_line(s) for s in PKG_LINES]


def draw_window(im: Image.Image, box: tuple[int, int, int, int], title: str, fill=EDITOR_BG) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=18, fill=fill, outline=(104, 34, 40), width=3)
    d.rounded_rectangle([x0, y0, x1, y0 + 48], radius=18, fill=EDITOR_CHROME)
    d.rectangle([x0 + 2, y0 + 34, x1 - 2, y0 + 48], fill=EDITOR_CHROME)
    d.line([x0, y0 + 48, x1, y0 + 48], fill=(70, 24, 28), width=2)
    for i, c in enumerate([(255, 95, 95), (255, 190, 90), (90, 220, 150)]):
        d.ellipse([x0 + 22 + i * 28, y0 + 17, x0 + 36 + i * 28, y0 + 31], fill=c)
    d.text((x0 + 118, y0 + 11), title, font=font(F_MONO_B, 21), fill=MUTED)
    return d


def draw_editor(
    im: Image.Image,
    t: float,
    local: float,
    filename: str,
    tokens: list[list[tuple[str, tuple[int, int, int]]]],
    active_tab: str,
) -> None:
    d = draw_window(im, (70, 70, 1850, 1010), f"{filename}  —  DRACCULA PIC example")
    # tabs
    tabs = ["hello.blood", "package.blood"]
    tx = 86
    for tab in tabs:
        active = tab == active_tab
        tw = 240 if tab == "hello.blood" else 270
        d.rounded_rectangle([tx, 118, tx + tw, 164], radius=10, fill=(38, 22, 26) if active else (22, 16, 19), outline=(110, 38, 44) if active else (54, 34, 38), width=2)
        d.text((tx + 18, 128), tab, font=font(F_MONO_B, 21), fill=RED_TEXT if active else MUTED)
        tx += tw + 8
    # gutter
    d.rectangle([72, 168, 164, 1006], fill=EDITOR_GUTTER)
    d.line([164, 168, 164, 1006], fill=(48, 28, 32), width=2)
    code_top = 196
    line_h = 41
    f_code = font(F_MONO, 24)
    f_ln = font(F_MONO, 21)
    n = len(tokens)
    step = 0.42
    k = int(local / step)
    u = (local / step) - k
    prev_i = (k - 1) % n if k > 0 else 0
    curr_i = k % n
    jump_u = min(1.0, u / 0.55)
    y_prev = code_top + prev_i * line_h + line_h / 2
    y_curr = code_top + curr_i * line_h + line_h / 2
    feet_prev = y_prev + 26
    feet_curr = y_curr + 26
    feet_y = lerp(feet_prev, feet_curr, ease_out(jump_u)) - 78 * math.sin(math.pi * jump_u)
    if jump_u < 0.70:
        pose = "jump"
    elif jump_u < 0.96:
        pose = "land"
    else:
        pose = "stand"
    # active line highlight overlay
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    y_active = code_top + curr_i * line_h
    hd.rounded_rectangle([172, y_active - 4, 1716, y_active + 32], radius=8, fill=(150, 26, 36, 82))
    hd.rectangle([172, y_active - 4, 178, y_active + 32], fill=(255, 77, 77, 220))
    im.alpha_composite(hl)
    d = ImageDraw.Draw(im)
    # code
    for i, spans in enumerate(tokens):
        y = code_top + i * line_h
        num_col = RED if i == curr_i else (105, 82, 88)
        d.text((150, y), str(i + 1), font=f_ln, fill=num_col, anchor="ra")
        x = 190
        for txt, col in spans:
            d.text((x, y), txt, font=f_code, fill=col)
            x += d.textlength(txt, font=f_code)
        if i == curr_i and int(t * 3.0) % 2 == 0:
            d.rectangle([x + 4, y + 3, x + 7, y + 29], fill=RED)
    # sprite jumps line-to-line on the right margin
    paste_sprite_feet(im, pose, 1778, feet_y, 0.30, 1.0, flip=(curr_i % 2 == 1))
    # bottom status bar
    d.line([72, 972, 1848, 972], fill=(48, 28, 32), width=2)
    d.text((190, 978), "Blood 0.0.30  ·  x86_64  ·  UTF-8  ·  Ln " + str(curr_i + 1), font=font(F_MONO, 18), fill=MUTED)
    d.text((1500, 978), "raw flat blob  ·  entry @ 0", font=font(F_MONO, 18), fill=(255, 130, 120))


# ---------- terminal ----------
def draw_terminal(im: Image.Image, title: str) -> ImageDraw.ImageDraw:
    d = draw_window(im, (90, 80, 1830, 1000), title, fill=TERM_BG)
    return d


def draw_term_line(d: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt: ImageFont.FreeTypeFont, fill, prefix: str | None = None) -> None:
    if prefix:
        d.text((x, y), prefix, font=fnt, fill=RED)
        x += d.textlength(prefix, font=fnt)
    d.text((x, y), text, font=fnt, fill=fill)


def draw_emit_terminal(im: Image.Image, t: float, local: float) -> None:
    d = draw_terminal(im, "draccula  —  pic/emit.blood  —  Blood → PIC")
    f = font(F_MONO, 24)
    fb = font(F_MONO_B, 24)
    x = 140
    y = 170
    lh = 48
    cmds = [
        ("$ ", "./bin/pic-emit --package pic/examples/hello --target linux --out hello-linux.bin", OK),
        ("", "wrote hello-linux.bin (384 bytes, entry offset 0, x86_64-unknown-linux-musl)", OK),
        ("$ ", "./bin/pic-emit --package pic/examples/hello --target windows --out hello-win.bin", OK),
        ("", "wrote hello-win.bin (412 bytes, entry offset 0, x86_64-pc-windows-msvc)", OK),
    ]
    # schedule: type command 1, output, type command 2, output, then manifest note
    t_cmd1 = 0.0
    t_out1 = 0.92
    t_cmd2 = 1.02
    t_out2 = 1.96
    t_note = 2.10
    # command 1
    typed = int(max(0.0, local - t_cmd1) * 110)
    if local >= t_cmd1:
        draw_term_line(d, x, y, cmds[0][1][:typed], f, FG, "$ ")
        if typed < len(cmds[0][1]) and int(t * 2.2) % 2 == 0:
            cx = x + d.textlength("$ ", font=f) + d.textlength(cmds[0][1][:typed], font=f) + 3
            d.rectangle([cx, y + 2, cx + 10, y + 28], fill=RED)
    if local >= t_out1:
        draw_term_line(d, x, y + lh, cmds[1][1], f, OK)
    # command 2
    typed2 = int(max(0.0, local - t_cmd2) * 110)
    if local >= t_cmd2:
        draw_term_line(d, x, y + lh * 2, cmds[2][1][:typed2], f, FG, "$ ")
        if typed2 < len(cmds[2][1]) and int(t * 2.2) % 2 == 0:
            cx = x + d.textlength("$ ", font=f) + d.textlength(cmds[2][1][:typed2], font=f) + 3
            d.rectangle([cx, y + lh * 2 + 2, cx + 10, y + lh * 2 + 28], fill=RED)
    if local >= t_out2:
        draw_term_line(d, x, y + lh * 3, cmds[3][1], f, OK)
    if local >= t_note:
        d.text((x, y + lh * 4 + 24), "raw flat x86_64 blob  ·  no imports  ·  no relocations  ·  entry offset 0", font=font(F_MONO, 23), fill=MUTED)
    # sprite dancing at bottom-right, on the window edge
    dancing_sprite(im, t, 1710, 1000, 0.38)


def draw_cli_terminal(
    im: Image.Image,
    t: float,
    local: float,
    result_reveal: float = 3.0,
    zoom_start: float = 4.0,
    zoom_dur: float = 0.9,
) -> None:
    src = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = draw_terminal(src, "alpha ❯ draccula operator  —  127.0.0.1:4301")
    f = font(F_MONO, 24)
    fb = font(F_MONO_B, 24)
    x = 140
    y = 165
    lh = 44
    # operator banner
    d.text((x, y), "╭────────────────────────────────────────────────────╮", font=f, fill=(150, 54, 62))
    d.text((x, y + lh), "│  DRACCULA  ·  operator console                      │", font=f, fill=RED_TEXT)
    d.text((x, y + lh * 2), "│  operator: alpha    server: 127.0.0.1:4301          │", font=f, fill=MUTED)
    d.text((x, y + lh * 3), "╰────────────────────────────────────────────────────╯", font=f, fill=(150, 54, 62))
    d.text((x, y + lh * 4), "◆ operator alpha joined", font=f, fill=RED)
    cmd = "pic 3385218263862899004 hello-linux.bin"
    t_cmd = 0.20
    typed = int(max(0.0, local - t_cmd) * 42)
    cy = y + lh * 6
    draw_term_line(d, x, cy, cmd[:typed], fb, WHITE, "alpha ❯ ")
    if typed < len(cmd) and int(t * 2.2) % 2 == 0:
        cx = x + d.textlength("alpha ❯ ", font=fb) + d.textlength(cmd[:typed], font=fb) + 3
        d.rectangle([cx, cy + 2, cx + 10, cy + 28], fill=RED)
    if local >= 1.55:
        d.text((x, cy + lh), "↳ task #1 queued", font=f, fill=MUTED)
    if local >= 1.80:
        d.text((x, cy + lh * 2), "▶ task 1 3385218263862899004 pic by alpha", font=f, fill=RED_TEXT)
    if local >= 2.15:
        d.text((x, cy + lh * 3), "waiting for result ...", font=f, fill=(140, 118, 124))
    # result appears, lingers for a second, then the frame zooms in on the output
    if local >= result_reveal:
        d.text((x, cy + lh * 4 + 10), "✔ result 1 3385218263862899004 pic 0 21", font=fb, fill=OK)
        d.text((x, cy + lh * 5 + 20), "┌─ result #1  ·  status 0  ·  21 B", font=f, fill=MUTED)
        d.text((x + 40, cy + lh * 6 + 30), "hello from Blood PIC", font=fb, fill=OK)
    zt = clamp01((local - zoom_start) / zoom_dur)
    if zt > 0.0:
        zoom = 1.0 + 0.75 * ease_out(zt)
        cw = W / zoom
        ch = H / zoom
        focus_x, focus_y = 520.0, 690.0
        x0 = min(max(0.0, focus_x - cw / 2.0), W - cw)
        y0 = min(max(0.0, focus_y - ch / 2.0), H - ch)
        src = src.resize((W, H), Image.Resampling.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    im.alpha_composite(src)
    # sprite stays full-frame and keeps dancing on the bottom edge
    dancing_sprite(im, t, 1700, 1000, 0.40)


def draw_memory_section(im: Image.Image, t: float, local: float) -> None:
    im.alpha_composite(HORROR_BG.convert("RGBA"))
    g = DISC_GLOW.copy()
    pulse = 0.6 + 0.4 * math.sin(2 * math.pi * 2.2 * local)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.22 + 0.30 * pulse)))))
    im.alpha_composite(g)
    draw_bats(im, t)
    d = ImageDraw.Draw(im)
    # title
    title = MEM_TITLE
    flick = 1.0 + 0.04 * math.sin(2 * math.pi * 4.0 * local)
    title = ImageEnhance.Brightness(title).enhance(flick)
    im.alpha_composite(title, ((W - title.width) // 2, 34))
    d = ImageDraw.Draw(im)
    # flash on drop
    fl = flash(local, 0.0, 0.35)
    if fl > 0:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 230, int(120 * fl))))
        d = ImageDraw.Draw(im)

    # left pipeline panel
    d.rounded_rectangle([90, 250, 960, 900], radius=18, fill=(16, 11, 13, 230), outline=(104, 34, 40), width=3)
    d.text((130, 276), "BEACON  ·  in-memory PIC loader", font=font(F_MONO_B, 24), fill=RED_TEXT)
    steps = [
        ("mmap / VirtualAlloc  RW", "allocate page-rounded code buffer"),
        ("copy raw PIC blob", "384 B  ·  entry offset 0"),
        ("mprotect / VirtualProtect  RX", "no write  ·  no execute-from-disk"),
        ("call pic_entry(out, 64K)", "indirect call into mapped blob"),
        ("munmap / VirtualFree", "zero bytes written to disk"),
    ]
    active = min(len(steps) - 1, int(local / 0.42))
    sy = 360
    for i, (head, sub) in enumerate(steps):
        done = i < active
        cur = i == active
        col = OK if done else (GOLD if cur else MUTED)
        outline = (72, 230, 170) if done else ((255, 214, 96) if cur else (64, 38, 42))
        d.rounded_rectangle([130, sy, 920, sy + 84], radius=12, fill=(26, 18, 21) if not cur else (38, 24, 26), outline=outline, width=3 if cur else 2)
        d.text((154, sy + 12), ("✓ " if done else ("▶ " if cur else "○ ")) + head, font=font(F_MONO_B, 25), fill=col)
        d.text((180, sy + 48), sub, font=font(F_MONO, 20), fill=MUTED)
        sy += 100

    # right result panel
    d.rounded_rectangle([1000, 250, 1830, 900], radius=18, fill=(12, 10, 12, 235), outline=(104, 34, 40), width=3)
    d.text((1040, 276), "OPERATOR  ·  result", font=font(F_MONO_B, 24), fill=RED_TEXT)
    d.text((1040, 340), "alpha ❯ pic 3385218263862899004 hello-linux.bin", font=font(F_MONO, 22), fill=FG)
    d.text((1040, 410), "┌─ result #1  ·  status 0  ·  21 B", font=font(F_MONO, 24), fill=MUTED)
    d.text((1080, 476), "hello from Blood PIC", font=font(F_MONO_B, 46), fill=OK)
    d.text((1040, 570), "└─", font=font(F_MONO, 24), fill=MUTED)
    d.text((1040, 650), "beacon  debian12  ·  Linux/x86_64", font=font(F_MONO, 23), fill=FG)
    d.text((1040, 700), "payload  384 B raw flat x86_64 PIC", font=font(F_MONO, 23), fill=FG)
    d.text((1040, 750), "memory-only  ·  no file written to disk", font=font(F_MONO_B, 24), fill=GOLD)
    # sprite dancing on the bottom edge
    dancing_sprite(im, t, 1710, 1005, 0.44)


def draw_frame(im: Image.Image, t: float) -> None:
    # timeline
    if t < DISCLAIMER_END:
        draw_disclaimer(im, t)
        return
    if t < TITLE_END:
        draw_original_title(im, t, t - DISCLAIMER_END, outro=False)
        return
    if t < MEMORY_END:
        draw_memory_section(im, t, t - TITLE_END)
        return
    if t < HELLO_END:
        draw_editor(im, t, t - MEMORY_END, "hello.blood", HELLO_TOKENS, "hello.blood")
        return
    if t < PACKAGE_END:
        draw_editor(im, t, t - HELLO_END, "package.blood", PKG_TOKENS, "package.blood")
        return
    if t < EMIT_END:
        draw_emit_terminal(im, t, t - PACKAGE_END)
        return
    if t < CLI_END:
        draw_cli_terminal(im, t, t - EMIT_END)
        return
    draw_original_title(im, t, t - CLI_END, outro=True)


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    audio = Path(sys.argv[2]) if len(sys.argv) > 2 else AUDIO
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = int(round(DURATION * FPS))
    # Use NVENC when available, fall back to libx264.
    enc = ["-c:v", "libx264", "-preset", "fast", "-crf", "18"]
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True)
    if "h264_nvenc" in probe.stdout:
        enc = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0"]
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        *enc,
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
        "-shortest", "-movflags", "+faststart", str(out),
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
    print(f"wrote {out} ({frames} frames, {DURATION:.3f}s @ {FPS}fps), ffmpeg rc {rc}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
