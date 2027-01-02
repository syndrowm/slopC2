# DRACCULA release film assets

## 0.0.6 — Hybrid PQC release film

Final output: [`media/release-0.0.6.mp4`](../../media/release-0.0.6.mp4) — 30.0 s,
1920x1080, 60 fps, H.264 + AAC stereo, poster `media/release-0.0.6.png`.

- Code-first film written in Blood with [Bloodshot](https://github.com/anomalyco/bloodshot)
  0.1.2: **FOR EDUCATIONAL PURPOSES ONLY** disclaimer, red-**CC** DRACCULA title with
  `0.0.6 · HYBRID PQC`, the harvest-now/decrypt-later threat, two-secret hybrid key
  agreement, the three-step handshake (HELLO: X25519 pub + ML-KEM-768 ek 1,184 B;
  HELLO_ACK: X25519 pub + ML-KEM-768 ct 1,088 B; derive `c2/session/v3`), the FIPS 203
  module lattice (`t = A·s + e`, NTT), byte sizes and the OpenSSL 3.5 KAT/interop check,
  a live handshake log, `exec … echo hybrid-ok` operator proof, and the finale with
  Clot cheering on the ledge. Jump zooms on the formula, handshake packets, lock, log
  and result; InkWater and blood-curtain transitions; candle glow, embers and gothic
  pillars.
- Score: 96 BPM D-minor cue with choir pads, glass FM arpeggio, Reese sub, Karplus
  strings, braams at the title/hybrid/lattice, boom + riser into the finale, and
  handshake/lock/key/verify foley. Mixes to `-14.5 LUFS` / `-1.5 dBTP` with 0 clipped
  samples. Final 1800-frame encode passes offline `bloodshot qa`: 0 flash violations
  (peak 3/s general, 3/s red), 0 clipped samples, all audio checks true.
- Source: `marketing/bloodshot/draccula_006_film/draccula_006.bloodsrc`.
- Render (from a Bloodshot checkout, assets already in `bloodshot/assets/`):

  ```sh
  cp marketing/bloodshot/draccula_006_film/draccula_006.bloodsrc <bloodshot>/src/examples/flagship/draccula_006.blood
  cd <bloodshot>
  ./scripts/bloodshot verify draccula_006
  ./scripts/bloodshot render draccula_006 /path/to/draccula/media/release-0.0.6.mp4 --backend nvenc --shutter-samples 4 --crf 20
  ./target/draccula_006 --still target/release-0.0.6.png --at f1620 --no-audio
  ffmpeg -y -i target/release-0.0.6.png -pix_fmt rgb24 -compression_level 9 /path/to/draccula/media/release-0.0.6.png
  ```

## 0.0.5 — Hardened Sessions social GIF

Final output: [`media/draccula-005.gif`](../../media/draccula-005.gif) — 10.7 s, 600x600,
12 fps, 96-colour palette, loop.

- Square Bloodshot spot for **0.0.5 "Hardened Sessions"**: **FOR EDUCATIONAL PURPOSES ONLY**
  disclaimer, red-**CC** DRACCULA title, four feature cards with jump zooms (operator auth,
  per-beacon keys, durable state, lab verified), Clot the bandit sneaking and hopping through
  every shot, and a finale with AUTH/KEYS/STATE/AUDIT pills and `github.com/syndrowm/draccula`.
  Silent (GIF); gothic blood palette and branding shared with the films.
- Source: `marketing/bloodshot/draccula_005_film/draccula_005.bloodsrc` (1080x1080 @ 30 fps
  Bloodshot scene; rendered to MP4, then converted to GIF with ffmpeg).
- Render (from a Bloodshot checkout, after `./scripts/bloodshot setup`):

  ```sh
  cp marketing/bloodshot/draccula_005_film/draccula_005.bloodsrc <bloodshot>/src/examples/flagship/draccula_005.blood
  cp -r marketing/bloodshot/assets/* <bloodshot>/assets/
  cd <bloodshot>
  ./scripts/bloodshot verify draccula_005
  ./scripts/bloodshot render draccula_005 target/draccula_005.mp4 --backend nvenc --shutter-samples 4
  ffmpeg -y -i target/draccula_005.mp4 -vf "fps=12,scale=600:600:flags=lanczos,palettegen=max_colors=96:stats_mode=diff" target/pal.png
  ffmpeg -y -i target/draccula_005.mp4 -i target/pal.png -lavfi "fps=12,scale=600:600:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" -loop 0 target/draccula_005.gif
  ```

## www.draccula.com — Bloodshot demo film

Final output: [`media/draccula-com-demo.mp4`](../../media/draccula-com-demo.mp4) — 40.0 s,
1920x1080, 60 fps, H.264 + AAC stereo, poster `media/draccula-com-demo.png`.

- Code-first film written in Blood with [Bloodshot](https://github.com/anomalyco/bloodshot) 0.1.x:
  the **FOR EDUCATIONAL PURPOSES ONLY** disclaimer card, the DRACCULA wordmark with the **CC**
  in blood red (the C2 pun), the www.draccula.com web UI
  (beacons sidebar, `sysinfo` output, injection modal + result), the operator CLI (`list`,
  `sysinfo win-beacon-02`, `inject win-beacon-02 4242 payload-linux.bin`), and the injection
  packet path with TARGET PID 4242 result. Jump zooms punch in on each focus subject while Clot
  sneaks, hops and dances through every scene. Score: dark gothic 90 BPM cue (D minor choir pads,
  harpsichord arpeggio, Reese sub drone, heartbeat kick, bells, risers and whooshes) with foley.
- Source: `marketing/bloodshot/draccula_com_film/draccula_com.bloodsrc` (the `.bloodsrc`
  extension keeps the film out of the DRACCULA Blood workspace); shared assets live in
  `marketing/bloodshot/assets/` (`draccula/clot_sprite_*.png`, `draccula/Creepster-Regular.ttf`,
  `fonts/anton.ttf`).
- Render (from a Bloodshot checkout, after `./scripts/bloodshot setup`):

  ```sh
  cp marketing/bloodshot/draccula_com_film/draccula_com.bloodsrc <bloodshot>/src/examples/flagship/draccula_com.blood
  cp -r marketing/bloodshot/assets/* <bloodshot>/assets/
  cd <bloodshot>
  ./scripts/bloodshot verify draccula_com
  ./scripts/bloodshot render draccula_com media/draccula-com-demo.mp4 --backend nvenc --shutter-samples 4 --crf 24
  ```

## Blood in the Wire — 0.0.4 Bloodshot film

Final output: [`media/draccula-blood-in-the-wire.mp4`](../../media/draccula-blood-in-the-wire.mp4) — 34.3 s,
1920x1080, 60 fps, H.264 + AAC stereo, poster `media/draccula-blood-in-the-wire.png`.

- Code-first film written in Blood with [Bloodshot](https://github.com/anomalyco/bloodshot) 0.1.x:
  InkWater blood-wipe transitions, the DRACCULA wordmark with the **CC** in blood red (the C2 pun),
  Clot hopping/dancing through every scene, and a synthesized 140 BPM score + foley mixed in Blood.
- Source: `marketing/bloodshot/draccula_film/draccula.bloodsrc`; shared assets live in
  `marketing/bloodshot/assets/`.
- Render (from a Bloodshot checkout, after `./scripts/bloodshot setup`):

  ```sh
  cp marketing/bloodshot/draccula_film/draccula.bloodsrc <bloodshot>/src/examples/flagship/draccula.blood
  cp -r marketing/bloodshot/assets/* <bloodshot>/assets/
  cd <bloodshot>
  ./scripts/bloodshot verify draccula
  ./scripts/bloodshot render draccula media/draccula-blood-in-the-wire.mp4 --backend nvenc --shutter-samples 4
  ```

## 0.0.4 release film

Final output: [`media/release-0.0.4.mp4`](../../media/release-0.0.4.mp4) — 20.6 s,
1920x1080, 30 fps, H.264 + AAC stereo.

- Storyboard: disclaimer → 0.0.3 SLOP C2 stomped by the 0.0.4 DRACCULA logo (red `CC`) →
  Blood PIC emitter (`pic/emit.blood`) → modular process injection
  (`pic/modules/inject`) → operator CLI injection →
  `pic/modules/inject/package.blood` manifest → `pic/modules/inject/src/inject.blood`
  source editor with Clot → 0.0.4 recap → 0.0.4 outro.
- Score: `draccula_metal.bloodsrc` — original 140 BPM industrial groove-metal track (palm-muted power-chord riff, double-tracked high-gain guitars, picked bass, metal kit, pinch-harmonic lead). QA passes at `-14.01 LUFS` / `-1.90 dBTP` with 0 clipped samples.
- Render with `marketing/legacy/make_release_video_004.py`:
  `python3 marketing/legacy/make_release_video_004.py media/release-0.0.4.mp4 marketing/bloodshot/assets/draccula_metal.wav`.

## 0.0.3 release film

Final output: [`media/release-0.0.3.mp4`](../../media/release-0.0.3.mp4) — 20.6 s,
1920x1080, 30 fps, H.264 + AAC stereo.

- `draccula_drill_grime.bloodsrc` — blood-sound `Score` source for the 140 BPM London
  drill/grime track: half-time drill claps, sliding 808s, syncopated grime kicks,
  16th hats, icy FM stabs and a 56% MPC swing pocket. Render it with blood-sound
  to `assets/draccula_drill_grime.wav`; QA passes at `-14.01 LUFS` / `-1.60 dBTP`
  with 0 clipped samples.
- Storyboard: disclaimer → `DRACCULA 0.0.3 / ENGAGEMENT OPERATIONS` title →
  chunked transport overview (`1.2 MB → 64 KiB CHUNK frames → KCP → reassembled`) →
  operator upload with 1.2 MB result → download with SHA-256 match → 540,515-byte
  exec result → outro. Clot mascot dances throughout.
- Render the score with blood-sound:

  ```sh
  git clone --depth 1 https://github.com/anomalyco/blood-sound /tmp/blood-sound
  cp marketing/bloodshot/draccula_drill_grime.bloodsrc /tmp/blood-sound/examples/scores/draccula_drill_grime.blood
  cd /tmp/blood-sound
  BLOOD_TOOLCHAIN=0.0.29 ./scripts/sounds render draccula_drill_grime target/draccula_drill_grime.wav
  cp target/draccula_drill_grime.wav /path/to/draccula/marketing/bloodshot/assets/draccula_drill_grime.wav
  ```

- Render the film with `marketing/legacy/make_release_video_003.py`:
  `python3 marketing/legacy/make_release_video_003.py media/release-0.0.3.mp4 marketing/bloodshot/assets/draccula_drill_grime.wav`.

## 0.0.2 release film

Final output: [`media/release-0.0.2.mp4`](../../media/release-0.0.2.mp4) — 20.6 s,
1920x1080, 30 fps, H.264 + AAC stereo.

## Storyboard

- 0.00–1.20 s: `FOR EDUCATIONAL PURPOSES ONLY` Halloween disclaimer card.
- 1.20–3.43 s: original-style animated `DRACCULA` intro (orange Nosifer logo,
  bats, red radial glow, no circle) announcing `0.0.2` and memory-only payloads.
- 3.43–5.63 s: high-level overview of the memory-only payload loader (RW
  allocate → copy → RX protect → indirect `pic_entry` call → free).
- 5.63–8.23 s: editor view of `pic/examples/hello` — `hello.blood`; the pixel
  hacker jumps from line to line.
- 8.23–9.43 s: editor view of `package.blood`; the pixel hacker jumps from line
  to line.
- 9.43–11.83 s: terminal build: `pic/emit.py` emits Linux (384 B) and Windows
  (412 B) raw PIC blobs.
- 11.83–17.14 s: real operator CLI recording — `alpha ❯ pic <beacon> hello-linux.bin`,
  queued task, and the `hello from Blood PIC` result; the result lingers for a
  second and the frame zooms in on the output.
- 17.14–20.57 s: original-style outro with repo link and legal line.

## Assets and generators

- `assets/draccula/clot_sprite_{stand,jump,cheer,sit,land}.png` — pixel hacker poses
  generated by `marketing/legacy/make_sprite.py`.
- `draccula_dubstep.bloodsrc` — blood-sound `Score` source for the 140 BPM heavy-bass
  dubstep track (12 bars, two drops at 3.43 s and 13.71 s). Render it with
  blood-sound to `assets/draccula_dubstep.wav`; the score passes blood-sound QA at
  `-14.01 LUFS` / `-1.60 dBTP` with 0 clipped samples.
- `marketing/legacy/make_release_video.py` — final compositor (PIL + ffmpeg; uses
  `h264_nvenc` when available, otherwise libx264).

## Render

```sh
# render the blood-sound score
git clone --depth 1 https://github.com/anomalyco/blood-sound /tmp/blood-sound
cp marketing/bloodshot/draccula_dubstep.bloodsrc /tmp/blood-sound/examples/scores/draccula_dubstep.blood
cd /tmp/blood-sound
./scripts/sounds render draccula_dubstep target/draccula_dubstep.wav
./scripts/sounds qa target/draccula_dubstep.wav --lufs -14.0 --json
cp target/draccula_dubstep.wav /path/to/draccula/marketing/bloodshot/assets/draccula_dubstep.wav

# render the film
cd /path/to/draccula
python3 marketing/legacy/make_release_video.py media/release-0.0.2.mp4 marketing/bloodshot/assets/draccula_dubstep.wav
```
