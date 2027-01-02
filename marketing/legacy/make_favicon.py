import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from PIL import Image, ImageDraw
from make_sprite import draw_sprite

BG = (21, 12, 16, 255)
RING = (255, 77, 77, 255)
GLOW = (255, 60, 60, 60)


def render(size=256):
    # Dark rounded tile with a red rim and the pixel hacker mascot centered.
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = max(2, size // 28)
    radius = max(8, size // 5)
    d.rounded_rectangle([pad, pad, size - pad - 1, size - pad - 1], radius=radius, fill=BG, outline=RING, width=max(2, size // 24))

    # Soft red halo behind the character.
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([size * 0.18, size * 0.16, size * 0.82, size * 0.84], fill=GLOW)
    im.alpha_composite(halo)

    sprite = draw_sprite("stand", 0)
    target_h = int(size * 0.80)
    scale = target_h / sprite.height
    target_w = max(1, round(sprite.width * scale))
    sprite = sprite.resize((target_w, target_h), Image.Resampling.NEAREST)
    im.alpha_composite(sprite, ((size - target_w) // 2, (size - target_h) // 2 + max(1, size // 64)))
    return im


def main():
    icon = render(256)
    icon.save(os.path.join(ROOT, "favicon.png"))
    icon.save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    render(180).save(os.path.join(ROOT, "apple-touch-icon.png"))
    print("wrote favicon.png, favicon.ico, apple-touch-icon.png")


if __name__ == "__main__":
    main()
