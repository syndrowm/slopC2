#!/usr/bin/env python3
"""Render the DRACCULA 0.0.4 release film.

Storyboard (140 BPM industrial groove-metal score, 12 bars / 20.571 s):
  0.00- 1.20  Halloween disclaimer card
  1.20- 3.80  REBRAND: SLOP C2 is stomped by the DRACCULA logo (red CC)
  3.80- 5.80  Blood PIC emitter: pic/emit.blood, no Python
  5.80- 8.40  modular process injection: pic/modules/inject -> teamserver -> beacon
  8.40-11.40  operator CLI: inject <beacon> <pid> hello-linux.bin -> hello from Blood PIC
 11.40-13.80  pic/modules/inject/package.blood manifest; Clot jumps line to line
 13.80-16.20  pic/modules/inject/src/inject.blood source; Clot jumps line to line
 16.20-18.80  0.0.4 recap: rebrand, Blood PIC emitter, modular process injection
 18.80-20.57  DRACCULA 0.0.4 outro
"""
from __future__ import annotations

import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASSETS = ROOT / "marketing" / "bloodshot" / "assets"
OUT = ROOT / "media" / "release-0.0.4.mp4"
AUDIO = ASSETS / "draccula_metal.wav"
FPS = 30
DURATION = 20.5714
W, H = 1920, 1080

DISCLAIMER_END = 1.2
REBRAND_END = 3.8
EMIT_END = 5.8
ARCH_END = 8.4
INJECT_CLI_END = 11.4
MODULE_PKG_END = 13.8
MODULE_SRC_END = 16.2
RECAP_END = 18.8

sys.path.insert(0, str(HERE))
import make_release_video as mrv  # noqa: E402

RED = mrv.RED
RED_TEXT = mrv.RED_TEXT
FG = mrv.FG
MUTED = mrv.MUTED
OK = mrv.OK
GOLD = mrv.GOLD
CYAN = mrv.CYAN
WHITE = mrv.WHITE
EDITOR_BG = mrv.EDITOR_BG
EDITOR_CHROME = mrv.EDITOR_CHROME
EDITOR_GUTTER = mrv.EDITOR_GUTTER


def render_wordmark(parts: list[str], size: int, colors: list[tuple[int, int, int]], stroke: int = 10) -> Image.Image:
    """Render a Creepster wordmark with per-part colors, dark outline, and red glow."""
    f = mrv.font(mrv.F_CREEP, size)
    probe = ImageDraw.Draw(Image.new("L", (10, 10)))
    full = "".join(parts)
    bbox = probe.textbbox((0, 0), full, font=f, stroke_width=stroke)
    pad = 70
    w = int(bbox[2] - bbox[0]) + pad * 2
    h = int(bbox[3] - bbox[1]) + pad * 2
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    x = pad - bbox[0]
    y = pad - bbox[1]
    for part in parts:
        dm.text((x, y), part, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        x += dm.textlength(part, font=f)
    glow = Image.new("RGBA", (w, h), (255, 40, 40, 0))
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(min(255, v * 0.88))))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(glow)
    d = ImageDraw.Draw(out)
    x = pad - bbox[0]
    for part, col in zip(parts, colors):
        d.text((x, y), part, font=f, fill=col, stroke_width=stroke, stroke_fill=(22, 4, 6, 255))
        x += d.textlength(part, font=f)
    return out


def fit_width(im: Image.Image, max_w: int) -> Image.Image:
    if im.width <= max_w:
        return im
    s = max_w / im.width
    return im.resize((int(im.width * s), int(im.height * s)), Image.Resampling.LANCZOS)


OLD_LOGO = fit_width(render_wordmark(["SLOP ", "C2"], 168, [(205, 198, 202), (255, 120, 120)], stroke=9), 1120)
NEW_LOGO = fit_width(render_wordmark(["DRA", "CC", "ULA"], 212, [WHITE, RED, WHITE], stroke=11), 1500)
OUTRO_LOGO = fit_width(render_wordmark(["DRA", "CC", "ULA"], 172, [WHITE, RED, WHITE], stroke=10), 1180)


