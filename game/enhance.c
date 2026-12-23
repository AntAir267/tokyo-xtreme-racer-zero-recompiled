/* Optional picture enhancements, all off by default (README, "Optional switches"):
     TXR0_WIDE=16:9 (any W:H up to 32:9, or auto = the window's shape)   a wider race camera
     TXR0_HUD=1                                                         whole strokes in the dashboard digits

   Ported to C from PipeKnight's Tokyo Xtreme Racer Zero project
   (https://github.com/PipeKnight/tokyo-xtreme-racer-zero, commit 8250e21, v0.1.16: its wide-camera and
   txrz-hud patches), MIT licence:
     Copyright (c) 2026 PipeKnight
     Copyright (c) 2026 Samir Nuri
     Copyright (c) 2026 exoteric33
   (licence text in LICENSES/LICENSE.pipeknight-txrz). The camera's layout, the rules that tell the 2D
   layer from the 3D one, and the digit sprites' signature are PipeKnight's findings. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "kernel.h"
#include "gs.h"
#include "video.h"
#include "pads.h"
#include "enhance.h"

#define ORIGINAL (4.0f / 3.0f)
extern u64 g_gs_frame;                  /* gs.c */
static float want;                      /* the shape asked for; 0 = off, < 0 = the window's */
static float active = ORIGINAL;         /* the shape the race camera has now */
static int hud_filter;

/* ---- the camera */
/* The game keeps its views in an array 2144 bytes apart: the main one (640x224, a field) and a
   half-height one after it (640x112). Words 0-1: width and height; from byte 20: horizontal scale
   (1.0), vertical scale (0.4667), centre 2048, 2048, then 2.0; the depth just before.
   [verified on SLUS-20189: the only match in seven race RAM dumps, always at 0x748350] */
enum { STRIDE = 2144, SCALE = 20, KNOWN = 0x748350 };
static float last = 1.0f;               /* the horizontal scale we wrote */

static u32 word(const u8 *p) { u32 v; memcpy(&v, p, 4); return v; }
static float num(const u8 *p) { float v; memcpy(&v, p, 4); return v; }
static int view_ok(const u8 *v, u32 height) {
    if (word(v) != 640 || word(v + 4) != height) return 0;
    const u8 *p = v + SCALE;
    float x = num(p), depth = num(p - 4), y = num(p + 4);
    return (x == 1.0f || x == last) && depth > 20.0f && depth < 4000.0f && y > 0.46f && y < 0.47f &&
           word(p + 8) == 2048 && word(p + 12) == 2048 && num(p + 16) == 2.0f;
}
static int pair_ok(u32 a) { return view_ok(g_ram + a, 224) && view_ok(g_ram + a + STRIDE, 112); }

static void camera_tick(float ratio) {
    static u32 base, cursor;
    if (base && !pair_ok(base)) base = 0;
    if (!base && pair_ok(KNOWN)) base = KNOWN;
    if (!base) {                        /* another layout: look through 1 MB a VBLANK */
        const u32 limit = RAM_SIZE - STRIDE - 80;
        u32 stop = cursor + (1u << 20) < limit ? cursor + (1u << 20) : limit;
        for (u32 i = cursor; i < stop && !base; i += 4) if (word(g_ram + i) == 640 && pair_ok(i)) base = i;
        cursor = stop == limit ? 0 : stop;
    }
    static u32 told;
    if (base != told) LOG(base ? "[game] VBLANK %llu: wide camera at %08x" : "[game] VBLANK %llu: camera gone (%08x), 4:3", (unsigned long long)g_gs_frame, base);
    told = base;
    if (!base) { active = ORIGINAL; return; }
    static float shown;
    if (ratio != shown) LOG("[game] VBLANK %llu: race camera shape %.3f", (unsigned long long)g_gs_frame, ratio);
    shown = ratio;
    last = ORIGINAL / ratio;            /* only the main view: the mirror keeps its own shape */
    memcpy(g_ram + base + SCALE, &last, 4);
    active = ratio;
}

/* ---- the 2D layer */
static GsContext *touched;
static u64 old_scissor, old_tex1;

/* The dashboard, map and text: drawn straight in 640-wide screen pixels */
static int is_2d(const GsVertex *v, int n, u32 attr, const GsContext *c) {
    if (((c->frame >> 16) & 63u) != 10u || ((c->test >> 17) & 3u) != 1u || (v[0].z > 2u && v[0].z != 0x788u)) return 0;
    if (attr & 16u) {
        u32 psm = (u32)(c->tex0 >> 20) & 63u;
        if (!(attr & 256u) || (psm != PSMT8 && psm != PSMT4 && psm != PSMCT16)) return 0;
    } else if ((attr & 7u) == 6u && n == 2) {
        int h = (int)v[1].y - (int)v[0].y;
        if (h >= 210 * 16 || h <= -210 * 16) return 0;    /* a screen clear */
    }
    return 1;
}
/* squeezed towards the centre, so it keeps its shape in the wider picture */
static void squeeze_2d(GsVertex *v, int n, GsContext *c) {
    const float k = ORIGINAL / active;
    const int centre = (int)(c->xyoffset & 0xffffu) + 320 * 16;
    for (int i = 0; i < n; i++) v[i].x = (u32)((float)centre + (float)((int)v[i].x - centre) * k + 0.5f);
    u32 l = (u32)c->scissor & 2047u, r = (u32)(c->scissor >> 16) & 2047u;
    if (r > l && r < 639 && r - l > 40) {                 /* the map's clip box moves with it */
        u32 nl = (u32)(320.5f + ((float)l - 320.0f) * k), nr = (u32)(320.5f + ((float)(r + 1) - 320.0f) * k) - 1;
        c->scissor = (c->scissor & ~0x07ff07ffull) | nl | ((u64)nr << 16);
    }
}

