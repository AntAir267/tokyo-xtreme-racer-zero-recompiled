/* Tokyo Xtreme Racer Zero (NTSC-U SLUS-20189) on the AntStation Toolkit: what the toolkit needs to know. */
#include "game.h"
#include "enhance.h"

/* IOP modules run as real R3000 code on the toolkit's IOP core (Genki's sound driver and the Sony
   libraries under it); everything else stays HLE. */
static const char *const iop_modules[] = { "LIBSD", "MODMIDI", "MODHSYN", "GNKSOUND", NULL };

const Ps2Game g_game = {
    .name = "Tokyo Xtreme Racer Zero",
    .boot = "SLUS_201.89",
    .share_dir = "txr0-native",
    .iso = "Tokyo Xtreme Racer - Zero (USA).iso",
    .loadfile_version = "2140",          /* the game insists on it [verified: 0x111000] */
    .iop_modules = iop_modules,
    .init = enhance_init,
    .vblank = enhance_vblank,
};
