/* CRLF-safe output chokepoint -- od_disp_str()/od_printf() never
   translate a bare '\n' to '\r\n' (confirmed against OpenDoors' own
   source, not assumed), which staircases text on a real telnet/SSH
   terminal even though it looks fine through a cooked-mode local PTY.
   Tracks the last character sent across calls and inserts '\r' before
   any '\n' not already preceded by one -- same fix already proven in
   RDQ3's common.c dout() and ANetCRAFT's ac_dout(), not reinvented
   here. Built in from Phase 0 so no later phase rediscovers it. */
#include "../include/anetdraw.h"
#include "OpenDoor.h"
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include "../include/wingui.h"
#ifdef _WIN32
#include <windows.h>
#else
#include <sys/time.h>
#endif

static char g_dout_last_char = 0;

/* To a caller: od_disp(), which only sends. od_disp_emu() also runs
   OpenDoors' ANSI emulator for the sysop's local window, and on Windows
   that repainted the whole console window on the BBS computer for every
   screen update, a single typed letter included, before the caller got
   an answer. Nobody watches that window; --console turns it back on.

   Without a caller (local mode in a console or a terminal): od_disp_emu().
   With od_disp_str() a Windows sysop testing with -L --console sees raw
   escape codes instead of the editor (seen under Wine). On Linux -L,
   stdio IS the "remote" side. Both send the same bytes, because
   od_no_ra_codes is set in ad_door_init(). */
static int g_mirror = 0;

void ad_output_mirror(int on) { g_mirror = on; }

static void ad_emit_raw(const char *buf) {
#ifdef _WIN32
    /* Windows -L: the door's own window draws it (wingui.c) */
    if (ad_gui_active()) {
        ad_gui_write(buf, strlen(buf));
        return;
    }
#endif
    if (od_control.baud != 0 && !g_mirror) od_disp(buf, (INT)strlen(buf), FALSE);
    else od_disp_emu(buf, TRUE);
}

/* Local mode under a UTF-8 locale. OpenDoors' own CP437->UTF-8 output
   conversion (ODCom.c) passes every byte below 0x80 through untouched,
   so the CP437 picture glyphs 0x01-0x1F and 0x7F (arrows, triangles,
   smileys, card suits, the house) reach the terminal as control codes.
   A terminal swallows those without moving the cursor, which cut rows
   one column short: broken dialog borders and stale cells at the right
   edge (seen by Jerry in a Linux terminal, 2026-09-29). So the door
   converts by itself. Text goes through ad_dout() (bytes >= 0x80
   converted, control codes kept as control codes), and the renderer
   sends each canvas cell as its real glyph through ad_cp437_utf8(). */
static int g_utf8 = 0;

void ad_output_take_utf8(void) {
    if (od_control.od_cp437_to_utf8_out) {
        od_control.od_cp437_to_utf8_out = FALSE;
        g_utf8 = 1;
    }
}

int ad_output_utf8(void) { return g_utf8; }

static void ad_emit(const char *buf) {
    char conv[4096 * 3 + 1];
    size_t n = 0;
    const unsigned char *p;
    if (!g_utf8) { ad_emit_raw(buf); return; }
    for (p = (const unsigned char *)buf; *p; p++) {
        if (*p < 0x80) conv[n++] = (char)*p;
        else n += ad_cp437_utf8(*p, conv + n);
        if (n > sizeof(conv) - 4) { conv[n] = 0; ad_emit_raw(conv); n = 0; }
    }
    conv[n] = 0;
    if (n) ad_emit_raw(conv);
}

void ad_dout_utf8(const char *s) {
    if (s && *s) ad_emit_raw(s);
}

void ad_dout(const char *s) {
    char buf[4096];
    size_t bi = 0;
    const char *p;
    if (!s) return;
    for (p = s; *p; ++p) {
        char c = *p;
        if (c == '\n' && g_dout_last_char != '\r') {
            if (bi + 1 >= sizeof(buf)) { buf[bi] = 0; ad_emit(buf); bi = 0; }
            buf[bi++] = '\r';
        }
        if (bi + 1 >= sizeof(buf)) { buf[bi] = 0; ad_emit(buf); bi = 0; }
        buf[bi++] = c;
        g_dout_last_char = c;
    }
    if (bi) { buf[bi] = 0; ad_emit(buf); }
}

static FILE *g_trace = NULL;
static double g_trace_t0 = 0;

static double now_ms(void) {
#ifdef _WIN32
    return (double)GetTickCount();
#else
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec * 1000.0 + tv.tv_usec / 1000.0;
#endif
}

int ad_trace_open(const char *path) {
    g_trace = fopen(path, "a");
    if (!g_trace) return 0;
    g_trace_t0 = now_ms();
    /* wall-clock anchor, so a trace can be lined up with logs taken on
       another machine (e.g. util/lagproxy.py on the caller's side) */
    fprintf(g_trace, "--- ANetDRAW trace start epoch=%.3f (then: ms since start, event)\n",
            g_trace_t0 / 1000.0);
    fflush(g_trace);
    return 1;
}

void ad_trace(const char *fmt, ...) {
    va_list ap;
    if (!g_trace) return;
    fprintf(g_trace, "%10.1f ", now_ms() - g_trace_t0);
    va_start(ap, fmt);
    vfprintf(g_trace, fmt, ap);
    va_end(ap);
    fputc('\n', g_trace);
    fflush(g_trace);
}

void ad_doutf(const char *fmt, ...) {
    char buf[4096];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    ad_dout(buf);
}
