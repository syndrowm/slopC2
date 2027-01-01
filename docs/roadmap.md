# SLOP C2 Roadmap

## 0.0.3 — Engagement Operations (in progress)

The goal is to move SLOP C2 from a strong lab/demo C2 to an engagement-ready
operator platform.

- [x] **Application-level chunking** — large tasks and results are split into
      `CHUNK` frames and reassembled on the other side. Lifts the KCP
      single-message limit; beacon download and `exec` output cap is now 4 MB.
- [ ] **Pivoting** — SOCKS5 proxy and TCP port forwarding through a beacon,
      plus internal port scan.
- [ ] **Engagement profiles / beacon builder** — per-engagement PSK, server
      list, sleep/jitter, kill date, and target defaults; no baked lab defaults.
- [ ] **Persistent teamserver state + audit** — durable beacons, tasks,
      results, events, operator actions, and exportable timeline across restarts.
- [ ] **Transport fallback** — TCP/TLS or HTTPS beacon listener alongside
      KCP/UDP, with optional HTTP proxy support.
- [ ] **Auth hardening** — hashed operator passwords, session expiry,
      operator roles, and TLS on operator/web APIs.

### Follow-ups after 0.0.3

- Richer PIC ABI (input arguments, structured output, multiple calls).
- Interactive shell and task cancellation/streaming output.
- Persistence parity: Windows service/scheduled task, Linux systemd/cron options.
- Operator UX: beacon tags/notes, command history/completion, file browser,
  task timeline, web/native UI parity.
- Optional BOF/COFF loader alongside Blood PIC.
- Real Windows VM test matrix and CI/reproducible builds.
- Protocol hardening: replay protection, per-beacon keys/ephemeral key
  exchange, padding, configurable check-in windows.

## Release history

| Version | Theme | Notes |
|---|---|---|
| 0.0.2 | PIC release | Blood → raw PIC payloads, memory-only loader, Linux + Windows beacons, web/native UI, release film. |
| 0.0.3 | Engagement Operations | In progress; chunked transfer landed. |
