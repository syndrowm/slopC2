# Launch post draft — DRACCULA 0.0.4 "Engagement Operations"

**SLOP C2 0.0.3 becomes DRACCULA 0.0.4 — two C's, one rebrand, and a modular PIC injection path.**

DRACCULA is a multiplayer command & control suite written in Blood 0.0.30: KCP-over-UDP teamserver, ChaCha20-Poly1305 encrypted wire protocol, static Linux + Windows beacons, operator CLI, web UI, and a native GPU operator console built with `pkg/ui`.

The 0.0.4 "Engagement Operations" release lands:

- **Rebrand** — 0.0.3 SLOP C2 becomes 0.0.4 DRACCULA; red `CC`, Creepster wordmark, updated UI, docs, and assets.
- **Blood PIC emitter** — `pic/emit.blood` compiles payloads and writes manifests entirely in Blood. No Python emitter dependency.
- **Modular process injection** — `inject <beacon_id> <pid> <blob>` is implemented as a PIC module in `pic/modules/inject` (`bin/inject-linux.bin` / `bin/inject-win.bin`). The teamserver loads the module for the beacon OS, packs `u32 pid + u32 payload_len + payload`, and sends a normal `pic` task. The beacon carries no injector code or injection FFI imports. Linux uses `ptrace` + remote `mmap` + a trampoline; Windows resolves kernel32 from the PEB and uses `CreateRemoteThread`.
- **Chunked transport** — carried from 0.0.3: application messages larger than 64 KiB split into ordered `CHUNK` frames and reassemble before decoding. 1.2 MB upload/download round-trips with matching SHA-256; 540,515-byte exec output returns through chunked results.

```
alpha ❯ inject <beacon_id> 2314 hello-linux.bin
  ┌─ result #1 · status 0 · 21 B
  hello from Blood PIC
```

Layout: `pic/examples/` holds simple payloads (hello world); `pic/modules/` holds included modules (`pic/modules/inject`).

Release film (0.0.4): [`media/release-0.0.4.mp4`](media/release-0.0.4.mp4) (20.6 s, 1080p30 — SLOP C2 stomped by the DRACCULA logo, Blood PIC emitter, modular process injection, module manifest/source editors, 0.0.4 recap, Clot mascot, and an original 140 BPM industrial groove-metal score rendered with blood-sound)
Release film (0.0.3): [`media/release-0.0.3.mp4`](media/release-0.0.3.mp4) (20.6 s, 1080p30 — chunked transport overview, 1.2 MB upload/download with SHA-256 match, 540,515-byte exec result)

Release film (0.0.2): [`media/release-0.0.2.mp4`](media/release-0.0.2.mp4) (20.6 s, 1080p30 — memory-only payload overview, hello-world Blood editor, PIC build/emit, and operator CLI PIC run; heavy-bass 140 BPM dubstep with two drops)

Release card: [`media/release-0.0.4.png`](media/release-0.0.4.png) (1920×1080)
Demo: [`media/demo.mp4`](media/demo.mp4) (21.6s, 1080p, heavy-bass dubstep)
Social cut: [`media/demo-twitter.mp4`](media/demo-twitter.mp4) (20s, 1080x1080)
Landing page: [`index.html`](index.html)

#blood #c2 #redteam #systemsprogramming #pic