def backdrop(im: Image.Image, t: float, pulse_speed: float = 1.7) -> None:
    im.alpha_composite(mrv.HORROR_BG.convert("RGBA"))
    g = mrv.DISC_GLOW.copy()
    pulse = 0.50 + 0.50 * math.sin(2 * math.pi * pulse_speed * t + 0.8)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.22 + 0.30 * pulse)))))
    im.alpha_composite(g)
    mrv.draw_bats(im, t)


def draw_rebrand(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 1.9)
    d = ImageDraw.Draw(im)
    impact = 0.74

    # old SLOP C2 logo sits there until the DRACCULA logo lands on it
    old_cx, old_cy = W // 2, 390
    if local < impact:
        shake = 5.0 * math.sin(local * 55.0)
        old = OLD_LOGO
        if local > 0.42:
            s = 1.0 + 0.04 * math.sin((local - 0.42) * 34.0)
            old = old.resize((int(old.width * s), int(old.height * s)), Image.Resampling.LANCZOS)
        old = ImageEnhance.Brightness(old).enhance(0.78)
        im.alpha_composite(old, (old_cx - old.width // 2 + int(shake), old_cy - old.height // 2))
        d = ImageDraw.Draw(im)
        mrv.text_center(d, 575, "0.0.3  ·  SLOP C2", mrv.font(mrv.F_CREEP, 58), (190, 175, 180), 3, (30, 6, 8))
    else:
        # shattered pieces of the old mark
        age = local - impact
        rnd = random.Random(13)
        ox = old_cx - OLD_LOGO.width // 2
        oy = old_cy - OLD_LOGO.height // 2
        for i in range(26):
            sx = ox + rnd.randint(40, OLD_LOGO.width - 40)
            sy = oy + rnd.randint(40, OLD_LOGO.height - 40)
            sw = rnd.randint(26, 92)
            sh = rnd.randint(14, 58)
            vx = rnd.uniform(-760, 760)
            vy = rnd.uniform(-520, 260)
            px = sx + vx * age
            py = sy + vy * age + 900 * age * age
            alpha = max(0, int(220 * (1.0 - age / 0.95)))
            if alpha > 0:
                d.rectangle([px, py, px + sw, py + sh], fill=(130, 112, 120, alpha), outline=(40, 16, 20, alpha))

    # DRACCULA logo drops in and stomps the old mark
    if local > 0.42:
        if local < impact:
            u = mrv.ease_out((local - 0.42) / (impact - 0.42))
            new_y = mrv.lerp(-360, 285, u)
            new_scale = mrv.lerp(1.55, 1.0, u)
        else:
            age = local - impact
            bounce = 1.0 + 0.10 * math.exp(-age * 18.0) * math.cos(age * 30.0)
            new_scale = max(1.0, bounce)
            new_y = 285 - 18 * math.exp(-age * 16.0) * abs(math.sin(age * 24.0))
        logo = NEW_LOGO
        if abs(new_scale - 1.0) > 0.001:
            logo = logo.resize((max(1, int(logo.width * new_scale)), max(1, int(logo.height * new_scale))), Image.Resampling.LANCZOS)
        shake_x = 0
        if local >= impact:
            age = local - impact
            shake_x = int(18 * max(0.0, 1.0 - age / 0.28) * math.sin(age * 90.0))
        flick = 1.0 + 0.05 * math.sin(2 * math.pi * 5.0 * local)
        logo = ImageEnhance.Brightness(logo).enhance(flick)
        im.alpha_composite(logo, ((W - logo.width) // 2 + shake_x, int(new_y) - logo.height // 2))
        d = ImageDraw.Draw(im)

    fl = mrv.flash(local, impact, 0.30)
    if fl > 0:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 235, 225, int(150 * fl))))
        d = ImageDraw.Draw(im)

    if local >= impact + 0.12:
        reveal = mrv.ramp(local, impact + 0.12, 0.35)
        mrv.text_center(d, 610, "0.0.4", mrv.font(mrv.F_CREEP, 118), WHITE, 3, (40, 6, 8), alpha=reveal)
        mrv.text_center(d, 750, "ENGAGEMENT OPERATIONS", mrv.font(mrv.F_CREEP, 66), (255, 176, 120), 3, (40, 6, 8), alpha=reveal)
        mrv.text_center(d, 845, "REBRAND  ·  BLOOD PIC EMITTER  ·  MODULAR PROCESS INJECTION", mrv.font(mrv.F_SANS, 25), MUTED, alpha=reveal)

    mrv.dancing_sprite(im, t, 1640, 1035, 0.44)


# ---------- Blood PIC emitter ----------
EMIT_LINES = [
    "// Blood PIC emitter: compile a Blood package to raw flat PIC",
    "namespace c2.pic_emit",
    "",
    'const SYMBOL: str = "pic_entry"',
    "const ABI_VERSION: u64 = 2u64",
    'const MANIFEST_SCHEMA: str = "draccula.pic.manifest.v2"',
    "",
    "fn run_checked(program: str, args: Vec<str>, cwd: str)",
    "    -> std.sys.Output needs { std.sys.Process } fails { EmitError } {",
    "    let out = std.sys.Process.run(program, args, cwd)?",
    "    if out.status != 0 { return EmitError { message: out.stderr } }",
    "    out",
    "}",
    "",
    "fn compile_objects(shard: str, triple: str, work: str, pic_dir: str)",
    "    -> (str, str, str) needs { std.sys.Process } fails { EmitError } {",
    "    let shard_o = std.path.join(work, \"pic.o\")",
    "    let rt_o = std.path.join(work, \"pic_rt.o\")",
    "    let inject_o = std.path.join(work, \"pic_inject.o\")",
    "    ...",
    "}",
]
EMIT_TOKENS = [mrv.tokenize_line(s) for s in EMIT_LINES]

INJECT_LINES = [
    "namespace inject",
    "",
    "extern service InjectRt {",
    '    @target(os: "linux")',
    '    fn inject_linux(pid: u32, payload: [u8], mut out: [u8]) -> i32',
    '        = "pic_inject_linux"',
    '    @target(os: "windows")',
    '    fn inject_windows(pid: u32, payload: [u8], mut out: [u8]) -> i32',
    '        = "pic_inject_windows"',
    "}",
    "",
    '@c_fn("pic_entry", signal_safe: true)',
    "pub fn entry(mut out: [u8], input: [u8]) -> i32 needs { InjectRt } {",
    "    if input.len() < 8u64 { return -1 }",
    "    let pid = read_u32(input, 0u64)",
    "    let plen = read_u32(input, 4u64).to_u64()",
    "    let payload = input[8u64..8u64 + plen]",
    "    if std.os.target() is .Windows {",
    "        InjectRt.inject_windows(pid, payload, mut out)",
    "    } else {",
    "        InjectRt.inject_linux(pid, payload, mut out)",
    "    }",
    "}",
]
INJECT_TOKENS = [mrv.tokenize_line(s) for s in INJECT_LINES]
PKG_LINES = [
    "Package {",
    '    name: "inject"',
    '    version: "0.0.1"',
    '    entry: "inject.main"',
    '    ffi: Ffi { symbols: ["pic_entry", "pic_inject_linux", "pic_inject_windows"] }',
    "}",
]
PKG_TOKENS = [mrv.tokenize_line(s) for s in PKG_LINES]


def draw_code_window(
    im: Image.Image,
    box: tuple[int, int, int, int],
    title: str,
    tokens: list[list[tuple[str, tuple[int, int, int]]]],
    active: int,
    local: float,
    sprite_cx: int | None = None,
) -> None:
    d = mrv.draw_window(im, box, title, fill=EDITOR_BG)
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 2, y0 + 52, x0 + 86, y1 - 2], fill=EDITOR_GUTTER)
    d.line([x0 + 86, y0 + 52, x0 + 86, y1 - 2], fill=(48, 28, 32), width=2)
    code_top = y0 + 72
    line_h = 30
    f_code = mrv.font(mrv.F_MONO, 17)
    f_ln = mrv.font(mrv.F_MONO, 15)
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    y_active = code_top + active * line_h
    hd.rounded_rectangle([x0 + 92, y_active - 3, x1 - 24, y_active + 26], radius=7, fill=(150, 26, 36, 78))
    hd.rectangle([x0 + 92, y_active - 3, x0 + 98, y_active + 26], fill=(255, 77, 77, 220))
    im.alpha_composite(hl)
    d = ImageDraw.Draw(im)
    for i, spans in enumerate(tokens):
        y = code_top + i * line_h
        d.text((x0 + 74, y), str(i + 1), font=f_ln, fill=RED if i == active else (105, 82, 88), anchor="ra")
        x = x0 + 110
        for txt, col in spans:
            d.text((x, y), txt, font=f_code, fill=col)
            x += d.textlength(txt, font=f_code)
        if i == active and int(local * 4.0) % 2 == 0:
            d.rectangle([x + 3, y + 2, x + 6, y + 21], fill=RED)
    if sprite_cx is not None:
        feet_y = code_top + active * line_h + 30
        mrv.paste_sprite_feet(im, "jump" if int(local * 4.0) % 2 == 0 else "land", sprite_cx, feet_y, 0.27, 1.0, flip=(active % 2 == 1))
    d.line([x0 + 2, y1 - 36, x1 - 2, y1 - 36], fill=(48, 28, 32), width=2)
    d.text((x0 + 110, y1 - 30), "Blood 0.0.30  ·  x86_64  ·  UTF-8  ·  Ln " + str(active + 1), font=mrv.font(mrv.F_MONO, 16), fill=MUTED)
    d.text((x1 - 30, y1 - 30), "raw flat blob  ·  entry @ 0", font=mrv.font(mrv.F_MONO, 16), fill=(255, 130, 120), anchor="ra")


