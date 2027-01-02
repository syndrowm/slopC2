# DRACCULA Roadmap

## 0.0.4 — Engagement Operations (in progress)

The goal is to move DRACCULA from a strong lab/demo C2 to an engagement-ready
operator platform. 0.0.3 delivered application-level chunking (`CHUNK` frames,
4 MB transfer/exec cap); 0.0.4 builds on it:

- [x] **Blood PIC emitter** — `pic/emit.blood` compiles Blood packages to raw
      Linux/Windows PIC blobs and manifests without a Python emitter.
- [x] **Modular process injection** — `inject <beacon> <pid> <blob>` is a PIC
      module (`pic/modules/inject`) loaded by the teamserver: Linux `ptrace` +
      remote `mmap`, Windows PEB-resolved kernel32 + `CreateRemoteThread`.
- [x] **Rebrand** — project, UI, docs, and assets renamed to DRACCULA.
- [ ] **Pivoting** — SOCKS5 proxy and TCP port forwarding through a beacon,
      plus internal port scan.
- [ ] **Engagement profiles / beacon builder** — per-engagement PSK, server
      list, sleep/jitter, kill date, and target defaults; no baked lab defaults.
- [x] **Persistent teamserver state + audit** — durable beacons, tasks,
      results, events, and a rotating `audit.log` across restarts (`src/store.blood`);
      in-flight tasks are re-queued and task history is pruned at `--max-tasks`.
- [ ] **Transport fallback** — TCP/TLS or HTTPS beacon listener alongside
      KCP/UDP, with optional HTTP proxy support.
- [~] **Auth hardening** — Argon2id password hashes (`src/auth.blood`), bearer
      tokens with TTL (`--token-ttl`), login lockout, and loopback-default
      operator/web binding are done. Still open: operator roles and TLS on the
      operator/web listeners (needs `pkg/tls`).

### Follow-ups after 0.0.4

- Richer PIC ABI (input arguments, structured output, multiple calls).
- Interactive shell and task cancellation/streaming output.
- Persistence parity: Windows service/scheduled task, Linux systemd/cron options.
- Operator UX: beacon tags/notes, command history/completion, file browser,
  task timeline, web/native UI parity.
- Optional BOF/COFF loader alongside Blood PIC.
- Real Windows VM test matrix and CI/reproducible builds.
- Protocol hardening: ~~replay protection, per-beacon keys/ephemeral key exchange~~ (done: X25519
  per-beacon session keys, counter nonces, 64-packet replay window), padding,
  configurable check-in windows.

## Release history

| Version | Theme | Notes |
|---|---|---|
| 0.0.2 | PIC release | Blood → raw PIC payloads, memory-only loader, Linux + Windows beacons, web/native UI, release film. |
| 0.0.3 | Chunked transport | 64 KiB `CHUNK` frames, 4 MB transfer/exec cap, 1.2 MB roundtrip, London drill/grime release film. |
| 0.0.4 | Engagement Operations | Blood PIC emitter, modular process injection (`pic/modules/inject`), DRACCULA rebrand, rebrand release film. |
