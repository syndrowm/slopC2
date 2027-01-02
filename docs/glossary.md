# DRACCULA Glossary

Terms used across the DRACCULA codebase, docs, UI, and release media.

## Brand and lore

| Term | Meaning |
|---|---|
| **DRACCULA** | The project: a multiplayer command-and-control teamserver and beacon suite written in Blood. |
| **Clot** | The DRACCULA pixel-hacker mascot. A red-hoodie, visor-wearing hacker with a laptop; named for a blood clot. Appears in the release films, favicon, reference sheets, and across the Operations 101 slides in several poses. |
| **Hemostat** | Optional name for the teamserver/control plane. A hemostat is a surgical clamp used to control bleeding — a blood-and-control pun. Not a required component name; “teamserver” is the neutral technical term. |

## Architecture

| Term | Meaning |
|---|---|
| **Teamserver** | The central Blood process (`src/server.blood`). Accepts beacon KCP/UDP traffic, operator TCP connections, and HTTP/web UI requests; owns beacons, tasks, results, events, and operator sessions. |
| **Beacon** | The implant (`src/beacon.blood`) running on a target. Connects back over KCP/UDP, polls for tasks, executes them, and returns results. Built as a static Linux musl ELF or Windows x86_64 PE. |
| **Operator** | An authenticated user controlling beacons through the CLI (`src/operator.blood`), web UI, or native Blood UI. Multiple operators share beacon and task state. |
| **Session** | A single beacon connection lifetime. Each beacon process start generates a fresh random session ID; the stable beacon ID is derived from the PSK and host identity. |
| **Beacon ID** | Stable identifier derived from `SHA256(PSK || hostname:machine-id)`. Used by operators to address a beacon across restarts. |
| **Session ID** | Random 64-bit ID chosen by the beacon per start. Keys the wire envelope and KCP conversation; changes on reconnect. |
| **Listener** | A server endpoint that accepts beacon or operator traffic. Current listeners: KCP/UDP for beacons, TCP for operators, HTTP for the web UI/API. |
| **Operator token** | Random session token issued by the web login endpoint, sent as `Authorization: Bearer <token>`, expires after `--token-ttl` seconds. In-memory on the teamserver; lost on restart. |

## Transport and protocol

| Term | Meaning |
|---|---|
| **KCP** | Reliable ordered message transport over UDP (`src/kcp.blood`). Provides retransmit, fast resend, windowing, and fragmentation. |
| **KCP conversation (`conv`)** | 32-bit KCP conversation ID, derived from the low 32 bits of the beacon session ID. |
| **MSS / MTU** | KCP maximum segment size (1376 bytes) and maximum transmission unit (1400 bytes). |
| **`frg`** | KCP fragment index byte. 8-bit, which limits a single KCP message to roughly 350 KB. |
| **Wire envelope** | Encrypted UDP datagram format: `[u64 session_id LE][12-byte random nonce][ChaCha20-Poly1305 ciphertext + tag]`. |
| **PSK** | Pre-shared key. Combined with the session ID to derive the enrollment key that protects HELLO/HELLO_ACK; the session key itself comes from the hybrid X25519 + ML-KEM-768 exchange. |
| **Hybrid key agreement** | Per-beacon session key exchange that combines X25519 and ML-KEM-768 shared secrets with both public keys, the ML-KEM encapsulation key and ciphertext, and the session ID (`c2/session/v3`). Secure if either algorithm is broken. |
| **ML-KEM-768** | FIPS 203 module-lattice key encapsulation (`src/mlkem.blood`): 1184-byte encapsulation key, 2400-byte decapsulation key, 1088-byte ciphertext, 32-byte shared secret. |
| **Message** | A typed application payload inside KCP (`src/msg.blood`): HELLO, HELLO_ACK, POLL, TASK, RESULT, CONFIG, PING, PONG, CHUNK. |
| **Task** | A command queued for a beacon (`exec`, `ls`, `download`, `upload`, `sysinfo`, `ps`, `netstat`, `sleep`, `persist`, `cat`, `env`, `pic`, and future operations). |
| **Result** | The output and status returned by a beacon for a task. |
| **Chunk / reassembly** | Application-level splitting of a large message into `CHUNK` frames and reassembling it on the other side (`src/chunk.blood`). Lifts the single-message KCP limit; current beacon transfer/output cap is 4 MB. |
| **Poll** | Beacon heartbeat/check-in request. The server answers with `PONG` and pending tasks. |
| **Sleep / jitter** | Beacon check-in interval and random timing spread. Defaults: 5000 ms and 20% jitter. |
| **Kill date** | Planned engagement-profile field that makes a beacon stop operating after a set time. |

## Payloads