def draw_emit_blood(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 2.0)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 74), "BLOOD PIC EMITTER", font=mrv.font(mrv.F_CREEP, 92), fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 142), "pic/emit.blood  ·  emitter written in Blood  ·  no Python", font=mrv.font(mrv.F_MONO_B, 25), fill=CYAN, anchor="mm")
    active = min(len(EMIT_TOKENS) - 1, int(max(0.0, local - 0.15) / 0.16) % len(EMIT_TOKENS))
    draw_code_window(im, (60, 190, 920, 950), "pic/emit.blood  —  DRACCULA PIC emitter", EMIT_TOKENS, active, local, sprite_cx=870)
    d = mrv.draw_window(im, (940, 190, 1860, 950), "pic-emit  —  Blood → raw PIC", fill=mrv.TERM_BG)
    x, y, lh = 975, 270, 52
    f = mrv.font(mrv.F_MONO, 17)
    fb = mrv.font(mrv.F_MONO_B, 17)
    cmd1 = "./bin/pic-emit --package pic/examples/hello --target linux --out hello-linux.bin"
    cmd2 = "./bin/pic-emit --package pic/examples/hello --target windows --out hello-win.bin"
    typed1 = int(max(0.0, local - 0.10) * 105)
    d.text((x, y), "$ ", font=fb, fill=RED)
    d.text((x + d.textlength("$ ", font=fb), y), cmd1[:typed1], font=f, fill=FG)
    if typed1 < len(cmd1) and int(t * 2.4) % 2 == 0:
        cx = x + d.textlength("$ ", font=fb) + d.textlength(cmd1[:typed1], font=f) + 3
        d.rectangle([cx, y + 2, cx + 9, y + 26], fill=RED)
    if local >= 0.72:
        d.text((x, y + lh), "wrote hello-linux.bin  (384 B  ·  entry @ 0  ·  x86_64)", font=f, fill=OK)
    typed2 = int(max(0.0, local - 0.82) * 105)
    if local >= 0.82:
        d.text((x, y + lh * 2), "$ ", font=fb, fill=RED)
        d.text((x + d.textlength("$ ", font=fb), y + lh * 2), cmd2[:typed2], font=f, fill=FG)
    if local >= 1.46:
        d.text((x, y + lh * 3), "wrote hello-win.bin  (412 B  ·  entry @ 0  ·  x86_64)", font=f, fill=OK)
    if local >= 1.55:
        d.rounded_rectangle([975, 690, 1820, 850], radius=14, fill=(26, 16, 20), outline=(110, 38, 44), width=3)
        d.text((1005, 716), "emitter in Blood  ·  no Python emitter", font=fb, fill=CYAN)
        d.text((1005, 770), "pic/emit.blood  →  clang-19 / lld-link-19  →  flat blob", font=f, fill=FG)
        d.text((1005, 812), "manifest: draccula.pic.manifest.v2", font=f, fill=MUTED)
    mrv.dancing_sprite(im, t, 1720, 1020, 0.38)


