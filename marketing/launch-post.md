# Launch post draft

**SLOP C2 — multiplayer command & control in Blood. Linux + Windows.**

KCP-over-UDP teamserver, ChaCha20-Poly1305 encrypted wire protocol, static beacons for Linux (474 KB musl ELF) and Windows (568 KB PE32+), a red-themed operator CLI, a web UI, and a native GPU operator console built with `pkg/ui`.

The demo opens with a 1.2-second Halloween title card — **FOR EDUCATIONAL PURPOSES ONLY** in a dripping Nosifer font with bats, lightning, and a thunder hit — then the spooky **SLOP C2** logo, and it is all signal: no narration, no cursor, a pixel-art hacker mascot hopping across the UI, snap zooms onto live Windows beacons (`sirius` 10.100.100.5 and `vega` 10.100.100.203) running `sysinfo`, a Linux `exec`, and results landing live. Soundtrack: heavy-bass dubstep — 140 BPM half-time drums, wobble growl bass, sub drops, risers.

- Linux + Windows beacons on one teamserver
- Multiple operators sharing live beacon state, tasks, and events
- Native Blood UI: select a host, run `sysinfo` / `exec`, watch results land
- Beacon recovers its KCP session after a teamserver restart
- One codebase: server, beacons, CLI, web UI, native UI

Demo: [`media/demo.mp4`](media/demo.mp4) (21.6s, 1080p, heavy-bass dubstep)
Social cut: [`media/demo-twitter.mp4`](media/demo-twitter.mp4) (20s, 1080x1080)
Landing page: [`index.html`](index.html)

```
cd slopC2
./bin/server --udp 4000 --tcp 4001 --web 8080 --psk 'blood-c2-lab-psk-2026' --users ops.txt
./bin/c2ui --server 127.0.0.1:8080 --user alpha --pass alphapass
```

#blood #c2 #redteam #systemsprogramming
