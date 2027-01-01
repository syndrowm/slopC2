# Blood PIC emitter

`pic/` compiles a Blood 0.0.30 package into a raw position-independent code
(PIC) blob that a loader can map and call directly. The blob contract and
manifest format are defined in [`../abi/abi.md`](../abi/abi.md) and
[`../abi/manifest.schema.json`](../abi/manifest.schema.json).

## Layout

| Path | Purpose |
|---|---|
| `emit.blood` | Blood CLI that emits a raw blob and manifest for Linux or Windows x86_64. |
| `runtime/pic_rt.c` | Freestanding `memcpy`, `memset`, and `memmove` helpers linked only if needed. |
| `runtime/pic_inject.c` | Freestanding Linux `ptrace` / Windows PEB+WinAPI injection helpers used only by the inject module. |
| `linker/pic.ld` | Linux linker script placing `pic_entry` at address 0. |
| `examples/hello/` | Simple reference Blood package exporting a 2-arg `pic_entry` (ABI v1-compatible). |
| `modules/inject/` | Included Blood PIC module for process injection (ABI v2 input args: PID + payload). |
| `tests/test_pic.py` | End-to-end tests: Linux via mmap/ctypes, Windows via Wine and a no-CRT harness. |
| `tests/win_harness.c` | No-CRT Windows harness that maps an embedded blob and calls `pic_entry`. |

## Requirements

- Blood 0.0.30 on `PATH` (for example `export PATH="$HOME/.blood/bin:$PATH"`).
- `clang-19`, `ld.lld-19`, `lld-link-19`, and Python 3 for the test harness.
- For the Windows test: `/usr/lib/wine/wine64` and `kernel32.lib` from xwin
  (`~/.local/xwin/sdk/lib/um/x86_64/kernel32.lib`, or set `XWIN_DIR` or
  `PIC_KERNEL32_LIB`).

## Usage

From the repository root:

```sh
export PATH="$HOME/.blood/bin:$PATH"

blood build c2.pic_emit.main -o bin/pic-emit --release

./bin/pic-emit --package pic/examples/hello --target linux \
  --out bin/hello-linux.bin --manifest bin/hello-linux.json

./bin/pic-emit --package pic/examples/hello --target windows \
  --out bin/hello-win.bin --manifest bin/hello-win.json

# process-injection module loaded by the teamserver for `inject` tasks
./bin/pic-emit --package pic/modules/inject --target linux \
  --out bin/inject-linux.bin --manifest bin/inject-linux.json
./bin/pic-emit --package pic/modules/inject --target windows \
  --out bin/inject-win.bin --manifest bin/inject-win.json
```

Each invocation:

1. Runs `blood build <entry> --emit ir --release --target <triple>`.
2. Finds the IR shard defining `define hidden ccc i32 @pic_entry` and patches
   `target-cpu` to `x86-64`.
3. Compiles the shard, `runtime/pic_rt.c`, and `runtime/pic_inject.c` with
   `clang-19` (unused runtime functions are dropped by section GC).
4. Links with `ld.lld-19` (Linux) or `lld-link-19` with `.rdata` merged into
   `.text` (Windows).
5. Extracts the flat blob, checks that `pic_entry` is at offset 0 and that
   there are no relocations, and writes the manifest.

Pass `--work-dir DIR` to keep intermediate IR, object, and linked files.

## Writing a payload

A Blood package needs `ffi: Ffi { symbols: ["pic_entry"] }` in its
`package.blood` and an exported entry point:

```blood
@c_fn("pic_entry", signal_safe: true)
pub fn entry(mut out: [u8], input: [u8]) -> i32 {
    let msg = [104u8, 105u8]
    let n = if out.len() < msg.len() { out.len() } else { msg.len() }
    for i in 0..n {
        out[i] = msg[i]
    }
    n.to_i32()
}
```

Include a `main` that calls the entry so Blood emits it; the extracted blob
contains only the code reachable from `pic_entry` and does not depend on the
Blood runtime. The loader passes `input` as the ABI v2 input buffer; older
2-argument payloads simply ignore it.

The `modules/inject/` module accepts `u32 pid` + `u32 payload_len` + payload
bytes in `input` and runs the injection helper for the target OS.

## Tests

```sh
python3 pic/tests/test_pic.py
```

The test emits both targets, runs the Linux blob in-process with
`mmap`/`mprotect` and `ctypes`, and builds/runs the Windows no-CRT harness
under Wine. Both must produce exactly `hello from Blood PIC\n` and return 21.

## Limitations

- Targets are limited to Linux x86_64 and Windows x86_64.
- Payloads are freestanding: only `memcpy`, `memset`, and `memmove` are
  provided, and payloads must not rely on writable static data or external
  imports.
- The Windows blob is extracted from `.text` only; `.rdata` is merged into it,
  but `.data`/`.bss` are not included.
- The Windows test requires xwin's `kernel32.lib` for the harness; the payload
  itself has no imports.
