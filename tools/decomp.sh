#!/bin/bash
# Decompile functions with Ghidra into work/decomp/<addr>.c (already-done ones are skipped).
#   tools/decomp.sh 10ee90 10eaac ...
ROOT=$(cd "$(dirname "$0")/.." && pwd)
need=()
for a in "$@"; do a=$(printf '%08x' 0x$a); [ -f "$ROOT/work/decomp/$a.c" ] || need+=("$a"); done
[ ${#need[@]} -eq 0 ] && exit 0
~/.local/opt/ghidra_12.1.4_PUBLIC/support/analyzeHeadless "$ROOT/work/ghidra" txr0 -process SLUS_201.89 -noanalysis -readOnly \
    -scriptPath "$ROOT/tools/ghidra" -postScript Decompile.java "$ROOT/work/decomp" "${need[@]}" > "$ROOT/work/decomp/last.log" 2>&1
grep -E "ERROR|no function" "$ROOT/work/decomp/last.log" | head -5
