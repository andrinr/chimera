#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-$PWD/../../work/zig-cache}"
export ZIG_LOCAL_CACHE_DIR="${ZIG_LOCAL_CACHE_DIR:-$PWD/../../work/zig-local}"
ZIG=${ZIG:-../../work/webcompiler/ziglang/zig}
tmp=$(mktemp -d)
out=Guide/dist/engine.js
flags=()
if [[ -n "${STUDY_ENGINE:-}" ]]; then out="$STUDY_ENGINE"; flags=(-DBRANCH_STUDY); fi
if [[ -n "${CASE_ENGINE:-}" ]]; then out="$CASE_ENGINE"; flags=(-DCASE_TEST); fi
"$ZIG" c++ ${flags[@]+"${flags[@]}"} -target wasm32-freestanding -nostdlib -nostdinc++ -fno-exceptions -fno-rtti -ffreestanding -mbulk-memory -std=c++17 -O3 -Wl,--no-entry -Wl,--export-memory Simulation/browser.cpp -o "$tmp/game.wasm"
printf "const GAME_BINARY='" > "$out"
base64 < "$tmp/game.wasm" | tr -d '\n' >> "$out"
echo "';" >> "$out"
