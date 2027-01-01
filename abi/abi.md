# Blood PIC ABI (version 2)

This document defines the contract between a Blood PIC payload blob and the
loader that executes it (for example the DRACCULA beacon).

## Blob contract

- A payload is a **raw flat binary image**, not an ELF or PE file.
- The entry point is at **offset 0** of the blob. On Windows the emitter
  computes the entry offset from the PE headers and refuses to emit a blob
  whose entry is not at offset 0; on Linux `pic_entry` must be linked at
  address 0.
- The blob is position independent and self-contained: no relocations, no
  dynamic imports, and no external runtime libraries. Any needed `memcpy`,
  `memset`, or `memmove` is linked in as freestanding code.
- The loader should allocate a zero-filled, page-aligned region at least
  `size` bytes long, copy the blob to the start, change the mapping to
  read+execute, and call the entry at `entry_offset`.
- Read-only constants may live inline in the blob (for example the Windows
  `.rdata` section is merged into `.text`). Payloads should not rely on
  writable static data, because the loaded mapping is executable but not
  writable.

## Entry signature

```c
int32_t pic_entry(uint8_t *out_ptr, size_t out_len,
                  const uint8_t *in_ptr, size_t in_len);
```

- `out_ptr` points to a caller-provided output buffer of `out_len` bytes.
- `in_ptr` points to caller-provided input bytes of `in_len` bytes (may be NULL/0).
- The payload writes at most `out_len` bytes into `out_ptr`.
- A non-negative return value is the number of bytes written and must not exceed
  `out_len`.
- A negative return value is an error. Its magnitude is the number of error-text
  bytes written into `out_ptr`; the loader prefixes them with `pic failed: ` and
  marks the task failed.
- Version-1 payloads that only consume `out_ptr`/`out_len` remain compatible;
  the loader always supplies all four arguments and older callees ignore the
  extra registers.

For the reference example, `pic_entry` writes `hello from Blood PIC\n` and
returns 21 when `out_len >= 21`; with a smaller buffer it writes `out_len`
bytes and returns `out_len`.

## Supported targets

| Platform | Blood / clang target triple | Toolchain |
|---|---|---|
| Linux x86_64 | `x86_64-unknown-linux-musl` | `clang-19`, `ld.lld-19` |
| Windows x86_64 | `x86_64-pc-windows-msvc` | `clang-19`, `lld-link-19` |

The emitter patches Blood's default `target-cpu` from `x86-64-v3` to `x86-64`
so blobs run on baseline x86_64 CPUs.

## Manifest

Each emitted blob is accompanied by a JSON manifest conforming to
[`manifest.schema.json`](manifest.schema.json):

| Field | Type | Description |
|---|---|---|
| `schema` | string | Always `"draccula.pic.manifest.v2"`. |
| `abi_version` | integer | PIC ABI version, currently `2`. |
| `target` | string | Target triple used to build the blob. |
| `platform` | string | `"linux"` or `"windows"`. |
| `symbol` | string | Entry symbol name, always `"pic_entry"`. |
| `entry_offset` | integer | Entry point offset within the blob; must be `0`. |
| `size` | integer | Blob size in bytes. |
| `sha256` | string | Lowercase hex SHA-256 of the blob bytes. |

Loaders should verify `size` and `sha256` before mapping a blob and use
`entry_offset` to locate the entry point.