/* The speed and odometer digits are half-height PSMT4 sprites placed between two lines and sampled
   nearest, so a field shows only every other row of the font and loses its horizontal strokes (a 0
   looks like two bars). Sample at texel centres across and blend the two rows. */
static int whole_digits(GsVertex *v, u32 attr, GsContext *c) {
    if ((attr & 0x1f8u) != 0x110u || ((c->tex0 >> 20) & 63u) != PSMT4 || (c->tex1 & 0x1fcu) || (c->clamp & 15u) != 10u) return 0;
    if (v[0].z || v[1].z || ((v[0].y - (u32)(c->xyoffset >> 32)) & 15u) != 8u ||
        v[1].y <= v[0].y || v[1].v <= v[0].v || v[1].x <= v[0].x || v[1].u <= v[0].u) return 0;
    const u32 h = v[1].y - v[0].y, size = (u32)(c->tex0 >> 26) & 255u;    /* TW, TH */
    if (v[1].v - v[0].v != h * 2 + 1 || v[1].u - v[0].u != v[1].x - v[0].x) return 0;
    if (!((size == 0x56 && h == 255) || (size == 0x76 && h == 63) || (size == 0x37 && h == 63) ||
          (size == 0x47 && h == 127) || (size == 0x77 && (h == 127 || h == 255)))) return 0;
    v[0].u += 8; v[1].u += 8;
    c->tex1 |= 0x60u;                   /* MMAG, MMIN: linear, for this sprite */
    return 1;
}

/* Ours: a sprite drawn texel for pixel and squeezed would drop whole columns of small text. Blend
   instead: linear, from texel centres, so rows stay exact and columns share what they lose. */
static void smooth_squeezed(GsVertex *v, u32 attr, GsContext *c) {
    if (!(attr & 16u) || !(attr & 256u) || (c->tex1 & 0x1fcu)) return;
    if (v[1].y <= v[0].y || v[1].x <= v[0].x || v[1].v - v[0].v != v[1].y - v[0].y || v[1].u - v[0].u != v[1].x - v[0].x) return;
    v[0].u += 8; v[1].u += 8; v[0].v += 8; v[1].v += 8;
    c->tex1 |= 0x60u;
}

static void prim_hook(GsVertex *v, int n) {
    u32 attr = (u32)(g_gs.prmodecont & 1u ? g_gs.prim : (g_gs.prim & 7u) | (g_gs.prmode & ~7ull));
    touched = &g_gs.ctx[(attr >> 9) & 1u];
    old_scissor = touched->scissor; old_tex1 = touched->tex1;
    const int wide = active > ORIGINAL && is_2d(v, n, attr, touched), sprite = (attr & 7u) == 6u && n == 2;
    if (sprite && !((hud_filter || wide) && whole_digits(v, attr, touched)) && wide) smooth_squeezed(v, attr, touched);
    if (wide) squeeze_2d(v, n, touched);
}
static void prim_done(void) { touched->scissor = old_scissor; touched->tex1 = old_tex1; }

/* ---- trigger pedals (PADS_PEDALS=1), ours */
/* The game bends button pressure into pedal travel and gets to full early: the throttle reaches 20% at
   pressure 30 and 100% at 60, the brake 50% at 10 and 100% at 127 [verified: decompile 0x158E40]. This
   is the way back, so a trigger's whole pull counts: half a pull is half a pedal. */
static uint8_t pedal_curve(int brake, int pull) {
    float t = (float)pull / 255.0f, p;
    if (brake) p = t < 0.5f ? t / 0.5f * 10.0f : 10.0f + (t - 0.5f) / 0.5f * 117.0f;
    else p = t < 0.2f ? t / 0.2f * 30.0f : 30.0f + (t - 0.2f) / 0.8f * 30.0f;
    if (pull >= 250) return 255;
    return (uint8_t)(p < 1.0f ? 1.0f : p + 0.5f);
}

/* ---- */
void enhance_vblank(void) {
    if (want == 0) return;
    float ratio = want;
    int w, h;
    if (ratio < 0) ratio = video_window_size(&w, &h) && h > 0 ? (float)w / (float)h : ORIGINAL;
    if (ratio > 32.0f / 9.0f) ratio = 32.0f / 9.0f;
    if (ratio < ORIGINAL) ratio = ORIGINAL;
    camera_tick(ratio);
    g_video_aspect = active;
}

void enhance_init(void) {
    pads_pedal_curve = pedal_curve;
    const char *e = getenv("TXR0_WIDE");
    float w, h;
    if (e && !strcmp(e, "auto")) want = -1.0f;
    else if (e && sscanf(e, "%f:%f", &w, &h) == 2 && w > 0 && h > 0 && w / h > ORIGINAL) want = w / h;
    else if (e && *e && strcmp(e, "0")) LOG("[game] TXR0_WIDE=%s not understood (16:9, 21:9, auto)", e);
    e = getenv("TXR0_HUD");
    hud_filter = e && e[0] == '1';
    if (want != 0 || hud_filter) { g_gs_prim_hook = prim_hook; g_gs_prim_done = prim_done; }
    if (want != 0) LOG("[game] TXR0_WIDE enabled (%s)", getenv("TXR0_WIDE"));
    if (hud_filter) LOG("[game] TXR0_HUD enabled");
}
