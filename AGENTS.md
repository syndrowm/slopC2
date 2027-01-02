# AGENTS.md

Developer notes for working in the DRACCULA repository. Keep this file free of deployment-specific hosts, credentials, and lab details.

## Project

DRACCULA is a multiplayer command-and-control teamserver and beacon suite written in **Blood 0.0.30**. Current release: **0.0.6 "Hybrid PQC"** (hybrid X25519 + ML-KEM-768 per-beacon key agreement, on top of 0.0.5's Argon2id operator auth, bearer tokens with TTL, X25519 session keys with replay protection, persistent teamserver state and audit log, and 0.0.4's DRACCULA rebrand, Blood PIC emitter, and modular process injection; see `docs/roadmap.md`).

- **Teamserver:** KCP over UDP for beacons, TCP line protocol for operators, HTTP JSON API + web UI. Operator/web listeners bind `127.0.0.1` by default (`--bind`), state persists in `state/` (`--state`), and `audit.log` records logins, tasks, results and beacon transitions.
- **Beacons:** static Linux x86_64 musl ELF and Windows x86_64 MSVC PE; same KCP/wire protocol, plus an in-memory raw PIC loader.
- **PIC payloads:** Blood source compiles to raw flat position-independent code for Linux x86_64 and Windows x86_64; entry at offset 0, C ABI `int32_t pic_entry(uint8_t *out_ptr, size_t out_len, const uint8_t *in_ptr, size_t in_len)`.
- **Operators:** CLI (`operator`), web UI, and native Blood `pkg/ui` desktop client.
- **Marketing site:** root `index.html` + `media/` for GitHub Pages.

The repo is intentionally small and dependency-light. Keep changes boring, cross-platform where applicable, and compatible with the existing wire protocol unless you update all sides together.

## Layout

| Path | Purpose |
|---|---|
| `src/kcp.blood` | KCP-compatible reliable UDP transport. |
| `src/wire.blood` | ChaCha20-Poly1305 datagram envelope, hybrid X25519 + ML-KEM-768 session keys, counter nonces and replay window. |
| `src/mlkem.blood` | ML-KEM-768 (FIPS 203) key encapsulation over std.crypto SHA3/SHAKE. |
| `src/auth.blood` | Argon2id operator password hashing and `ops.txt` account parsing. |
| `src/store.blood` | Teamserver state snapshot, task blobs, retention, rotating audit log. |
| `src/msg.blood` | Binary message types and encoders/decoders. |
| `src/chunk.blood` | Application-level `CHUNK` framing and reassembly for large tasks/results. |
| `src/server.blood` | Teamserver event loop, beacon handling, operator TCP API, HTTP API. |
| `src/web.blood` | Minimal HTTP request/response helpers used by the teamserver. |
| `src/beacon.blood` | Beacon implementation, task execution, persistence, platform branches. |
| `src/operator.blood` | Operator CLI (interactive and `--exec`), including `pic <beacon_id> <local_blob_path>` and `inject <beacon_id> <pid> <local_blob_path>`. |
| `src/cli.blood` | Shared CLI argument parsing (`value`, `has_flag`, `u64_or`). |
| `src/bytes.blood` | Shared little-endian readers over byte slices (`u16_le`, `u32_le`, `u64_le`). |
| `src/codec.blood` | Shared base64 and UTF-8 conversion helpers. |
| `src/vec.blood` | Fallible `Vec` take helper. |
| `src/*_tests.blood` | Blood unit tests for KCP, messages, wire, ML-KEM, and HTTP helpers. |
| `pic/` | PIC emitter (`pic/emit.blood`) and package: Blood source → raw flat x86_64 PIC blob (linker script, freestanding runtime, `examples/` for simple payloads, `modules/` for included modules, tests). |
| `abi/` | Shared PIC ABI contract: flat raw blob, entry at offset 0, `pic_entry(out_ptr, out_len, in_ptr, in_len)`. |
| `native-ui/` | Native `pkg/ui` operator console; talks to the teamserver HTTP API. |
| `web/index.html` | Browser operator UI served by the teamserver. |
| `scripts/build-windows.sh` | Windows cross-compile helper. |
| `ops.txt` | Operator accounts as `name:argon2id$...` hashes; plaintext lines are rejected. |
| `index.html`, `media/`, `favicon.*` | Public landing page and assets. |
| `marketing/` | Bloodshot film sources (`bloodshot/`, including `draccula_006_film/draccula_006.bloodsrc` → `media/release-0.0.6.mp4` + `media/release-0.0.6.png`), shared film assets (`bloodshot/assets/`), and legacy Python media generators (`legacy/`), including `legacy/make_pic_card.py` → `media/pic-release.png`, `legacy/make_clot_refs.py` → `media/clot/*.png`, and `legacy/make_clot_gif.py` → `media/clot/clot.gif`. |
| `docs/` | `glossary.md` (project/protocol/payload/mascot terms) and `roadmap.md` (0.0.6 checklist and release history). |
| `media/clot/` | Clot mascot reference sheet, pose sheet, portrait, looping GIF, and web pose sprites (`clot-*.png` from `marketing/legacy/make_clot_poses.py`) used across the Operations 101 slides. |

