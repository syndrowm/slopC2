# Launch post draft — DRACCULA 0.0.2 "PIC release"

**DRACCULA 0.0.2 — Blood source now compiles to raw position-independent code.**

DRACCULA is a multiplayer command & control suite written in Blood 0.0.30: KCP-over-UDP teamserver, ChaCha20-Poly1305 encrypted wire protocol, static Linux + Windows beacons, operator CLI, web UI, and a native GPU operator console built with `pkg/ui`.

The 0.0.2 "PIC release" adds a raw PIC pipeline: Blood source compiles to a flat position-independent blob for **Linux x86_64** and **Windows x86_64**, with entry at offset 0 and a C ABI:

```c
int32_t pic_entry(uint8_t *out_ptr, size_t out_len);
```

The payload writes output into `out_ptr` and returns the byte count. The beacon receives the blob as a task, allocates RW memory, copies it in, flips it RX, and calls `pic_entry` indirectly — in-memory, nothing written to disk. The hello-world Blood payload prints `hello from Blood PIC` on both targets.

- **Blood → PIC:** compile Blood source to raw x86_64 PIC for Linux and Windows
- **In-memory beacon loader:** RW allocate → RX protect → indirect call, output returned to the operator
- **Operator command:** `pic <beacon_id> <local_blob_path>`
- **Hello world:** `hello from Blood PIC` on Linux x86_64 and Windows x86_64
- **Existing stack intact:** teamserver, multi-operator sessions, static beacons, native UI, web UI, CLI

```
alpha ❯ pic <beacon_id> payload-linux.bin
  ┌─ result #12 · status 0 · 21 B
  hello from Blood PIC
```

Release film (0.0.2): [`media/release-0.0.2.mp4`](media/release-0.0.2.mp4) (20.6 s, 1080p30 — original-style animated intro, memory-only payload overview, hello-world Blood editor with the pixel hacker jumping line to line, PIC build/emit, and a real operator CLI PIC run that lingers and zooms in on the output; heavy-bass 140 BPM dubstep with two drops, rendered with blood-sound)

Release film (0.0.3): [`media/release-0.0.3.mp4`](media/release-0.0.3.mp4) (20.6 s, 1080p30 — chunked transport overview, 1.2 MB upload/download with SHA-256 match, 540,515-byte exec result, Clot mascot, and a 140 BPM London drill/grime score rendered with blood-sound)

Release card: [`media/pic-release.png`](media/pic-release.png) (1600×900)
Demo: [`media/demo.mp4`](media/demo.mp4) (21.6s, 1080p, heavy-bass dubstep)
Social cut: [`media/demo-twitter.mp4`](media/demo-twitter.mp4) (20s, 1080x1080)
Landing page: [`index.html`](index.html)

#blood #c2 #redteam #systemsprogramming #pic
