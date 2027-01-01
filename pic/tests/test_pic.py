#!/usr/bin/env python3
"""End-to-end tests for the Blood PIC emitter and hello example."""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PIC_DIR = TESTS_DIR.parent
REPO_ROOT = PIC_DIR.parent
EMIT = REPO_ROOT / "bin" / "pic-emit"
HELLO = PIC_DIR / "examples" / "hello"
INJECT = PIC_DIR / "examples" / "inject"
HARNESS_C = TESTS_DIR / "win_harness.c"
EXPECTED = b"hello from Blood PIC\n"
TARGETS = {
    "linux": "x86_64-unknown-linux-musl",
    "windows": "x86_64-pc-windows-msvc",
}


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)
    if proc.returncode != 0:
        raise AssertionError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc


def emit_target(target: str, out_dir: Path, package: Path = HELLO, name: str = "hello") -> tuple[bytes, dict]:
    blob = out_dir / f"{name}-{target}.bin"
    manifest = out_dir / f"{name}-{target}.json"
    if not EMIT.is_file():
        raise AssertionError(f"PIC emitter not built: {EMIT} (run: blood build c2.pic_emit.main -o bin/pic-emit --release)")
    run(
        [
            str(EMIT),
            "--package",
            str(package),
            "--target",
            target,
            "--out",
            str(blob),
            "--manifest",
            str(manifest),
        ]
    )
    data = blob.read_bytes()
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    assert meta["schema"] == "draccula.pic.manifest.v2"
    assert meta["abi_version"] == 2
    assert meta["target"] == TARGETS[target]
    assert meta["platform"] == target
    assert meta["symbol"] == "pic_entry"
    assert meta["entry_offset"] == 0
    assert meta["size"] == len(data)
    assert meta["sha256"] == hashlib.sha256(data).hexdigest()
    return data, meta


def test_linux(blob: bytes, meta: dict) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    libc.mmap.restype = ctypes.c_void_p
    libc.mmap.argtypes = [
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_long,
    ]
    libc.mprotect.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
    libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]

    page = 4096
    size = (len(blob) + page - 1) // page * page
    addr = libc.mmap(None, size, 3, 0x22, -1, 0)  # RW, MAP_PRIVATE|MAP_ANONYMOUS
    if addr in (None, ctypes.c_void_p(-1).value):
        raise AssertionError(f"mmap failed: {ctypes.get_errno()}")
    try:
        ctypes.memmove(addr, blob, len(blob))
        if libc.mprotect(addr, size, 5) != 0:  # RX
            raise AssertionError(f"mprotect failed: {ctypes.get_errno()}")
        fn_type = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_size_t)
        fn = fn_type(addr + meta["entry_offset"])
        out = ctypes.create_string_buffer(64)
        n = fn(ctypes.cast(out, ctypes.c_void_p), 64)
        assert n == 21, f"pic_entry returned {n}, expected 21"
        assert out.raw[:n] == EXPECTED, f"unexpected output: {out.raw[:n]!r}"

        small = ctypes.create_string_buffer(8)
        n = fn(ctypes.cast(small, ctypes.c_void_p), 8)
        assert n == 8, f"truncated pic_entry returned {n}, expected 8"
        assert small.raw[:n] == EXPECTED[:8], f"unexpected truncated output: {small.raw[:n]!r}"
    finally:
        libc.munmap(addr, size)


def find_kernel32() -> Path:
    override = os.environ.get("PIC_KERNEL32_LIB")
    if override:
        path = Path(override)
        if path.is_file():
            return path
        raise AssertionError(f"PIC_KERNEL32_LIB does not exist: {path}")
    candidates = []
    xwin = os.environ.get("XWIN_DIR")
    if xwin:
        candidates.append(Path(xwin) / "sdk" / "lib" / "um" / "x86_64" / "kernel32.lib")
    candidates.append(Path.home() / ".local" / "xwin" / "sdk" / "lib" / "um" / "x86_64" / "kernel32.lib")
    candidates.append(Path("/usr/x86_64-w64-mingw32/lib/kernel32.lib"))
    for path in candidates:
        if path.is_file():
            return path
    raise AssertionError(
        "kernel32.lib not found; set XWIN_DIR or PIC_KERNEL32_LIB "
        f"(looked in: {', '.join(str(p) for p in candidates)})"
    )