## Build and test

Run from the repository root. Build outputs go to `bin/`, which is gitignored.

```sh
export PATH="$HOME/.blood/bin:$PATH"

blood test
blood build c2.server.main   -o bin/server   --release
blood build c2.operator.main -o bin/operator --release
blood build c2.beacon.main   -o bin/beacon   --release --target x86_64-unknown-linux-musl
blood build c2.pic_emit.main -o bin/pic-emit --release
./bin/pic-emit --package pic/modules/inject --target linux   --out bin/inject-linux.bin --manifest bin/inject-linux.json
./bin/pic-emit --package pic/modules/inject --target windows --out bin/inject-win.bin   --manifest bin/inject-win.json
scripts/build-windows.sh
```

- `blood test` runs the `src/*_tests.blood` suites. Run it after protocol or parsing changes.
- `blood lint` must stay clean for the root package, `native-ui`, and the PIC example/module packages; keep catches typed (no catch-all `_`) and avoid needless `.clone()`.
- `blood check <file>` is useful for fast syntax/type checks while editing.
- The Linux beacon is a static musl build; verify with `file bin/beacon`.
- PIC payloads are emitted from Blood source by `pic/emit.blood` and linked against the flat-blob ABI in `abi/` (entry at offset 0). Example: `./bin/pic-emit --package pic/examples/hello --target linux --out payload-linux.bin` (or `--target windows`). Keep the hello example and both target outputs in sync with the ABI; the hello-world payload prints `hello from Blood PIC`.
- The beacon PIC loader receives the blob in `arg1` and optional input bytes in `arg2`, allocates RW memory for code/output/input, copies them, flips code RX, calls `pic_entry(out_ptr, out_len, in_ptr, in_len)` indirectly, and returns up to 64 KiB of output.
- Process injection is a PIC module, not beacon code: `pic/modules/inject` is emitted to `bin/inject-linux.bin` / `bin/inject-win.bin`. The teamserver loads the module for the beacon OS, packs `u32 pid + u32 payload_len + payload`, and sends a `pic` task. Linux uses `ptrace` + remote `mmap` + a trampoline; Windows resolves kernel32 via PEB and uses `CreateRemoteThread`. Keep both module targets building and keep the beacon free of injection FFI.
- Windows build requires `clang-19`/`lld-19` and the `xwin` MSVC/SDK libraries plus the wrapper described in `README.md`.
- Native UI build (Linux) requires Clang 19+, wgpu-native v29, Vulkan, and Wayland/XCB/FreeType/HarfBuzz/Fontconfig dev packages:

```sh
cd native-ui
BLOOD_CC="$HOME/.local/bin/wgpu-clang" blood build c2ui.main -o ../bin/c2ui --release
```

Do not commit `bin/` artifacts or generated local files. Keep `native-ui/package.lock` in sync when changing UI dependencies.

## Protocol invariants

