#!/bin/bash
# The picture switches and trigger pedals on the Quick Race route: frames with and without them
# (work/cmp/NAME/*.png) and how far the car gets on a half and a full trigger.
# Usage: tests/enhance_frames.sh [TOOLKIT] [FRAMES] [EVERY]
cd "$(dirname "$0")/.."
TK=${1:-third_party/antstation} FRAMES=${2:-13000} EVERY=${3:-250}
mkdir -p work/cmp
make PS2BOX="$TK" ${LIVE:+LIVE=$LIVE} O=build-cmp JOBS="${JOBS:-$(nproc)}" > work/cmp/make.log 2>&1 || { echo BUILD FAILED; tail -15 work/cmp/make.log; exit 1; }
run() {  # NAME ROUTE FRAMES ENV...
    local d=work/cmp/$1 route=$2 n=$3; shift 3; mkdir -p "$d"
    env "$@" PS2_VCLOCK=1 PS2_PAD_SCRIPT="$(cat "routes/$route.txt")" timeout 2400 ./build-cmp/txr0 --headless --skip-movies \
        --frames "$n" --dump "$d" --dump-every "$EVERY" > "$d/run.log" 2>&1
    echo "$d: exit $?, $(ls "$d" | grep -c png) frames"; grep "\[game\] \(TXR0\|VBLANK\)" "$d/run.log"
}
[ -n "$PEDALS_ONLY" ] || { run base quickrace "$FRAMES" & run wide quickrace "$FRAMES" TXR0_WIDE=16:9 & run hud quickrace "$FRAMES" TXR0_HUD=1 & wait; }
# the game drives the rolling start itself (the first ~250 m), so compare well after it; 0 = no throttle
for t in 0 8192 16384 32767; do
    run "pedal$t" quickrace_grid 8050 PADS_PEDALS=1 PS2_VPADS="5000:0:+,5400:0:r$t" PS2_RAMDUMP=7000,8000 PS2_RAMDUMP_DIR="work/cmp/pedal$t" &
done; wait
for t in 0 8192 16384 32767; do for f in 7000 8000; do
    echo "trigger $t VBLANK $f: $(python3 tools/wearcheck.py --json "$HOME/.local/share/txr0-native/disc/SLUS_201.89" "work/cmp/pedal$t/ram_$f.bin" | tr -d '\n ' | grep -o '"distance_m":[0-9]*')"
    mv -f "work/cmp/pedal$t/ram_$f.bin" work/       # 32 MB each: not copied back
done; done
