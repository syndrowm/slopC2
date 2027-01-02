"""Generate media/operations-101.png — the 1200x630 social card for Operations 101."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from disclaimer_card import lerp

W, H = 1200, 630
F_CREEP = os.path.join(ROOT, 'media', 'fonts', 'Creepster-Regular.ttf')
F_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
F_MONO_B = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SPRITE = os.path.join(ROOT, 'marketing', 'bloodshot', 'assets', 'draccula', 'clot_sprite_stand.png')
OUT = os.path.join(ROOT, 'media', 'operations-101.png')

BONE = (240, 221, 224)
MUTED = (160, 133, 140)
DIM = (125, 102, 109)
RED = (255, 77, 77)
HOT = (255, 122, 92)
GOLD = (232, 180, 90)
ICE = (124, 216, 255)


def bg():
    sw, sh = 150, 80
    im = Image.new('RGB', (sw, sh))
    px = im.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x - sw * 0.36) / (sw * 0.6)
            dy = (y - sh * 0.46) / (sh * 0.6)
            d = min(1.0, math.sqrt(dx * dx + dy * dy))
            px[x, y] = lerp((52, 8, 12), (8, 4, 5), d ** 1.4)
    return im.resize((W, H), Image.BICUBIC)


def text_w(font, s):
    d = ImageDraw.Draw(Image.new('L', (8, 8)))
    b = d.textbbox((0, 0), s, font=font)
    return b[2] - b[0]


def fit_font(path, text, max_w, start):
    size = start
    while size > 10:
        f = ImageFont.truetype(path, size)
        if text_w(f, text) <= max_w:
            return f, size
        size -= 2
    return ImageFont.truetype(path, size), size


def spaced(d, x, y, s, font, fill, tracking=2):
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill)
        x += text_w(font, ch) + tracking
    return x


def main():
    im = bg().convert('RGBA')
    # red glow behind the right side
    gl = Image.new('RGBA', (W, H), (255, 60, 30, 0))
    gm = Image.new('L', (W, H), 0)
    ImageDraw.Draw(gm).ellipse([W * 0.55, H * 0.08, W * 1.02, H * 0.95], fill=80)
    gm = gm.filter(ImageFilter.GaussianBlur(110))
    gl.putalpha(gm)
    im.alpha_composite(gl)
    d = ImageDraw.Draw(im)
    # pillars + faint vertical scan lines
    d.rectangle([28, 26, 50, H - 26], fill=(21, 16, 18, 255), outline=(58, 36, 41, 255), width=1)
    d.rectangle([W - 50, 26, W - 28, H - 26], fill=(21, 16, 18, 255), outline=(58, 36, 41, 255), width=1)
    lines = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for x in range(0, W, 40):
        ld.line([(x, 0), (x, H)], fill=(255, 220, 220, 10))
    im.alpha_composite(lines)
    d = ImageDraw.Draw(im)
    # eyebrow
    f_eye = ImageFont.truetype(F_MONO_B, 15)
    spaced(d, 92, 72, 'DRACCULA ACADEMY · COURSE 01', f_eye, MUTED + (255,), 3)
    # title
    f_big, _ = fit_font(F_CREEP, 'OPERATIONS', 690, 132)
    title_y = 102
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((94, title_y + 8), 'OPERATIONS', font=f_big, fill=(0, 0, 0, 170))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.text((92, title_y), 'OPERATIONS', font=f_big, fill=BONE + (255,))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((92, title_y + 122), '101', font=f_big, fill=(255, 77, 77, 255))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.text((92, title_y + 122), '101', font=f_big, fill=RED + (255,))
    # divider
    d.rectangle([96, title_y + 258, 216, title_y + 261], fill=GOLD + (255,))
    # subtitle
    f_sub = ImageFont.truetype(F_MONO_B, 21)
    d.text((96, title_y + 276), 'INTERACTIVE TRAINING FOR NEW', font=f_sub, fill=BONE + (255,))
    d.text((96, title_y + 306), 'RED TEAM OPERATORS', font=f_sub, fill=ICE + (255,))
    # topic chips
    f_chip = ImageFont.truetype(F_MONO, 14)
    chips = ['SCOPE', 'KILL CHAIN', 'RECON', 'C2', 'OPSEC', 'DETECTION', 'REPORTING']
    cx, cy = 96, title_y + 352
    for c in chips:
        tw = text_w(f_chip, c)
        d.rounded_rectangle([cx, cy, cx + tw + 20, cy + 28], radius=14,
                            fill=(30, 20, 23, 255), outline=(58, 36, 41, 255), width=1)
        d.text((cx + 10, cy + 6), c, font=f_chip, fill=MUTED + (255,))
        cx += tw + 28
    f_small = ImageFont.truetype(F_MONO, 13)
    d.text((96, cy + 44), '14 SLIDES · ~15 MIN · JAVASCRIPT ANIMATIONS', font=f_small, fill=GOLD + (255,))
    # url + legal
    f_url = ImageFont.truetype(F_MONO_B, 18)
    d.text((96, H - 74), 'www.draccula.com/operations-101.html', font=f_url, fill=HOT + (255,))
    d.text((96, H - 44), 'for authorized red-team engagements, CTFs, and isolated lab use only',
           font=f_small, fill=DIM + (255,))
    # mascot sprite
    spr = Image.open(SPRITE).convert('RGBA')
    sh = 372
    sw = int(spr.width * sh / spr.height)
    spr = spr.resize((sw, sh), Image.LANCZOS)
    sh_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh_im.paste((0, 0, 0, 160), (W - sw - 72, H - sh - 42), spr)
    im.alpha_composite(sh_im.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(spr, (W - sw - 78, H - sh - 54))
    im.convert('RGB').save(OUT, optimize=True)
    print('wrote', OUT, im.size)


if __name__ == '__main__':
    main()
