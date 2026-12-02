# Tokyo Xtreme Racer Zero native, built on the AntStation Toolkit, checked out at
# third_party/antstation (a release tag). `make` regenerates gen/ when the translator or config/
# changes. Game files: ~/.local/share/txr0-native (BUILDING.md).
BIN = txr0
ELF ?= $(HOME)/.local/share/txr0-native/disc/SLUS_201.89
PS2BOX ?= third_party/antstation
# The SDL3 build and the translator's Python venv: by default inside the AntStation checkout
# (third_party/antstation/third_party/sdl3 and .venv; ps2box.mk). LIVE names another AntStation
# folder to take them from instead; private/local.mk (not in the repository) may set it.
-include private/local.mk
ifneq ($(LIVE),)
SDL3   ?= $(LIVE)/third_party/sdl3
PY     ?= $(LIVE)/.venv/bin/python -I
endif
include $(PS2BOX)/ps2box.mk
