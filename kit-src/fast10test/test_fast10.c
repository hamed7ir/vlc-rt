/* vlc-rt: check and time the 10-bit -> 8-bit converter of VLC's swscale fast path (vlcrt_10to8.h) against
 * libswscale itself (our FFmpeg build, the same call VLC's swscale module makes: same size, SWS_BICUBIC).
 *   test_fast10.exe [frames for the 1080p timing, default 60]
 * correctness: 4:2:0, 4:2:2 and 4:4:4, many sizes (odd ones too), random samples plus the edge values; every
 * byte of the fast path must equal swscale's and the plain C version's. timing: 1920x1080 4:2:0, ms per frame
 * for swscale, the fast path (NEON on ARM32) and plain C. Last line: "RESULT: ok" or "RESULT: FAIL <n>".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <windows.h>
#include <libswscale/swscale.h>
#include <libavutil/pixfmt.h>
#include "vlcrt_10to8.h"

static uint32_t rng = 12345;
static unsigned rnd(void) { rng = rng * 1664525u + 1013904223u; return rng >> 8; }
static unsigned ceil_shift(unsigned v, int s) { return (v + (1u << s) - 1) >> s; }

static double now_ms(void)
{
    LARGE_INTEGER f, c;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart * 1000.0 / (double)f.QuadPart;
}

typedef struct { enum AVPixelFormat f10, f8; int hs, vs; const char *name; } pair_t;
static const pair_t pairs[] = {
    { AV_PIX_FMT_YUV420P10LE, AV_PIX_FMT_YUV420P, 1, 1, "4:2:0" },
    { AV_PIX_FMT_YUV422P10LE, AV_PIX_FMT_YUV422P, 1, 0, "4:2:2" },
    { AV_PIX_FMT_YUV444P10LE, AV_PIX_FMT_YUV444P, 0, 0, "4:4:4" },
};

typedef struct {
    unsigned w[3], h[3];
    int s16[3], s8[3];
    uint8_t *src[3], *sws[3], *fast[3], *ref[3];
} frame_t;

static int frame_alloc(frame_t *fr, const pair_t *p, unsigned w, unsigned h)
{
    memset(fr, 0, sizeof(*fr));
    for (int i = 0; i < 3; i++) {
        fr->w[i] = i ? ceil_shift(w, p->hs) : w;
        fr->h[i] = i ? ceil_shift(h, p->vs) : h;
        fr->s16[i] = (int)(fr->w[i] * 2 + 64);   /* padding past the row like VLC pictures */
        fr->s8[i] = (int)(fr->w[i] + 48);
        fr->src[i] = _aligned_malloc((size_t)fr->s16[i] * fr->h[i] + 64, 32);
        fr->sws[i] = _aligned_malloc((size_t)fr->s8[i] * fr->h[i] + 64, 32);
        fr->fast[i] = _aligned_malloc((size_t)fr->s8[i] * fr->h[i] + 64, 32);
        fr->ref[i] = _aligned_malloc((size_t)fr->s8[i] * fr->h[i] + 64, 32);
        if (!fr->src[i] || !fr->sws[i] || !fr->fast[i] || !fr->ref[i])
            return -1;
        memset(fr->sws[i], 0xAA, (size_t)fr->s8[i] * fr->h[i]);
        memset(fr->fast[i], 0x55, (size_t)fr->s8[i] * fr->h[i]);
        memset(fr->ref[i], 0x33, (size_t)fr->s8[i] * fr->h[i]);
        for (unsigned y = 0; y < fr->h[i]; y++) {
            uint16_t *row = (uint16_t *)(fr->src[i] + (size_t)y * fr->s16[i]);
            for (unsigned x = 0; x < fr->w[i]; x++) {
                unsigned r = rnd();
                /* one in eight: an edge value (0..3, 1020..1023) to hit the rounding and the 255 clamp */
                row[x] = (r & 7) == 0 ? (uint16_t)((r & 8) ? 1020 + ((r >> 4) & 3) : ((r >> 4) & 3))
                                      : (uint16_t)((r >> 4) % 1024);
            }
        }
    }
    return 0;
}

static void frame_free(frame_t *fr)
{
    for (int i = 0; i < 3; i++) {
        _aligned_free(fr->src[i]); _aligned_free(fr->sws[i]);
        _aligned_free(fr->fast[i]); _aligned_free(fr->ref[i]);
    }
}

static void run_sws(struct SwsContext *ctx, frame_t *fr, unsigned h)
{
    const uint8_t *s[4] = { fr->src[0], fr->src[1], fr->src[2], NULL };
    uint8_t *d[4] = { fr->sws[0], fr->sws[1], fr->sws[2], NULL };
    int ss[4] = { fr->s16[0], fr->s16[1], fr->s16[2], 0 };
    int ds[4] = { fr->s8[0], fr->s8[1], fr->s8[2], 0 };
    sws_scale(ctx, s, ss, 0, (int)h, d, ds);
}

static void run_fast(frame_t *fr)
{
    for (int i = 0; i < 3; i++)
        vlcrt_10to8_plane(fr->fast[i], fr->s8[i], fr->src[i], fr->s16[i], fr->w[i], fr->h[i]);
}

