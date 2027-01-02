#!/usr/bin/env python3
"""Export Clot mascot pose sprites for the website into media/clot/.

Each pose is rendered from the shared pixel-art generator (make_sprite.py) and
scaled 2x with nearest-neighbour so it stays crisp on the course slides.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image
from make_sprite import draw_sprite  # noqa: E402

OUT_DIR = os.path.join(ROOT, "media", "clot")

# pose name -> (frame, flip)
POSES = {
    "stand": (0, False),
    "sit": (0, False),
    "jump": (0, False),
    "cheer": (0, False),
    "land": (0, False),
    "think": (0, False),
    "point": (0, False),
    "stop": (0, False),
    "sneak": (0, False),
    "scan": (0, False),
    "read": (0, False),
    "wave": (0, False),
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, (frame, flip) in POSES.items():
        sp = draw_sprite(name, frame, flip=flip)
        big = sp.resize((sp.width * 2, sp.height * 2), Image.NEAREST)
        path = os.path.join(OUT_DIR, f"clot-{name}.png")
        big.save(path, optimize=True)
        print(f"{path} {big.size}")
    # preview sheet for visual review
    cols = 6
    cw, ch = 128, 152
    rows = (len(POSES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (18, 12, 14, 255))
    for i, (name, (frame, flip)) in enumerate(POSES.items()):
        sp = draw_sprite(name, frame, flip=flip)
        sheet.alpha_composite(sp, ((i % cols) * cw, (i // cols) * ch))
    sheet.save("/tmp/clot-poses-preview.png")
    print("preview /tmp/clot-poses-preview.png")


if __name__ == "__main__":
    main()
