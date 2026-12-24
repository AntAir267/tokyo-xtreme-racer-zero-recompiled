# Building Tokyo Xtreme Racer Zero: Recompiled

Linux on x86-64. These steps describe the setup the project was built with; they haven't been run
from scratch on a fresh machine, so expect to adjust them. You need:

- your own disc image of Tokyo Xtreme Racer Zero, USA (SLUS-20189);
- clang (the build uses clang-20 by default; `make CC=clang` for another version), make;
- Python 3 for the translator, with rabbitizer 1.16.2;
- SDL3 (built from source), the Vulkan headers and loader, `glslangValidator` (it compiles the toolkit's shaders), FFmpeg's libavcodec and libavutil
  (development packages), pkg-config.

## 1. The game files

    mkdir -p ~/.local/share/txr0-native/disc
    cp "/path/to/your image.iso" "$HOME/.local/share/txr0-native/Tokyo Xtreme Racer - Zero (USA).iso"
    7z x "$HOME/.local/share/txr0-native/Tokyo Xtreme Racer - Zero (USA).iso" SLUS_201.89 -o"$HOME/.local/share/txr0-native/disc"

The program the build translates is disc/SLUS_201.89; the runtime reads everything else from the
image. Known good: SLUS_201.89 with SHA-256
cbf3df9e60ab9b6c14f63e2d268e75bee57eb85e56f8a32cace32409943ecc73.

## 2. The AntStation Toolkit

    git clone --branch v0.15.0 --recurse-submodules https://github.com/AntAir267/AntStation third_party/antstation
    cd third_party/antstation
    python3 -m venv .venv && .venv/bin/pip install rabbitizer==1.16.2

SDL3 goes into the toolkit's third_party/sdl3 (headers in include/, the library in lib/):

    git clone --branch release-3.2.0 https://github.com/libsdl-org/SDL /tmp/SDL
    cmake -S /tmp/SDL -B /tmp/SDL/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$PWD/third_party/sdl3"
    cmake --build /tmp/SDL/build -j && cmake --install /tmp/SDL/build
    cd ../..

(Any SDL 3.2 release works; the install's lib/ must hold libSDL3.so.0.)

## 3. Build and run

    make
    ./build/txr0

The first `make` translates the game into gen/ (a few minutes) and compiles it. The memory card is
the folder ~/.local/share/txr0-native/memcard. Useful switches: `--skip-movies`, `--headless`,
`--frames N`, `--dump DIR` (PNG frames); environment variables for tests are described in the
AntStation Toolkit's sources (PS2_PAD_SCRIPT for scripted pads, PS2_VCLOCK=1 for a repeatable clock;
routes/ has examples).

`PS2_GS=vk ./build/txr0` draws the PS2's graphics on the graphics card instead of the CPU. It is new
and experimental. In the race it was faster on every card we timed, from a little to about twice as
fast; on a slower one the title and menus were slower than with the CPU.
