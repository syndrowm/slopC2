# DRACCULA Roadmap

## 0.0.4 — Engagement Operations (released)

Moved DRACCULA from a strong lab/demo C2 to an engagement-ready operator
platform on top of 0.0.3's application-level chunking (`CHUNK` frames,
4 MB transfer/exec cap):

- [x] **Blood PIC emitter** — `pic/emit.blood` compiles Blood packages to raw
      Linux/Windows PIC blobs and manifests without a Python emitter.
- [x] **Modular process injection** — `inject <beacon> <pid> <blob>` is a PIC
      module (`pic/modules/inject`) loaded by the teamserver: Linux `ptrace` +
      remote `mmap`, Windows PEB-resolved kernel32 + `CreateRemoteThread`.
- [x] **Rebrand** — project, UI, docs, and assets renamed to DRACCULA.

The remaining Engagement Operations scope moved into 0.0.5.

## 0.0.5 — Hardened Sessions (released)

Hardens the teamserver and beacon protocol and makes operator state survive
restarts:

- [x] **Auth hardening** — Argon2id password hashes in `ops.txt` (`src/auth.blood`,
      `--hash-password`), plaintext entries rejected; web/API sessions use
      `Authorization: Bearer` tokens with TTL (`--token-ttl`), query-string
      tokens rejected; 5-failure 30 s account lockout; operator/web listeners
      bind `127.0.0.1` by default (`--bind`).
- [x] **Per-beacon keys + replay protection** — PSK is used only for enrollment;
      each beacon session derives an X25519 key (`HELLO` / `HELLO_ACK`), nonces
      are per-direction counters, and receivers enforce a 64-packet replay window.
- [x] **Persistent teamserver state + audit** — durable beacons, tasks,
      results, and events under `--state DIR` (`src/store.blood`); in-flight
      tasks are re-queued after a restart, task history is pruned at
      `--max-tasks`, and a rotating `audit.log` (`--audit-max`) records logins,
      tasks, results, and beacon transitions.
- [x] **Random beacon identity** — instance seed persisted in
      `$TMPDIR/.draccula-beacon-id` (`--id` override) so cloned hosts no longer
      share a beacon ID.

## 0.0.6 — Hybrid PQC (in progress)

Hardens beacon key agreement against future quantum adversaries:

- [x] **Hybrid PQC key agreement** — X25519 + ML-KEM-768 (FIPS 203) per-beacon
      session keys. HELLO carries the beacon X25519 public key and ML-KEM-768
      encapsulation key; HELLO_ACK carries the server X25519 public key and
      ML-KEM-768 ciphertext; the session key mixes both shared secrets plus the
      transcript (`src/mlkem.blood`, KAT cross-checked against OpenSSL 3.5).
- [x] **0.0.6 release film** — 30.0 s 1080p60 gothic 96 BPM Bloodshot film
      (`marketing/bloodshot/draccula_006_film/draccula_006.bloodsrc`), poster
      `media/release-0.0.6.png`, `bloodshot verify` CLEAN and picture/audio QA passed
      (0 flash violations, -14.5 LUFS / -1.5 dBTP, 0 clipped samples).
- [ ] **Operator roles + TLS** — role-based permissions and TLS on the
      operator/web listeners via `pkg/tls`.
- [ ] **Pivoting** — SOCKS5 proxy and TCP port forwarding through a beacon,
      plus internal port scan.
- [ ] **Engagement profiles / beacon builder** — per-engagement PSK, server
      list, sleep/jitter, kill date, and target defaults; no baked lab defaults.
- [ ] **Transport fallback** — TCP/TLS or HTTPS beacon listener alongside
      KCP/UDP, with optional HTTP proxy support.

### Follow-ups after 0.0.6

- Richer PIC ABI (input arguments, structured output, multiple calls).
- Interactive shell and task cancellation/streaming output.
- Persistence parity: Windows service/scheduled task, Linux systemd/cron options.
- Operator UX: beacon tags/notes, command history/completion, file browser,
  task timeline, web/native UI parity.
- Optional BOF/COFF loader alongside Blood PIC.
- Real Windows VM test matrix and CI/reproducible builds.
- Protocol hardening: padding, configurable check-in windows.

## Release history

| Version | Theme | Notes |
|---|---|---|
| 0.0.2 | PIC release | Blood → raw PIC payloads, memory-only loader, Linux + Windows beacons, web/native UI, release film. |
| 0.0.3 | Chunked transport | 64 KiB `CHUNK` frames, 4 MB transfer/exec cap, 1.2 MB roundtrip, London drill/grime release film. |
| 0.0.4 | Engagement Operations | Blood PIC emitter, modular process injection (`pic/modules/inject`), DRACCULA rebrand, rebrand release film. |
| 0.0.5 | Hardened Sessions | Argon2id operator auth, bearer tokens with TTL and lockout, X25519 per-beacon session keys with replay protection, persistent state + audit log, random beacon identity. |
| 0.0.6 | Hybrid PQC | X25519 + ML-KEM-768 (FIPS 203) hybrid beacon key agreement in `src/mlkem.blood`, transcript-bound `c2/session/v3` session keys, 30 s 1080p60 release film. |