def write_blob_inc(path: Path, blob: bytes, entry_offset: int) -> None:
    lines = [
        f"#define PIC_ENTRY_OFFSET {entry_offset}u",
        "static const unsigned char pic_blob[] = {",
    ]
    for i in range(0, len(blob), 16):
        chunk = ", ".join(str(b) for b in blob[i : i + 16])
        lines.append(f"    {chunk},")
    lines.append("};")
    lines.append(f"static const unsigned int pic_blob_len = {len(blob)}u;")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_windows(blob: bytes, meta: dict, work: Path) -> None:
    clang = shutil.which("clang-19")
    lld_link = shutil.which("lld-link-19")
    if not clang or not lld_link:
        raise AssertionError("clang-19 and lld-link-19 are required for the Windows test")
    wine = Path("/usr/lib/wine/wine64")
    if not wine.is_file():
        found = shutil.which("wine64")
        if not found:
            raise AssertionError("wine64 not found at /usr/lib/wine/wine64")
        wine = Path(found)

    win_dir = work / "win-harness"
    win_dir.mkdir(parents=True, exist_ok=True)
    write_blob_inc(win_dir / "pic_blob.inc", blob, meta["entry_offset"])
    obj = win_dir / "win_harness.obj"
    exe = win_dir / "win_harness.exe"
    run(
        [
            clang,
            "--target=x86_64-pc-windows-msvc",
            "-c",
            str(HARNESS_C),
            "-o",
            str(obj),
            "-O2",
            "-ffreestanding",
            "-fno-builtin",
            "-fno-stack-protector",
            "-fno-asynchronous-unwind-tables",
            "-fno-unwind-tables",
            "-mno-stack-arg-probe",
            f"-I{win_dir}",
        ]
    )
    run(
        [
            lld_link,
            "/nologo",
            "/machine:x64",
            "/entry:main",
            "/nodefaultlib",
            "/subsystem:console",
            f"/out:{exe}",
            str(obj),
            str(find_kernel32()),
        ]
    )
    env = os.environ.copy()
    env["WINEDEBUG"] = "-all"
    proc = subprocess.run(
        [str(wine), str(exe)],
        env=env,
        capture_output=True,
        timeout=120,
    )
    assert proc.returncode == 0, (
        f"wine harness exited {proc.returncode}\n"
        f"stdout: {proc.stdout!r}\nstderr: {proc.stderr.decode(errors='replace')}"
    )
    assert proc.stdout == EXPECTED, f"unexpected Wine output: {proc.stdout!r}"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="blood-pic-test-") as tmp:
        work = Path(tmp)
        linux_blob, linux_meta = emit_target("linux", work)
        windows_blob, windows_meta = emit_target("windows", work)
        test_linux(linux_blob, linux_meta)
        print(f"linux: ok ({linux_meta['size']} bytes, sha256 {linux_meta['sha256']})")
        test_windows(windows_blob, windows_meta, work)
        print(f"windows: ok ({windows_meta['size']} bytes, sha256 {windows_meta['sha256']})")
        inject_linux, inject_linux_meta = emit_target("linux", work, INJECT, "inject")
        inject_windows, inject_windows_meta = emit_target("windows", work, INJECT, "inject")
        assert len(inject_linux) > 1000
        assert len(inject_windows) > 1000
        print(f"inject linux: ok ({inject_linux_meta['size']} bytes)")
        print(f"inject windows: ok ({inject_windows_meta['size']} bytes)")
    print("all PIC tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
