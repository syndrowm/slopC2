#!/bin/sh
# Cross-compile the Windows beacon (x86_64-pc-windows-msvc) from Linux.
# Requires: clang-19 + lld-19, and MSVC CRT + Windows SDK libraries from xwin:
#   xwin splat --output "$HOME/.local/xwin"
# Uses ~/.local/bin/win-clang wrapper (adds /libpath to xwin's crt + sdk libs).
set -eu
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
: "${BLOOD_CC:=$HOME/.local/bin/win-clang}"
export BLOOD_CC
blood build c2.beacon.main -o bin/beacon.exe --release --target x86_64-pc-windows-msvc
file bin/beacon.exe 2>/dev/null || ls -lh bin/beacon.exe
