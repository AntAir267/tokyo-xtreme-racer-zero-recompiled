#!/bin/bash
# Save in the Quest garage, then boot again from that card and load it. Uses its own empty memory card
# (a throwaway XDG_DATA_HOME whose game files link to the real ones), never the player's.
# Pass = the save's files are there, both runs reach their last VBLANK, loading leaves the card as it was,
# and the loaded game is out on the road by the end (the race camera is in use, which needs a car).
# Usage: tests/saveload.sh [TOOLKIT] [EVERY]   Frames: work/save/save, work/save/load
cd "$(dirname "$0")/.."
TK=${1:-third_party/antstation} EVERY=${2:-100} REAL=$HOME/.local/share/txr0-native
mkdir -p work/save/save work/save/load
make PS2BOX="$TK" ${LIVE:+LIVE=$LIVE} O=build-cmp JOBS="${JOBS:-$(nproc)}" > work/save/make.log 2>&1 || { echo BUILD FAILED; tail -15 work/save/make.log; exit 1; }
DATA=$(mktemp -d "$PWD/work/save/data.XXXXXX"); mkdir -p "$DATA/txr0-native"
for f in "$REAL"/*; do [ "$(basename "$f")" = memcard ] || ln -s "$f" "$DATA/txr0-native/"; done
run() {  # NAME ROUTE FRAMES
    XDG_DATA_HOME=$DATA TXR0_WIDE=16:9 PS2_VCLOCK=1 PS2_PAD_SCRIPT="$(cat "routes/$2.txt")" timeout 1500 ./build-cmp/txr0 --headless --skip-movies \
        --frames "$3" --dump "work/save/$1" --dump-every "$EVERY" > "work/save/$1/run.log" 2>&1
    echo "$1: exit $?"
}
run save save "${SAVE_FRAMES:-5600}"
(cd "$DATA/txr0-native/memcard" && find . -type f -printf '%s %p\n') | tee work/save/card.txt
sum=$(cd "$DATA/txr0-native/memcard" && find . -type f -exec sha256sum {} + | sort)
run load load "${LOAD_FRAMES:-3600}"
fail=0
[ "$(grep -c BASLUS-20189 work/save/card.txt)" -ge 4 ] || { echo "no save on the card"; fail=1; }
for r in save load; do grep -q "^--frames .* reached" "work/save/$r/run.log" || { echo "$r stopped early"; fail=1; }; done
grep -q "wide camera at" work/save/load/run.log || { echo "the loaded game never got on the road"; fail=1; }
[ "$sum" = "$(cd "$DATA/txr0-native/memcard" && find . -type f -exec sha256sum {} + | sort)" ] && echo "card unchanged by loading" || { echo "card CHANGED by loading"; fail=1; }
rm -r -- "${DATA:?}/txr0-native/memcard"; find "$DATA" -type l -delete; rmdir "$DATA/txr0-native" "$DATA"
[ $fail = 0 ] && echo "PASS: saved, loaded and driving" || echo FAIL
exit $fail