# ---------- modular process injection ----------
def draw_inject_arch(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 2.1)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 74), "MODULAR PROCESS INJECTION", font=mrv.font(mrv.F_CREEP, 92), fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 142), "pic/modules/inject  ·  a Blood PIC module  ·  the beacon stays clean", font=mrv.font(mrv.F_MONO_B, 25), fill=CYAN, anchor="mm")

    # three-stage architecture cards
    cards = [
        (70, 230, 610, 760, "MODULE  ·  pic/modules/inject", [
            ("inject.blood", WHITE),
            ("Blood PIC module", RED_TEXT),
            ("ABI v2 input:", FG),
            ("u32 pid + u32 len + payload", GOLD),
            ("emit →", MUTED),
            ("bin/inject-linux.bin", OK),
            ("bin/inject-win.bin", OK),
        ]),
        (690, 230, 1230, 760, "TEAMSERVER", [
            ("inject <id> <pid> <blob>", WHITE),
            ("loads module for beacon OS", FG),
            ("packs PID + payload", GOLD),
            ("sends normal PIC task", CYAN),
            ("beacon has no injector", OK),
            ("code and no injection FFI", OK),
            ("", MUTED),
        ]),
        (1310, 230, 1850, 760, "BEACON  ·  generic PIC loader", [
            ("mmap / VirtualAlloc  RW", FG),
            ("copy module + input", FG),
            ("mprotect / VirtualProtect  RX", FG),
            ("call pic_entry(...)", CYAN),
            ("→ remote PID", WHITE),
            ("Linux  ptrace + remote mmap", RED_TEXT),
            ("Windows  CreateRemoteThread", RED_TEXT),
        ]),
    ]
    stage = min(2, int(max(0.0, local - 0.15) / 0.65))
    for idx, (x0, y0, x1, y1, head, lines) in enumerate(cards):
        hot = idx == stage
        d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(16, 11, 13, 238) if not hot else (28, 17, 20, 242), outline=(255, 77, 77) if hot else (104, 34, 40), width=4 if hot else 3)
        d.text((x0 + 28, y0 + 24), head, font=mrv.font(mrv.F_MONO_B, 22), fill=RED_TEXT if hot else MUTED)
        yy = y0 + 88
        for txt, col in lines:
            if txt:
                d.text((x0 + 30, yy), txt, font=mrv.font(mrv.F_MONO_B if col in (WHITE, RED_TEXT, OK, GOLD) else mrv.F_MONO, 22), fill=col)
            yy += 52

    # arrows between cards
    for ax, bx in [(610, 690), (1230, 1310)]:
        ay = 500
        d.line([ax + 10, ay, bx - 12, ay], fill=RED, width=5)
        d.polygon([(bx - 12, ay), (bx - 28, ay - 12), (bx - 28, ay + 12)], fill=RED)
        for k in range(2):
            p = ((local * 0.85 + k * 0.5) % 1.0)
            px = mrv.lerp(ax + 12, bx - 22, p)
            d.ellipse([px - 7, ay - 7, px + 7, ay + 7], fill=GOLD)

    # result bar
    if local >= 1.35:
        d.rounded_rectangle([160, 810, 1760, 925], radius=16, fill=(22, 15, 18), outline=(72, 230, 170), width=3)
        d.text((190, 832), "REMOTE PID 2314", font=mrv.font(mrv.F_MONO_B, 25), fill=GOLD)
        d.text((590, 828), "→  hello from Blood PIC", font=mrv.font(mrv.F_MONO_B, 38), fill=OK)
        d.text((190, 878), "injected module  bin/inject-linux.bin  ·  payload  hello-linux.bin  ·  no file written to disk", font=mrv.font(mrv.F_MONO, 20), fill=MUTED)

    mrv.dancing_sprite(im, t, 1680, 1035, 0.44)


