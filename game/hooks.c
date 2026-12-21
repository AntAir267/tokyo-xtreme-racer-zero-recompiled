#include <string.h>
/* C the port runs inside the game's code (tools/eec.py PATCH_ENTRY / PATCH_AFTER). */
#include "kernel.h"
#include "movie.h"

static int read_switch(const char *name) {
    const char *value = getenv(name);
    if (!value || strcmp(value, "1") != 0) return 0;
    LOG("[game] %s enabled", name);
    return 1;
}

/* Wear and shop patches from Nichita (Voccccc), evidence/wear-and-parts.md (CC0).
   v1 -> f1 is both the engine clamp threshold and divisor [verified: dis_15e910.txt]. */
void hook_no_engine_wear(CPU *c) {
    static int enabled = -1;
    if (enabled < 0) enabled = read_switch("TXR0_NO_ENGINE_WEAR");
    if (enabled) c->r[3].d[0] = 0x4e6e6b28;  /* 1e9f */
}

/* Each wheel loads its own 10000.0f divisor into v1 [verified: dis_15e910.txt]. */
void hook_no_tire_wear(CPU *c) {
    static int enabled = -1;
    if (enabled < 0) enabled = read_switch("TXR0_NO_TIRE_WEAR");
    if (enabled) c->r[3].d[0] = 0x4e6e6b28;  /* 1e9f */
}

/* Change only the loaded a0. The shop clamps its copy [verified: dis_212600.txt].
   The progress bytes at 0x37fd64 belong to the save (wear-and-parts.md §2). */
void hook_all_parts(CPU *c) {
    static int enabled = -1;
    if (enabled < 0) enabled = read_switch("TXR0_ALL_PARTS");
    if (enabled) c->r[4].d[0] = 0xff;
}

/* 0x10cbc0 is the game's write() for the console (fd 1 and 2), which sends text to a debug
   station over DECI2 and waits for it [verified: decompile 0x10cbc0 -> 0x10dbe0, syscall 0x7c].
   No station exists here: print to our log and return the length. Other fds go on as normal. */
int hook_tty_write(CPU *c) {
    u32 fd = A0, buf = A1, len = A2;
    if (fd != 1 && fd != 2) return 0;
    const char *p = guest_ptr(buf);
    if (p && len < 0x10000) { fputs("[game] ", stderr); fwrite(p, 1, len, stderr); if (len && p[len - 1] != '\n') fputc('\n', stderr); }
    RET(len);
    return 1;
}

/* 0x143370 starts the game's movie decode thread (libmpeg on the IPU). 0x13f910(manager, index)
   calls it with the manager's player, *(manager + 0x14); the manager is the global at 0x375ca8 and
   the movie index sits at manager + 0x28; names are at 0x277bf0 + index * 8 ("\\MOV\\LOGO.PSS;1"...)
   [verified: decompile of 0x13f910, table dump]. We play the file natively instead (movie.c). */
int hook_movie_start(CPU *c) {
    u32 player = A0, manager = RDF32(0x375ca8);
    u32 index = RDF32(manager + 0x28);
    if (RDF32(manager + 0x14) != player || index > 3) {
        LOG("movie hook: unexpected player %08x (manager %08x index %u); leaving it to the game", player, manager, index);
        return 0;
    }
    const char *name = guest_ptr(RDF32(0x277bf0 + index * 8));
    return name && movie_start(player, name);
}