| Term | Meaning |
|---|---|
| **PIC** | Position-independent code. In DRACCULA, a raw flat x86_64 blob with no ELF/PE headers, no imports, and entry at offset 0. |
| **Blood PIC** | The `pic/` toolchain that compiles Blood source to a raw flat PIC blob for Linux or Windows. |
| **PIC emitter** | `pic/emit.blood`: turns a Blood package into a raw flat PIC blob using the freestanding runtime and linker script. |
| **PIC module** | A Blood PIC blob that performs a feature (for example `pic/modules/inject`) and is loaded on demand. Modules receive input bytes via ABI v2 `pic_entry(out_ptr, out_len, in_ptr, in_len)`. |
| **Flat blob** | A headerless raw binary containing position-independent machine code and data. Loaded directly into memory. |
| **`pic_entry`** | The PIC ABI entry point: `int32_t pic_entry(uint8_t *out_ptr, size_t out_len, const uint8_t *in_ptr, size_t in_len)`. Writes output into the buffer and returns the byte count; v1 2-arg payloads remain compatible. |
| **PIC loader** | Beacon code that allocates RW memory, copies the blob and optional input bytes, changes code protection to RX, calls `pic_entry` indirectly, copies the output, and frees the memory. Nothing is written to disk. |
| **Process injection** | Running a PIC payload inside another live process via the `inject` PIC module (`bin/inject-linux.bin` / `bin/inject-win.bin`). Linux attaches with `ptrace`, maps RWX memory in the target, calls a trampoline with an aligned scratch stack, and restores registers. Windows resolves kernel32 from the PEB and uses `OpenProcess` / `VirtualAllocEx` / `WriteProcessMemory` / `CreateRemoteThread`. |
| **Inject** | Operator task/op (`inject <beacon> <pid> <blob>`) that the teamserver translates into a `pic` task carrying the inject module plus `u32 pid + u32 payload_len + payload` input. |
| **Trampoline** | Small injected stub that sets up the `pic_entry(out_ptr, out_len, in_ptr, in_len)` call inside the target process and traps back to the debugger/loader. |
| **BOF / COFF** | Beacon Object File / Common Object File Format. A Windows tradecraft payload format used by Cobalt Strike-style loaders. DRACCULA does not currently load BOFs; PIC is its native memory-only payload path. |
| **Loader** | Code that maps or invokes a payload in memory. DRACCULA's current loader is the beacon PIC loader. |

## Engagement and operations

| Term | Meaning |
|---|---|
| **Engagement profile** | Planned per-engagement configuration bundle: PSK, server list, sleep/jitter, kill date, and target defaults, so lab defaults are not baked into production builds. |
| **Persistence** | A mechanism that restarts the beacon after reboot or logon. Current implementations: Linux cron entry and Windows HKCU Run entry; more options are planned. |
| **Pivot** | Using a compromised beacon to reach otherwise unreachable hosts. Planned: SOCKS5 proxy and TCP port forwarding over a beacon. |
| **SOCKS5** | Planned proxy protocol for routing operator traffic through a beacon into a target network. |
| **Port forward** | Planned TCP relay that maps a local port to a remote host/port through a beacon. |
| **Audit log** | Planned durable record of operator actions, tasks, results, and beacon events for engagement reporting. |
| **Operator role** | Planned authorization level for an operator account (for example read-only versus tasking). |
| **Transport fallback** | Planned alternate beacon listener/transport (such as TCP/TLS or HTTPS) for networks where UDP/KCP is blocked. |

## Build and repo

| Term | Meaning |
|---|---|
| **Blood** | The programming language/toolchain used for the teamserver, beacon, operator CLI, and native UI. |
| **`blood test`** | Runs the Blood test suites in `src/*_tests.blood`. |
| **Native UI** | The Blood `pkg/ui` desktop operator console in `native-ui/`. |
| **Web UI** | The browser operator console in `web/index.html`, served by the teamserver. |
| **Landing page** | The public GitHub Pages site at the repository root (`index.html` + `media/`). |
| **Operations 101** | Interactive 14-slide training course for beginning red team operators (`operations-101.html`): rules of engagement, lifecycle, kill chain, recon, C2/beaconing, OPSEC, detection, reporting, and a knowledge check. |
| **Release film** | Generated marketing videos: `media/release-0.0.2.mp4` (PIC release), `media/release-0.0.3.mp4` (chunked transport), and `media/release-0.0.4.mp4` (DRACCULA rebrand, Blood PIC emitter, modular process injection, heavy-metal score). |
| **Clot reference sheet** | `media/clot/clot-reference-sheet.png` — front-view mascot reference with palette and callouts. |
| **Clot pose sheet** | `media/clot/clot-poses.png` — stand, sit, jump, cheer, land, and blink poses. |
| **Clot portrait** | `media/clot/clot-portrait.png` — 1024×1024 mascot portrait. |
| **Clot GIF** | `media/clot/clot.gif` — looping animation: idle, blink, jump, sit/type, cheer, land. |
| **Clot pose sprites** | `media/clot/clot-{stand,sit,jump,cheer,land,think,point,stop,sneak,scan,read,wave}.png` — 256×304 pixel-art sprites rendered from `marketing/legacy/make_sprite.py` by `make_clot_poses.py` and sprinkled across the Operations 101 course slides. |
