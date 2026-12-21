#!/bin/bash
# Wear physics check (docs/wear.md): the Quick Race route with RAM dumps, then tools/wearcheck.py on
# them. Pass = every dump's grip, engine wear and wear tier come out bit-exact as the game's formulas
# (Nichita's research) say. Run with the wear switches off. About 5 minutes.
set -e
cd "$(dirname "$0")/.."
bash tests/race_ramdump.sh 8600 5600,6000,6500,7000,7500,8000,8500
python3 -I tools/wearcheck.py "${ELF:-$HOME/.local/share/txr0-native/disc/SLUS_201.89}" work/ramdump/ram_*.bin \
    > work/ramdump/wearcheck.txt
tail -12 work/ramdump/wearcheck.txt
