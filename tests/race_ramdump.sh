#!/bin/bash
# RAM dumps during the Quick Race route (deterministic clock), for tools/wearcheck.py.
# Usage: tests/race_ramdump.sh [FRAMES] [VBLANK,VBLANK,...]   -> work/ramdump/ram_N.bin
set -e
cd "$(dirname "$0")/.."
FRAMES=${1:-9000}
DUMPS=${2:-5600,6000,6500,7000,7500,8000,8500,9000}
mkdir -p work/ramdump
make JOBS="${JOBS:-$(nproc)}" > work/ramdump/make.log 2>&1 || { tail -20 work/ramdump/make.log; exit 1; }
PS2_VCLOCK=1 PS2_PAD_SCRIPT="$(cat routes/quickrace.txt)" PS2_RAMDUMP="$DUMPS" PS2_RAMDUMP_DIR=work/ramdump \
    timeout 1800 ./build/txr0 --headless --skip-movies --frames "$FRAMES" > work/ramdump/run.log 2>&1
grep -c "RAM dumped" work/ramdump/run.log