static void run_ref(frame_t *fr)
{
    for (int i = 0; i < 3; i++)
        for (unsigned y = 0; y < fr->h[i]; y++)
            vlcrt_10to8_row_c(fr->ref[i] + (size_t)y * fr->s8[i],
                              (const uint16_t *)(fr->src[i] + (size_t)y * fr->s16[i]), fr->w[i], y);
}

static unsigned compare(const frame_t *fr, uint8_t *const a[3], uint8_t *const b[3], const char *what,
                        const pair_t *p, unsigned w, unsigned h)
{
    unsigned bad = 0;
    for (int i = 0; i < 3; i++)
        for (unsigned y = 0; y < fr->h[i]; y++)
            for (unsigned x = 0; x < fr->w[i]; x++) {
                uint8_t va = a[i][(size_t)y * fr->s8[i] + x], vb = b[i][(size_t)y * fr->s8[i] + x];
                if (va != vb) {
                    if (bad < 5) {
                        uint16_t in = ((const uint16_t *)(fr->src[i] + (size_t)y * fr->s16[i]))[x];
                        printf("  MISMATCH %s %s %ux%u plane %d (%u,%u): in %u -> %u vs %u\n",
                               what, p->name, w, h, i, x, y, in, va, vb);
                    }
                    bad++;
                }
            }
    return bad;
}

int main(int argc, char **argv)
{
    int frames = argc > 1 ? atoi(argv[1]) : 60;
    static const unsigned sizes[][2] = {
        { 1920, 1080 }, { 1280, 720 }, { 1280, 544 }, { 1279, 543 }, { 854, 480 },
        { 33, 17 }, { 17, 9 }, { 16, 2 }, { 15, 1 }, { 9, 3 }, { 8, 8 }, { 2, 2 },
    };
    unsigned fails = 0, checked = 0;
#if defined(__ARM_NEON) || defined(__ARM_NEON__)
    printf("fast path: NEON\n");
#else
    printf("fast path: plain C\n");
#endif
    printf("swscale %u.%u.%u\n", swscale_version() >> 16, (swscale_version() >> 8) & 255, swscale_version() & 255);
    for (size_t pi = 0; pi < sizeof(pairs) / sizeof(pairs[0]); pi++)
        for (size_t si = 0; si < sizeof(sizes) / sizeof(sizes[0]); si++) {
            const pair_t *p = &pairs[pi];
            unsigned w = sizes[si][0], h = sizes[si][1];
            frame_t fr;
            if (frame_alloc(&fr, p, w, h)) { printf("out of memory\n"); return 2; }
            struct SwsContext *ctx = sws_getContext((int)w, (int)h, p->f10, (int)w, (int)h, p->f8,
                                                    SWS_BICUBIC, NULL, NULL, NULL);
            if (!ctx) { printf("sws_getContext failed %s %ux%u\n", p->name, w, h); fails++; frame_free(&fr); continue; }
            run_sws(ctx, &fr, h);
            run_fast(&fr);
            run_ref(&fr);
            unsigned b1 = compare(&fr, fr.fast, fr.sws, "fast/swscale", p, w, h);
            unsigned b2 = compare(&fr, fr.fast, fr.ref, "fast/plainC", p, w, h);
            if (b1 || b2)
                printf("%s %ux%u: %u differ from swscale, %u from plain C\n", p->name, w, h, b1, b2);
            fails += b1 + b2;
            checked++;
            sws_freeContext(ctx);
            frame_free(&fr);
        }
    printf("checked %u format/size cases, %u differing bytes\n", checked, fails);

    /* timing: 1080p 4:2:0, like a 10-bit HEVC or VP9 frame */
    {
        const pair_t *p = &pairs[0];
        frame_t fr;
        if (frame_alloc(&fr, p, 1920, 1080)) { printf("out of memory\n"); return 2; }
        struct SwsContext *ctx = sws_getContext(1920, 1080, p->f10, 1920, 1080, p->f8, SWS_BICUBIC, NULL, NULL, NULL);
        double t0, ms_sws, ms_fast, ms_ref;
        run_sws(ctx, &fr, 1080); run_fast(&fr); run_ref(&fr);    /* warm up */
        t0 = now_ms(); for (int i = 0; i < frames; i++) run_sws(ctx, &fr, 1080); ms_sws = (now_ms() - t0) / frames;
        t0 = now_ms(); for (int i = 0; i < frames; i++) run_fast(&fr); ms_fast = (now_ms() - t0) / frames;
        t0 = now_ms(); for (int i = 0; i < frames; i++) run_ref(&fr); ms_ref = (now_ms() - t0) / frames;
        printf("1920x1080 4:2:0, %d frames: swscale %.2f ms, fast path %.2f ms, plain C %.2f ms per frame "
               "(fast path %.1fx swscale)\n", frames, ms_sws, ms_fast, ms_ref, ms_fast > 0 ? ms_sws / ms_fast : 0.0);
        sws_freeContext(ctx);
        frame_free(&fr);
    }
    if (fails) printf("RESULT: FAIL %u\n", fails); else printf("RESULT: ok\n");
    return fails ? 1 : 0;
}
