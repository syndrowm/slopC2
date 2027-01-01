# SLOP C2 0.0.2 release film (Bloodshot + blood-sound)

This folder contains the Bloodshot film source for
[`media/release-0.0.2.mp4`](../../media/release-0.0.2.mp4):

- `slop_release.blood` — 9.6 s release film: pixel hacker powers up into a
  Super Saiyan 3D hero, then Blood PIC terminals and outro.
- `slop_hero.blood` — 3D character still used as the hero image. The character
  is built from Bloodshot `Mesh3D` primitives (red hoodie, visor, laptop,
  golden Super Saiyan hair) and rendered with the CPU path tracer.

The soundtrack is rendered with
[`anomalyco/blood-sound`](https://github.com/anomalyco/blood-sound), not a
pre-baked WAV: `examples/scores/bgrep_dark_sub.blood` is a 9.6 s, 125 BPM
dark Reese/sub dubstep score. It passes blood-sound QA at `-16.51 LUFS`,
`-2.20 dBTP`, zero clipped samples.

Both projects target Blood 0.0.29 and are early (0.1.x); the film source is a
standalone example, not a build dependency of SLOP C2.

## Render

```sh
# 1. Bloodshot checkout + pinned Blood 0.0.29 toolchain.
git clone --depth 1 https://github.com/anomalyco/bloodshot /tmp/bloodshot
cd /tmp/bloodshot
./scripts/bloodshot setup

# 2. Blood-sound checkout and the dark dubstep score.
git clone --depth 1 https://github.com/anomalyco/blood-sound /tmp/blood-sound
cd /tmp/blood-sound
./scripts/sounds render bgrep_dark_sub target/bgrep_dark_sub.wav
mkdir -p /tmp/bloodshot/assets
cp target/bgrep_dark_sub.wav /tmp/bloodshot/assets/slop_release.wav

# 3. Fonts, pixel sprite, and 3D hero still.
cd /tmp/bloodshot
mkdir -p assets/fonts
cp /path/to/slopC2/media/fonts/Nosifer-Regular.ttf assets/fonts/
cp /path/to/slopC2/media/fonts/Creepster-Regular.ttf assets/fonts/
python3 - <<'PY'
import sys
sys.path.insert(0, "/path/to/slopC2/marketing")
from make_sprite import draw_sprite
s = draw_sprite("stand", 0)
scale = 512 / s.height
s.resize((round(s.width * scale), 512), 1).save("/tmp/bloodshot/assets/slop_sprite.png")
PY
cp /path/to/slopC2/marketing/bloodshot/slop_hero.blood src/examples/flagship/
PATH=/tmp/ffmpeg8/bin:$PATH ./scripts/bloodshot frame slop_hero f0 assets/slop_hero.png

# 4. Release film.
cp /path/to/slopC2/marketing/bloodshot/slop_release.blood src/examples/flagship/
PATH=/tmp/ffmpeg8/bin:$PATH ./scripts/bloodshot verify slop_release
PATH=/tmp/ffmpeg8/bin:$PATH ./scripts/bloodshot render slop_release target/slop_release.mp4
```

Bloodshot on Debian 12 needs FFmpeg 8 development libraries; the source build
used a BtbN `ffmpeg-n8.1` shared build in `/usr/local` and
`PATH=/tmp/ffmpeg8/bin:$PATH` for the FFmpeg CLI. The prebuilt Bloodshot CLI
currently requires glibc 2.38 and will not run on Debian 12's glibc 2.36.

## Output

- `media/release-0.0.2.mp4` — 9.6 s, 1920x1080, 60 fps, H.264 + AAC stereo.
- `media/pic-release.png` — 1600x900 poster / Twitter card.