# ---------- operator CLI injection ----------
def draw_inject_cli(im: Image.Image, t: float, local: float) -> None:
    src = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = mrv.draw_terminal(src, "alpha ❯ draccula operator  —  127.0.0.1:4401")
    f = mrv.font(mrv.F_MONO, 24)
    fb = mrv.font(mrv.F_MONO_B, 24)
    x, y, lh = 140, 165, 44
    d.text((x, y), "╭────────────────────────────────────────────────────╮", font=f, fill=(150, 54, 62))
    d.text((x, y + lh), "│  DRACCULA  ·  operator console                      │", font=f, fill=RED_TEXT)
    d.text((x, y + lh * 2), "│  operator: alpha    server: 127.0.0.1:4401          │", font=f, fill=MUTED)
    d.text((x, y + lh * 3), "╰────────────────────────────────────────────────────╯", font=f, fill=(150, 54, 62))
    d.text((x, y + lh * 4), "◆ operator alpha joined", font=f, fill=RED)
    cmd = "inject 17431446364959872606 2314 hello-linux.bin"
    typed = int(max(0.0, local - 0.20) * 42)
    cy = y + lh * 6
    d.text((x, cy), "alpha ❯ ", font=fb, fill=RED)
    d.text((x + d.textlength("alpha ❯ ", font=fb), cy), cmd[:typed], font=fb, fill=WHITE)
    if typed < len(cmd) and int(t * 2.2) % 2 == 0:
        cx = x + d.textlength("alpha ❯ ", font=fb) + d.textlength(cmd[:typed], font=fb) + 3
        d.rectangle([cx, cy + 2, cx + 10, cy + 28], fill=RED)
    if local >= 1.55:
        d.text((x, cy + lh), "↳ task #1 queued", font=f, fill=MUTED)
    if local >= 1.78:
        d.text((x, cy + lh * 2), "▶ task 1 17431446364959872606 inject by alpha", font=f, fill=RED_TEXT)
    if local >= 1.98:
        d.text((x, cy + lh * 3), "loading bin/inject-linux.bin  ·  pic/modules/inject", font=f, fill=CYAN)
    if local >= 2.18:
        d.text((x, cy + lh * 4 + 10), "✔ result 1 17431446364959872606 inject 0 21", font=fb, fill=OK)
        d.text((x, cy + lh * 5 + 20), "┌─ result #1  ·  status 0  ·  21 B", font=f, fill=MUTED)
        d.text((x + 40, cy + lh * 6 + 30), "hello from Blood PIC", font=fb, fill=OK)
        d.text((x, cy + lh * 7 + 40), "└─", font=f, fill=MUTED)
        d.text((x, cy + lh * 8 + 20), "remote pid 2314  ·  module bin/inject-linux.bin", font=mrv.font(mrv.F_MONO, 20), fill=MUTED)
    if local >= 2.55:
        d.text((x, cy + lh * 9 + 12), "windows path  bin/inject-win.bin  →  CreateRemoteThread", font=mrv.font(mrv.F_MONO_B, 21), fill=RED_TEXT)
    zt = mrv.clamp01((local - 2.25) / 0.65)
    if zt > 0.0:
        zoom = 1.0 + 0.72 * mrv.ease_out(zt)
        cw, ch = W / zoom, H / zoom
        focus_x, focus_y = 610.0, 650.0
        x0 = min(max(0.0, focus_x - cw / 2.0), W - cw)
        y0 = min(max(0.0, focus_y - ch / 2.0), H - ch)
        src = src.resize((W, H), Image.Resampling.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    im.alpha_composite(src)
    mrv.dancing_sprite(im, t, 1680, 1015, 0.42)


# ---------- module manifest and source ----------
def draw_module_package(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 2.3)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 70), "PIC MODULE MANIFEST", font=mrv.font(mrv.F_CREEP, 88), fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 132), "pic/modules/inject/package.blood  ·  ABI v2 module contract", font=mrv.font(mrv.F_MONO_B, 24), fill=CYAN, anchor="mm")
    active = min(len(PKG_TOKENS) - 1, int(max(0.0, local - 0.10) / 0.34) % len(PKG_TOKENS))
    draw_code_window(im, (70, 175, 1250, 1010), "pic/modules/inject/package.blood  —  DRACCULA PIC module", PKG_TOKENS, active, local, sprite_cx=1200)
    d.rounded_rectangle([1290, 230, 1850, 900], radius=18, fill=(16, 11, 13, 238), outline=(104, 34, 40), width=3)
    d.text((1324, 260), "MODULE", font=mrv.font(mrv.F_MONO_B, 24), fill=RED_TEXT)
    d.text((1324, 312), "pic/modules/inject", font=mrv.font(mrv.F_MONO_B, 30), fill=WHITE)
    d.text((1324, 390), "ABI v2  ·  entry pic_entry", font=mrv.font(mrv.F_MONO, 22), fill=MUTED)
    d.text((1324, 456), "input", font=mrv.font(mrv.F_MONO_B, 22), fill=GOLD)
    d.text((1324, 494), "u32 pid", font=mrv.font(mrv.F_MONO, 23), fill=FG)
    d.text((1324, 532), "u32 payload_len", font=mrv.font(mrv.F_MONO, 23), fill=FG)
    d.text((1324, 570), "+ payload bytes", font=mrv.font(mrv.F_MONO, 23), fill=FG)
    d.text((1324, 648), "artifacts", font=mrv.font(mrv.F_MONO_B, 22), fill=CYAN)
    d.text((1324, 686), "bin/inject-linux.bin", font=mrv.font(mrv.F_MONO, 22), fill=OK)
    d.text((1324, 724), "bin/inject-win.bin", font=mrv.font(mrv.F_MONO, 22), fill=OK)
    d.text((1324, 804), "loaded on demand", font=mrv.font(mrv.F_MONO_B, 22), fill=RED_TEXT)
    d.text((1324, 842), "beacon carries no injector", font=mrv.font(mrv.F_MONO, 21), fill=MUTED)