- KCP header is 24 bytes, little-endian: `conv u32, cmd u8, frg u8, wnd u16, ts u32, sn u32, una u32, len u32`.
- Wire datagram is `[u64 session_id LE][12-byte nonce][ChaCha20-Poly1305 ciphertext + 16-byte tag]`; enrollment key = `SHA256("c2/psk/v3" || psk || session_id LE)`, AAD = session id.
- Handshake is hybrid PQC: HELLO carries the beacon's X25519 public key and ML-KEM-768 encapsulation key (`[u8; 1184]`); HELLO_ACK carries the server's X25519 public key and ML-KEM-768 ciphertext (`[u8; 1088]`). The session key is `SHA256("c2/session/v3" || X25519 shared || ML-KEM shared || beacon X25519 pub || server X25519 pub || ML-KEM ek || ML-KEM ct || session_id LE)`. `src/mlkem.blood` must match FIPS 203 ML-KEM-768; keep the KAT in `src/mlkem_tests.blood` green.
- Message type and op constants live in `src/msg.blood`; do not renumber existing values.
- The beacon keeps a stable ID derived from PSK + hostname/machine identity and uses a fresh random session ID per start.
- KCP `frg` is 8-bit: a single KCP message is capped around 350 KB. `src/chunk.blood` splits larger application messages (>64 KiB) into `CHUNK` frames and reassembles them before decoding. Beacon `download` and `exec` output are capped at `MAX_TRANSFER` (4,000,000 bytes).
- `MSG_CHUNK` is message type 9; do not renumber existing message types. Chunked transfer is keyed by transfer ID (currently task ID) and expects ordered KCP delivery.
- Beacon polling is jittered; HELLO is retried until acknowledged. Keep the teamserver's `POLL`/`PONG` recovery path intact so beacons reconnect after a teamserver restart.

If you change KCP, wire, or message formats, update the server, beacon, operator, tests, and any protocol docs in the same change.

## Platform notes

- Supported beacon targets are Linux x86_64 (static musl) and Windows x86_64 (MSVC PE).
- `src/beacon.blood` has platform branches for shell execution, process listing, network info, persistence, and the generic PIC loader (`mmap`/`mprotect` on Linux, `VirtualAlloc`/`VirtualProtect` on Windows). Process injection lives in the PIC module/runtime (`pic/modules/inject`, `pic/runtime/pic_inject.c`), not in the beacon.
- PIC payload targets are Linux x86_64 and Windows x86_64; blobs are raw flat code with entry at offset 0 and no ELF/PE headers.
- The native UI is Linux-targeted in this repo and uses `pkg/ui`; do not add heavy dependencies to the core server/beacon.

## Web and media

- `web/index.html` is the operator UI served by the teamserver on `:8080`; it is separate from the public landing page.
- Root `index.html` is the GitHub Pages landing page and `operations-101.html` is the Operations 101 interactive training course. Both must use relative paths into `media/` and the root favicon files. `.nojekyll` must remain present.
- `media/` contains committed demo videos and GIF (`draccula-005.gif` 0.0.5 social spot, `draccula-com-demo.mp4`, `draccula-blood-in-the-wire.mp4`), `release-0.0.2.mp4`, `release-0.0.3.mp4`, `release-0.0.4.mp4` (20.6 s release films), `release-0.0.6.mp4` + `release-0.0.6.png` (30 s Hybrid PQC film), the `operations-101.png` course card, poster/title cards, release cards, and bundled OFL fonts.
- `marketing/` contains `bloodshot/` (Bloodshot film sources `draccula_006_film/draccula_006.bloodsrc`, `draccula_film/draccula.bloodsrc`, `draccula_com_film/draccula_com.bloodsrc`, and `draccula_005_film/draccula_005.bloodsrc`, shared sprite/font/audio assets, blood-sound scores `draccula_dubstep.bloodsrc`, `draccula_drill_grime.bloodsrc`, and `draccula_metal.bloodsrc`, and render notes) and `legacy/` (the Python generators `make_cards.py`, `make_sprite.py`, `sprite_anim.py`, `make_disclaimer.py`, `disclaimer_card.py`, `make_favicon.py`, `make_pic_card.py`, `make_clot_refs.py`, `make_clot_gif.py`, `make_clot_poses.py`, `make_ops101_card.py`, `make_release_video.py`, `make_release_video_003.py`, `make_release_video_004.py`). Film and score sources use a `.bloodsrc` extension so the Blood workspace loader does not treat them as project package sources; render instructions copy them to `.blood` inside a Bloodshot checkout. Re-running generators overwrites tracked media; inspect `git diff` and commit intentional asset changes only.
- Keep `README.md` and `AGENTS.md` free of lab-specific IPs, hostnames, account credentials, and deployment notes.

## Git workflow

- Default branch: `main`; remote: `origin`.
- Keep commits focused and messages imperative.
- Never commit `bin/`, logs, Python caches, or generated WAV intermediates (see `.gitignore`).
- The default PSK and demo operator accounts are checked in for convenience only. Do not add real engagement credentials; rotate/override them before any real deployment.
- GitHub Pages serves the repository root (`index.html`); changes to the site must keep all media/font/favicon paths relative.

## Security and scope

Use DRACCULA only on systems you own or have explicit written authorization to test. Do not add real secrets, live target data, or deployment-specific identifiers to the repository.
