#!/usr/bin/env python3
"""Render the DRACCULA 0.0.3 release film.

Storyboard (140 BPM London drill/grime score, 12 bars / 20.571 s):
  0.00- 1.20  Halloween disclaimer card
  1.20- 3.43  DRACCULA 0.0.3 / ENGAGEMENT OPERATIONS title
  3.43- 6.86  CHUNKED TRANSPORT: 1.2 MB -> 64 KiB CHUNK frames -> KCP -> reassembly
  6.86-10.29  operator upload: 1.2 MB in, 19 chunks, task result
 10.29-13.71  operator download: 1.2 MB out, SHA-256 match
 13.71-17.14  large exec result: 540,515 bytes through chunked transport
 17.14-20.57  outro
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASSETS = ROOT / "marketing" / "bloodshot" / "assets"
OUT = ROOT / "media" / "release-0.0.3.mp4"
AUDIO = ASSETS / "draccula_drill_grime.wav"
FPS = 30
DURATION = 20.5714
W, H = 1920, 1080

DISCLAIMER_END = 1.2
TITLE_END = 3.4286
CHUNK_END = 6.8571
UPLOAD_END = 10.2857
DOWNLOAD_END = 13.7143
EXEC_END = 17.1429

sys.path.insert(0, str(HERE))
import make_release_video as mrv  # noqa: E402


def draw_title(im: Image.Image, t: float, local: float, outro: bool = False) -> None:
    im.alpha_composite(mrv.HORROR_BG.convert("RGBA"))
    g = mrv.DISC_GLOW.copy()
    pulse = 0.50 + 0.50 * math.sin(2 * math.pi * 1.7 * local + 0.8)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.25 + 0.28 * pulse)))))
    im.alpha_composite(g)
    mrv.draw_bats(im, t)
    d = ImageDraw.Draw(im)
    if local < 0.08:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 225, 200, int(150 * (1 - local / 0.08)))))
        d = ImageDraw.Draw(im)
    logo = mrv.INTRO_LOGO
    if outro:
        logo = logo.resize((int(logo.width * 0.78), int(logo.height * 0.78)), Image.Resampling.LANCZOS)
        ly = 115
    else:
        ly = 120
        if local < 0.18:
            s = 1.16 - 0.16 * mrv.ease_out(local / 0.18)
            logo = logo.resize((max(1, int(logo.width * s)), max(1, int(logo.height * s))), Image.Resampling.LANCZOS)
    flick = 1.0 + 0.055 * math.sin(2 * math.pi * 5.0 * local)
    logo = ImageEnhance.Brightness(logo).enhance(flick)
    shake = 9.0 * max(0.0, 1.0 - local / 0.20) * math.sin(local * 80.0) if not outro else 0.0
    im.alpha_composite(logo, ((W - logo.width) // 2 + int(shake), ly))
    d = ImageDraw.Draw(im)

    if outro:
        mrv.text_center(d, 430, "0.0.3", mrv.font(mrv.F_CREEP, 118), mrv.WHITE, 3, (40, 6, 8))
        mrv.text_center(d, 580, "ENGAGEMENT OPERATIONS", mrv.font(mrv.F_CREEP, 68), (255, 176, 120), 3, (40, 6, 8))
        mrv.text_center(d, 690, "CHUNKED TRANSPORT  ·  LINUX + WINDOWS  ·  BLOOD PIC", mrv.font(mrv.F_BOLD, 34), mrv.FG)
        mrv.text_center(d, 770, "github.com/syndrowm/draccula", mrv.font(mrv.F_BOLD, 38), mrv.FG)
        mrv.text_center(d, 832, "for authorized red-team use only", mrv.font(mrv.F_SANS, 27), mrv.MUTED)
        mrv.dancing_sprite(im, t, 1620, 1030, 0.44)
    else:
        mrv.text_center(d, 470, "0.0.3", mrv.font(mrv.F_CREEP, 118), mrv.WHITE, 3, (40, 6, 8))
        mrv.text_center(d, 625, "ENGAGEMENT OPERATIONS", mrv.font(mrv.F_CREEP, 68), (255, 176, 120), 3, (40, 6, 8))
        mrv.text_center(d, 735, "Chunked transport  ·  1.2 MB roundtrip  ·  Linux + Windows", mrv.font(mrv.F_SANS, 30), mrv.MUTED)
        mrv.dancing_sprite(im, t, 960, 1035, 0.44)


def draw_chunk_section(im: Image.Image, t: float, local: float) -> None:
    im.alpha_composite(mrv.HORROR_BG.convert("RGBA"))
    g = mrv.DISC_GLOW.copy()
    pulse = 0.6 + 0.4 * math.sin(2 * math.pi * 2.2 * local)
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * (0.18 + 0.26 * pulse)))))
    im.alpha_composite(g)
    mrv.draw_bats(im, t)
    d = ImageDraw.Draw(im)
    fl = mrv.flash(local, 0.0, 0.35)
    if fl > 0:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 230, int(120 * fl))))
        d = ImageDraw.Draw(im)

    title = mrv.MEM_TITLE
    # MEM_TITLE is the 0.0.2 heading; render a new 0.0.3 heading instead.
    f_title = mrv.font(mrv.F_CREEP, 104)
    d.text((W // 2, 78), "CHUNKED TRANSPORT", font=f_title, fill=(255, 170, 120), anchor="mm", stroke_width=5, stroke_fill=(40, 6, 8))
    d.text((W // 2, 154), "1.2 MB payload  →  64 KiB CHUNK frames  →  KCP/UDP  →  reassembled", font=mrv.font(mrv.F_MONO_B, 26), fill=mrv.MUTED, anchor="mm")

    # left: source file + chunk blocks
    d.rounded_rectangle([90, 240, 620, 900], radius=18, fill=(16, 11, 13, 235), outline=(104, 34, 40), width=3)
    d.text((124, 266), "SOURCE FILE", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.RED_TEXT)
    d.text((124, 318), "source.bin", font=mrv.font(mrv.F_MONO_B, 42), fill=mrv.FG)
    d.text((124, 378), "1,200,000 bytes  ·  SHA-256", font=mrv.font(mrv.F_MONO, 22), fill=mrv.MUTED)
    d.text((124, 430), "19 × 64 KiB CHUNK frames", font=mrv.font(mrv.F_MONO_B, 23), fill=mrv.CYAN)

    # 20 blocks (4 x 5)
    filled = int(mrv.clamp01(local / 2.7) * 20)
    bx0, by0 = 126, 506
    for i in range(20):
        col = i % 5
        row = i // 5
        x = bx0 + col * 94
        y = by0 + row * 68
        on = i < filled
        col_fill = (38, 22, 26) if on else (22, 16, 19)
        outline = mrv.RED if on else (60, 36, 42)
        d.rounded_rectangle([x, y, x + 82, y + 52], radius=8, fill=col_fill, outline=outline, width=2)
        d.text((x + 41, y + 26), f"{i:02d}", font=mrv.font(mrv.F_MONO_B, 18), fill=mrv.WHITE if on else (110, 84, 90), anchor="mm")

    # center: KCP pipe
    d.rounded_rectangle([670, 360, 1040, 800], radius=18, fill=(12, 10, 12, 235), outline=(104, 34, 40), width=3)
    d.text((855, 398), "KCP / UDP", font=mrv.font(mrv.F_MONO_B, 30), fill=mrv.RED_TEXT, anchor="mm")
    d.text((855, 444), "ChaCha20-Poly1305", font=mrv.font(mrv.F_MONO, 19), fill=mrv.MUTED, anchor="mm")
    d.text((855, 520), "MSG_CHUNK", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.CYAN, anchor="mm")
    d.text((855, 570), "xfer_id  ·  seq  ·  total", font=mrv.font(mrv.F_MONO, 19), fill=mrv.FG, anchor="mm")
    d.text((855, 620), "seq 0 … 18", font=mrv.font(mrv.F_MONO_B, 23), fill=mrv.GOLD, anchor="mm")
    # moving packet markers
    for k in range(3):
        p = ((local * 0.55 + k / 3.0) % 1.0)
        yy = 700 + 30 * math.sin(p * math.pi * 2 + k)
        d.ellipse([760 + p * 190, yy - 5, 770 + p * 190, yy + 5], fill=mrv.RED)
    d.text((855, 752), "ordered  ·  reliable", font=mrv.font(mrv.F_MONO, 18), fill=mrv.MUTED, anchor="mm")

    # right: beacon reassembler
    d.rounded_rectangle([1090, 240, 1830, 900], radius=18, fill=(16, 11, 13, 235), outline=(104, 34, 40), width=3)
    d.text((1124, 266), "BEACON  ·  Reassembler", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.RED_TEXT)
    d.text((1124, 326), "TASK / RESULT decoded", font=mrv.font(mrv.F_MONO_B, 32), fill=mrv.FG)
    d.text((1124, 392), "uploaded 1200000 bytes", font=mrv.font(mrv.F_MONO_B, 30), fill=mrv.OK)
    d.text((1124, 452), "saved 1200000 bytes", font=mrv.font(mrv.F_MONO_B, 30), fill=mrv.OK)
    d.text((1124, 530), "SHA-256  MATCH", font=mrv.font(mrv.F_MONO_B, 26), fill=mrv.GOLD)
    d.text((1124, 604), "MAX_TRANSFER 4 MB", font=mrv.font(mrv.F_MONO, 23), fill=mrv.MUTED)
    d.text((1124, 660), "64 KiB × 19 chunks", font=mrv.font(mrv.F_MONO, 23), fill=mrv.MUTED)
    d.text((1124, 730), "CHUNK", font=mrv.font(mrv.F_MONO_B, 22), fill=mrv.CYAN)
    d.text((1124, 770), "seq 18 / 18  ·  reassembled", font=mrv.font(mrv.F_MONO_B, 22), fill=mrv.FG)

    # Clot on the bottom edge
    mrv.dancing_sprite(im, t, 1650, 1008, 0.44)


def draw_prompt(d: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt, typed: int, color=mrv.FG) -> None:
    prefix = "alpha ❯ "
    d.text((x, y), prefix, font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.RED)
    px = x + d.textlength(prefix, font=mrv.font(mrv.F_MONO_B, 24))
    shown = text[:typed]
    d.text((px, y), shown, font=fnt, fill=color)
    if typed < len(text) and int(text[:0].__len__()) == 0:
        pass


def draw_upload(im: Image.Image, t: float, local: float) -> None:
    d = mrv.draw_terminal(im, "alpha ❯ draccula operator  —  127.0.0.1:4401")
    f = mrv.font(mrv.F_MONO, 25)
    fb = mrv.font(mrv.F_MONO_B, 25)
    x, y, lh = 140, 175, 48
    cmd = "upload 17431446364959872606 /tmp/source.bin /tmp/remote.bin"
    typed = int(max(0.0, local - 0.15) * 55)
    d.text((x, y), "alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.RED)
    px = x + d.textlength("alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 24))
    d.text((px, y), cmd[:typed], font=f, fill=mrv.FG)
    if typed < len(cmd) and int(t * 2.2) % 2 == 0:
        cx = px + d.textlength(cmd[:typed], font=f) + 3
        d.rectangle([cx, y + 2, cx + 10, y + 30], fill=mrv.RED)

    if local >= 1.45:
        d.text((x, y + lh * 2), "↳ task #1 queued", font=f, fill=mrv.MUTED)
    if local >= 1.80:
        d.text((x, y + lh * 3), "▶ task 1 17431446364959872606 upload by alpha", font=f, fill=mrv.RED_TEXT)
    if local >= 2.25:
        d.text((x, y + lh * 4), "✔ result 1 17431446364959872606 upload 0 53", font=fb, fill=mrv.OK)
        d.text((x, y + lh * 5 + 10), "┌─ result #1  ·  status 0  ·  53 B", font=f, fill=mrv.MUTED)
        d.text((x + 40, y + lh * 6 + 20), "uploaded 1200000 bytes to /tmp/remote.bin", font=fb, fill=mrv.OK)
        d.text((x, y + lh * 7 + 20), "└─", font=f, fill=mrv.MUTED)
    if local >= 2.85:
        d.text((x, y + lh * 9 + 10), "19 × 64 KiB CHUNK frames  ·  1,200,000 bytes reassembled", font=mrv.font(mrv.F_MONO_B, 23), fill=mrv.CYAN)
    mrv.dancing_sprite(im, t, 1700, 1000, 0.40)


def draw_download(im: Image.Image, t: float, local: float) -> None:
    d = mrv.draw_terminal(im, "alpha ❯ draccula operator  —  127.0.0.1:4401")
    f = mrv.font(mrv.F_MONO, 25)
    fb = mrv.font(mrv.F_MONO_B, 25)
    x, y, lh = 140, 175, 48
    cmd = "download 17431446364959872606 /tmp/remote.bin /tmp/back.bin"
    typed = int(max(0.0, local - 0.15) * 55)
    d.text((x, y), "alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.RED)
    px = x + d.textlength("alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 24))
    d.text((px, y), cmd[:typed], font=f, fill=mrv.FG)
    if typed < len(cmd) and int(t * 2.2) % 2 == 0:
        cx = px + d.textlength(cmd[:typed], font=f) + 3
        d.rectangle([cx, y + 2, cx + 10, y + 30], fill=mrv.RED)

    if local >= 1.45:
        d.text((x, y + lh * 2), "↳ task #2 queued", font=f, fill=mrv.MUTED)
    if local >= 1.80:
        d.text((x, y + lh * 3), "▶ task 2 17431446364959872606 download by alpha", font=f, fill=mrv.RED_TEXT)
    if local >= 2.20:
        d.text((x, y + lh * 4), "✔ result 2 17431446364959872606 download 0 1200000", font=fb, fill=mrv.OK)
        d.text((x, y + lh * 5 + 10), "✔ saved 1200000 bytes → /tmp/back.bin", font=fb, fill=mrv.OK)
    if local >= 2.75:
        fh = mrv.font(mrv.F_MONO, 19)
        d.text((x, y + lh * 7 + 10), "sha256  af5de6694d4e8bae6635b2e32c4ee6c508cae3685804a8594591a6efb30abd6c  source.bin", font=fh, fill=mrv.MUTED)
        d.text((x, y + lh * 8 + 4), "sha256  af5de6694d4e8bae6635b2e32c4ee6c508cae3685804a8594591a6efb30abd6c  back.bin", font=fh, fill=mrv.MUTED)
        d.text((x, y + lh * 9 + 4), "✔ MATCH  ·  1.2 MB roundtrip verified", font=mrv.font(mrv.F_MONO_B, 25), fill=mrv.OK)
    mrv.dancing_sprite(im, t, 1700, 1000, 0.40)


def draw_exec(im: Image.Image, t: float, local: float) -> None:
    d = mrv.draw_terminal(im, "alpha ❯ draccula operator  —  127.0.0.1:4401")
    f = mrv.font(mrv.F_MONO, 22)
    fb = mrv.font(mrv.F_MONO_B, 25)
    x, y, lh = 140, 175, 44
    cmd = "exec 17431446364959872606 dd if=/dev/zero bs=400000 count=1 2>/dev/null | base64"
    typed = int(max(0.0, local - 0.15) * 75)
    d.text((x, y), "alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 22), fill=mrv.RED)
    px = x + d.textlength("alpha ❯ ", font=mrv.font(mrv.F_MONO_B, 22))
    d.text((px, y), cmd[:typed], font=f, fill=mrv.FG)
    if typed < len(cmd) and int(t * 2.2) % 2 == 0:
        cx = px + d.textlength(cmd[:typed], font=f) + 3
        d.rectangle([cx, y + 2, cx + 9, y + 26], fill=mrv.RED)

    if local >= 1.35:
        d.text((x, y + lh * 2), "↳ task #3 queued", font=f, fill=mrv.MUTED)
    if local >= 1.65:
        d.text((x, y + lh * 3), "▶ task 3 17431446364959872606 exec by alpha", font=f, fill=mrv.RED_TEXT)
    if local >= 2.05:
        d.text((x, y + lh * 4), "✔ result 3 17431446364959872606 exec 0 540515", font=fb, fill=mrv.OK)
        d.text((x, y + lh * 5 + 8), "┌─ result #3  ·  status 0  ·  540,515 B", font=mrv.font(mrv.F_MONO, 24), fill=mrv.MUTED)
        for i in range(4):
            d.text((x + 40, y + lh * 6 + 18 + i * 32), "A" * 96, font=mrv.font(mrv.F_MONO_B, 21), fill=(80, 200, 140))
        d.text((x, y + lh * 10 + 10), "└─", font=mrv.font(mrv.F_MONO, 24), fill=mrv.MUTED)
    if local >= 2.65:
        d.text((x, y + lh * 12 + 4), "540,515 bytes returned through CHUNK frames  ·  9 × 64 KiB", font=mrv.font(mrv.F_MONO_B, 24), fill=mrv.CYAN)
    mrv.dancing_sprite(im, t, 1700, 1000, 0.40)


def draw_frame(im: Image.Image, t: float) -> None:
    if t < DISCLAIMER_END:
        mrv.draw_disclaimer(im, t)
        return
    if t < TITLE_END:
        draw_title(im, t, t - DISCLAIMER_END, outro=False)
        return
    if t < CHUNK_END:
        draw_chunk_section(im, t, t - TITLE_END)
        return
    if t < UPLOAD_END:
        draw_upload(im, t, t - CHUNK_END)
        return
    if t < DOWNLOAD_END:
        draw_download(im, t, t - UPLOAD_END)
        return
    if t < EXEC_END:
        draw_exec(im, t, t - DOWNLOAD_END)
        return
    draw_title(im, t, t - EXEC_END, outro=True)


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