def draw_recap(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 1.9)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 82), "DRACCULA 0.0.4", font=mrv.font(mrv.F_CREEP, 92), fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 154), "ENGAGEMENT OPERATIONS", font=mrv.font(mrv.F_MONO_B, 28), fill=MUTED, anchor="mm")
    cards = [
        ("REBRAND", "SLOP C2 → DRACCULA", "0.0.3 → 0.0.4 · red CC · Creepster"),
        ("BLOOD PIC EMITTER", "pic/emit.blood", "Linux + Windows blobs · no Python"),
        ("MODULAR INJECTION", "pic/modules/inject", "remote PID · beacon stays clean"),
    ]
    for i, (head, big, sub) in enumerate(cards):
        x0 = 110 + i * 590
        hot = min(2, int(max(0.0, local - 0.15) / 0.55)) == i
        d.rounded_rectangle([x0, 300, x0 + 540, 760], radius=20, fill=(22, 14, 17, 242) if not hot else (34, 20, 23, 245), outline=(255, 77, 77) if hot else (104, 34, 40), width=4 if hot else 3)
        d.text((x0 + 34, 344), head, font=mrv.font(mrv.F_MONO_B, 25), fill=RED_TEXT if hot else MUTED)
        d.text((x0 + 34, 448), big, font=mrv.font(mrv.F_MONO_B, 31), fill=WHITE)
        d.text((x0 + 34, 526), sub, font=mrv.font(mrv.F_MONO, 23), fill=OK if hot else MUTED)
        d.text((x0 + 34, 650), "0.0.4", font=mrv.font(mrv.F_CREEP, 70), fill=(255, 120, 90))
    d.text((W // 2, 858), "github.com/syndrowm/draccula  ·  for authorized red-team use only", font=mrv.font(mrv.F_SANS, 25), fill=MUTED, anchor="mm")
    mrv.dancing_sprite(im, t, 1640, 1035, 0.44)


def draw_module_editor(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 2.3)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 70), "PIC MODULE SOURCE", font=mrv.font(mrv.F_CREEP, 88), fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 132), "pic/modules/inject/src/inject.blood  ·  Clot jumps line to line", font=mrv.font(mrv.F_MONO_B, 24), fill=CYAN, anchor="mm")
    active = min(len(INJECT_TOKENS) - 1, int(max(0.0, local - 0.10) / 0.15) % len(INJECT_TOKENS))
    draw_code_window(im, (70, 175, 1850, 1010), "pic/modules/inject/src/inject.blood  —  DRACCULA PIC module", INJECT_TOKENS, active, local, sprite_cx=1760)


