#!/bin/bash
# The picture in real windows (needs a desktop or a virtual one): the race in an ultrawide window that the camera follows,
# a square window, and full screen, with Vulkan validation. Usage: tests/window_shapes.sh [TOOLKIT]
# Pass = each run reaches its last VBLANK on a real window, the camera has the expected shape, no VUIDs.
cd "$(dirname "$0")/.."
TK=${1:-third_party/antstation}; mkdir -p work/win
make PS2BOX="$TK" ${LIVE:+LIVE=$LIVE} O=build-cmp JOBS="${JOBS:-$(nproc)}" > work/win/make.log 2>&1 || { echo BUILD FAILED; tail -15 work/win/make.log; exit 1; }
rm -f work/win/*.ok
run() {  # NAME SHAPE ENV...
    local log=work/win/$1.log shape=$2 name=$1; shift 2
    env "$@" PS2_VK_VALIDATE=1 PS2_VCLOCK=1 PS2_PAD_SCRIPT="$(cat routes/quickrace.txt)" timeout 1200 ./build-cmp/txr0 --skip-movies --frames 5100 > "$log" 2>&1
    local v; v=$(grep -c "VUID" "$log")
    if grep -q "^--frames .* reached" "$log" && grep -q "race camera shape $shape" "$log" && ! grep -q "video: headless\|running headless" "$log" && [ "$v" = 0 ]
    then touch "work/win/$name.ok"; echo "$name: ok (shape $shape, 0 VUIDs)"; else echo "$name: FAIL ($v VUIDs)"; grep "camera\|headless\|VUID\|FATAL" "$log" | head -5 | cut -c1-250; tail -2 "$log" | cut -c1-200; fi
}
run ultrawide 2.333 TXR0_WIDE=auto PS2_WINDOW=1680x720 &
run square 1.778 TXR0_WIDE=16:9 PS2_WINDOW=800x800 &
run fullscreen 1.778 TXR0_WIDE=auto PS2_FULLSCREEN=1 &
wait
[ "$(ls work/win/*.ok 2>/dev/null | wc -l)" = 3 ]
