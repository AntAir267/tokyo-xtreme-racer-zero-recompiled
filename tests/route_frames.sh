#!/bin/bash
# Frame dumps of a pad route under the deterministic clock, for writing routes.
# Usage: tests/route_frames.sh ROUTEFILE FRAMES EVERY [ENV=VAL...]  -> work/frames/*.png
set -e
cd "$(dirname "$0")/.."
ROUTE=$1 FRAMES=$2 EVERY=$3; shift 3
mkdir -p work/frames
make JOBS="${JOBS:-$(nproc)}" > work/frames/make.log 2>&1 || { tail -20 work/frames/make.log; exit 1; }
env "$@" PS2_VCLOCK=1 PS2_PAD_SCRIPT="$(cat "$ROUTE")" timeout 1800 \
    ./build/txr0 --headless --skip-movies --frames "$FRAMES" --dump work/frames --dump-every "$EVERY" \
    > work/frames/run.log 2>&1
ls work/frames | grep -c png