def draw_outro(im: Image.Image, t: float, local: float) -> None:
    backdrop(im, t, 1.8)
    d = ImageDraw.Draw(im)
    logo = OUTRO_LOGO
    if local < 0.18:
        s = 1.12 - 0.12 * mrv.ease_out(local / 0.18)
        logo = logo.resize((int(logo.width * s), int(logo.height * s)), Image.Resampling.LANCZOS)
    flick = 1.0 + 0.05 * math.sin(2 * math.pi * 5.0 * local)
    logo = ImageEnhance.Brightness(logo).enhance(flick)
    im.alpha_composite(logo, ((W - logo.width) // 2, 100))
    d = ImageDraw.Draw(im)
    mrv.text_center(d, 420, "0.0.4", mrv.font(mrv.F_CREEP, 118), WHITE, 3, (40, 6, 8))
    mrv.text_center(d, 570, "ENGAGEMENT OPERATIONS", mrv.font(mrv.F_CREEP, 68), (255, 176, 120), 3, (40, 6, 8))
    mrv.text_center(d, 680, "REBRAND  ·  BLOOD PIC EMITTER  ·  MODULAR PROCESS INJECTION", mrv.font(mrv.F_BOLD, 27), FG)
    mrv.text_center(d, 758, "github.com/syndrowm/draccula", mrv.font(mrv.F_BOLD, 38), FG)
    mrv.text_center(d, 824, "for authorized red-team use only", mrv.font(mrv.F_SANS, 27), MUTED)
    mrv.dancing_sprite(im, t, 1620, 1035, 0.44)


def draw_frame(im: Image.Image, t: float) -> None:
    if t < DISCLAIMER_END:
        mrv.draw_disclaimer(im, t)
        return
    if t < REBRAND_END:
        draw_rebrand(im, t, t - DISCLAIMER_END)
        return
    if t < EMIT_END:
        draw_emit_blood(im, t, t - REBRAND_END)
        return
    if t < ARCH_END:
        draw_inject_arch(im, t, t - EMIT_END)
        return
    if t < INJECT_CLI_END:
        draw_inject_cli(im, t, t - ARCH_END)
        return
    if t < MODULE_PKG_END:
        draw_module_package(im, t, t - INJECT_CLI_END)
        return
    if t < MODULE_SRC_END:
        draw_module_editor(im, t, t - MODULE_PKG_END)
        return
    if t < RECAP_END:
        draw_recap(im, t, t - MODULE_SRC_END)
        return
    draw_outro(im, t, t - RECAP_END)


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    audio = Path(sys.argv[2]) if len(sys.argv) > 2 else AUDIO
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = int(round(DURATION * FPS))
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
