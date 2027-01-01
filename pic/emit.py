#!/usr/bin/env python3
"""Compile a Blood package into a raw position-independent code (PIC) blob.

The package must expose a C ABI entry point named pic_entry. The blob is a
flat image with the entry at offset 0 and no unresolved symbols or runtime
dependencies.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUNTIME_C = BASE / "runtime" / "pic_rt.c"
LINKER_SCRIPT = BASE / "linker" / "pic.ld"

SYMBOL = "pic_entry"
ABI_VERSION = 1
MANIFEST_SCHEMA = "slopc2.pic.manifest.v1"

TARGETS = {
    "linux": "x86_64-unknown-linux-musl",
    "windows": "x86_64-pc-windows-msvc",
}

SHARD_RE = re.compile(r"^define hidden ccc i32 @pic_entry\s*\(", re.MULTILINE)
TARGET_CPU_RE = re.compile(r'"target-cpu"="[^"]*"')
ENTRY_RE = re.compile(r'^\s*entry\s*:\s*"([^"]+)"', re.MULTILINE)


class EmitError(RuntimeError):
    pass


def run(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise EmitError(f"command failed ({proc.returncode}): {' '.join(cmd)}\n{detail}")


def find_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise EmitError(f"required tool not found on PATH: {name}")
    return path


def package_entry(package: Path) -> str:
    manifest = package / "package.blood"
    if not manifest.is_file():
        raise EmitError(f"missing package manifest: {manifest}")
    match = ENTRY_RE.search(manifest.read_text(encoding="utf-8"))
    if not match:
        raise EmitError(f"no entry found in {manifest}")
    return match.group(1)


def patch_shard(shard: Path) -> Path:
    text = shard.read_text(encoding="utf-8")
    if not SHARD_RE.search(text):
        raise EmitError(f"shard {shard.name} has no pic_entry definition")
    text, count = TARGET_CPU_RE.subn('"target-cpu"="x86-64"', text)
    if count == 0:
        text = text.replace(
            'attributes #0 = {',
            'attributes #0 = { "target-cpu"="x86-64"',
            1,
        )
    patched = shard.with_name("pic_shard.ll")
    patched.write_text(text, encoding="utf-8")
    return patched


def emit_ir(package: Path, entry: str, triple: str, ir_dir: Path) -> Path:
    blood = find_tool("blood")
    if ir_dir.exists():
        shutil.rmtree(ir_dir)
    run(
        [
            blood,
            "build",
            entry,
            "--emit",
            "ir",
            "--release",
            "--target",
            triple,
            "-o",
            str(ir_dir),
        ],
        cwd=package,
    )
    matches = []
    for path in sorted(ir_dir.glob("*.ll")):
        if SHARD_RE.search(path.read_text(encoding="utf-8")):
            matches.append(path)
    if len(matches) != 1:
        raise EmitError(
            f"expected exactly one shard defining {SYMBOL}, found {len(matches)}"
        )
    return matches[0]


def compile_objects(
    shard_ll: Path, triple: str, work: Path, target: str
) -> tuple[Path, Path]:
    clang = find_tool("clang-19")
    common = [
        "-ffunction-sections",
        "-fdata-sections",
        "-fno-stack-protector",
        "-fno-builtin",
        "-fno-asynchronous-unwind-tables",
        "-fno-unwind-tables",
        "-Wno-override-module",
        f"--target={triple}",
    ]
    shard_o = work / "shard.o"
    rt_o = work / "pic_rt.o"
    run([clang, "-c", str(shard_ll), "-o", str(shard_o), "-O3", *common])
    run(
        [
            clang,
            "-c",
            str(RUNTIME_C),
            "-o",
            str(rt_o),
            "-O2",
            "-ffreestanding",
            *common,
        ]
    )
    return shard_o, rt_o


def link_linux(shard_o: Path, rt_o: Path, work: Path) -> Path:
    lld = find_tool("ld.lld-19")
    elf = work / "payload.elf"
    run(
        [
            lld,
            "-T",
            str(LINKER_SCRIPT),
            "--gc-sections",
            "--no-undefined",
            "--build-id=none",
            "-z",
            "noexecstack",
            "-o",
            str(elf),
            str(shard_o),
            str(rt_o),
        ]
    )
    return elf


def link_windows(shard_o: Path, rt_o: Path, work: Path) -> Path:
    lld = find_tool("lld-link-19")
    pe = work / "payload.exe"
    run(
        [
            lld,
            "/nologo",
            "/machine:x64",
            f"/entry:{SYMBOL}",
            "/nodefaultlib",
            "/subsystem:console",
            "/merge:.rdata=.text",
            "/opt:ref",
            f"/out:{pe}",
            str(shard_o),
            str(rt_o),
        ]
    )
    return pe


def extract_elf(path: Path) -> tuple[bytes, int]:
    data = path.read_bytes()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise EmitError(f"{path} is not a 64-bit little-endian ELF")
    e_shoff = struct.unpack_from("<Q", data, 0x28)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    if e_shentsize != 64 or e_shnum == 0:
        raise EmitError(f"{path} has an unsupported section header table")

    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        (
            sh_name,
            sh_type,
            sh_flags,
            sh_addr,
            sh_offset,
            sh_size,
            sh_link,
            sh_info,
            sh_addralign,
            sh_entsize,
        ) = struct.unpack_from("<IIQQQQIIQQ", data, off)
        sections.append(
            {
                "name_off": sh_name,
                "type": sh_type,
                "flags": sh_flags,
                "addr": sh_addr,
                "offset": sh_offset,
                "size": sh_size,
                "link": sh_link,
                "entsize": sh_entsize,
            }
        )

    shstr = sections[e_shstrndx]
    shstr_data = data[shstr["offset"] : shstr["offset"] + shstr["size"]]

    def section_name(section: dict) -> str:
        start = section["name_off"]
        end = shstr_data.find(b"\0", start)
        return shstr_data[start:end].decode("ascii", "replace")

    for section in sections:
        section["name"] = section_name(section)
        if section["type"] in (4, 9) or section["name"].startswith((".rel", ".rela")):
            raise EmitError("linked ELF still contains relocations")
        if section["type"] == 6 or section["name"] == ".dynamic":
            raise EmitError("linked ELF contains dynamic linking metadata")

    # Collect allocated initialized sections, and ensure no undefined symbols.
    image_end = 0
    initialized = []
    for section in sections:
        if section["flags"] & 0x2 and section["type"] != 8:  # SHF_ALLOC, not NOBITS
            if section["size"]:
                initialized.append(section)
                image_end = max(image_end, section["addr"] + section["size"])
    if not initialized:
        raise EmitError("linked ELF has no allocated sections")

    symtab = next((s for s in sections if s["type"] == 2), None)
    entry_offset = None
    if symtab is not None:
        strtab = sections[symtab["link"]]
        str_data = data[strtab["offset"] : strtab["offset"] + strtab["size"]]
        entsize = symtab["entsize"] or 24
        for off in range(symtab["offset"], symtab["offset"] + symtab["size"], entsize):
            st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
                "<IBBHQQ", data, off
            )
            end = str_data.find(b"\0", st_name)
            name = str_data[st_name:end].decode("ascii", "replace")
            if st_shndx == 0 and name:
                raise EmitError(f"linked ELF has undefined symbol: {name}")
            if name == SYMBOL:
                entry_offset = st_value
    if entry_offset is None:
        raise EmitError(f"linked ELF does not define {SYMBOL}")
    if entry_offset != 0:
        raise EmitError(f"{SYMBOL} is at offset {entry_offset}, expected 0")

    image = bytearray(image_end)
    for section in initialized:
        start = section["addr"]
        src = data[section["offset"] : section["offset"] + section["size"]]
        image[start : start + section["size"]] = src
    return bytes(image), 0


def extract_pe(path: Path) -> tuple[bytes, int]:
    data = path.read_bytes()
    if data[:2] != b"MZ":
        raise EmitError(f"{path} is not a PE image")
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off : pe_off + 4] != b"PE\0\0":
        raise EmitError(f"{path} has no PE signature")
    coff = pe_off + 4
    nsections = struct.unpack_from("<H", data, coff + 2)[0]
    opt_size = struct.unpack_from("<H", data, coff + 16)[0]
    opt = coff + 20
    if struct.unpack_from("<H", data, opt)[0] != 0x20B:
        raise EmitError(f"{path} is not a PE32+ image")
    entry_rva = struct.unpack_from("<I", data, opt + 16)[0]
    sections_off = opt + opt_size
    sections = []
    for i in range(nsections):
        off = sections_off + i * 40
        raw_name = data[off : off + 8].split(b"\0", 1)[0]
        name = raw_name.decode("ascii", "replace")
        vsize, vaddr, rawsize, rawptr = struct.unpack_from("<IIII", data, off + 8)
        sections.append(
            {
                "name": name,
                "vsize": vsize,
                "vaddr": vaddr,
                "rawsize": rawsize,
                "rawptr": rawptr,
            }
        )

    text = next((s for s in sections if s["name"] == ".text"), None)
    if text is None:
        raise EmitError("PE image has no .text section")
    if any(s["name"] == ".reloc" and s["vsize"] for s in sections):
        raise EmitError("PE image has base relocations; blob is not position independent")

    if not (text["vaddr"] <= entry_rva < text["vaddr"] + max(text["vsize"], text["rawsize"])):
        raise EmitError(f"PE entry RVA {entry_rva:#x} is outside .text")
    entry_offset = entry_rva - text["vaddr"]
    if entry_offset != 0:
        raise EmitError(f"{SYMBOL} is at offset {entry_offset}, expected 0")

    size = text["vsize"] or text["rawsize"]
    size = min(size, text["rawsize"])
    start = text["rawptr"]
    if start + size > len(data):
        raise EmitError("PE .text section extends beyond the file")
    return data[start : start + size], entry_offset


def emit(package: Path, target: str, out: Path, manifest: Path | None, work_dir: Path | None) -> dict:
    if target not in TARGETS:
        raise EmitError(f"unsupported target: {target}")
    triple = TARGETS[target]
    package = package.resolve()
    entry = package_entry(package)

    temp = None
    if work_dir is None:
        temp = tempfile.TemporaryDirectory(prefix="blood-pic-")
        work = Path(temp.name)
    else:
        work = work_dir.resolve()
        work.mkdir(parents=True, exist_ok=True)
    try:
        shard = emit_ir(package, entry, triple, work / "ir")
        patched = patch_shard(shard)
        shard_o, rt_o = compile_objects(patched, triple, work, target)
        if target == "linux":
            artifact = link_linux(shard_o, rt_o, work)
            blob, entry_offset = extract_elf(artifact)
        else:
            artifact = link_windows(shard_o, rt_o, work)
            blob, entry_offset = extract_pe(artifact)

        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(blob)
        digest = hashlib.sha256(blob).hexdigest()
        info = {
            "schema": MANIFEST_SCHEMA,
            "abi_version": ABI_VERSION,
            "target": triple,
            "platform": target,
            "symbol": SYMBOL,
            "entry_offset": entry_offset,
            "size": len(blob),
            "sha256": digest,
        }
        if manifest is not None:
            manifest.parent.mkdir(parents=True, exist_ok=True)
            manifest.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        return info
    finally:
        if temp is not None:
            temp.cleanup()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path, help="Blood package directory")
    parser.add_argument("--target", required=True, choices=sorted(TARGETS), help="output platform")
    parser.add_argument("--out", required=True, type=Path, help="raw blob output path")
    parser.add_argument("--manifest", type=Path, help="manifest JSON output path")
    parser.add_argument("--work-dir", type=Path, help="keep intermediate files here")
    args = parser.parse_args(argv)
    try:
        info = emit(args.package, args.target, args.out, args.manifest, args.work_dir)
    except EmitError as exc:
        print(f"emit.py: error: {exc}", file=sys.stderr)
        return 1
    print(
        f"wrote {args.out} ({info['size']} bytes, sha256 {info['sha256']}, "
        f"entry offset {info['entry_offset']}, target {info['target']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
