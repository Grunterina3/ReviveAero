/*
 * ReviveAero "Morning Hills" wallpaper renderer.
 *
 * A fully procedural, photo-styled scene in the glossy 2000s stock-photo
 * manner: volumetric cumulus clouds, a sun with bloom and lens flare,
 * layered rolling hills with textured grass and individual blades along the
 * ridges, iridescent soap bubbles that refract the scene, bokeh, vignette
 * and film grain. No photographs or third-party images are used.
 *
 *   cc -O3 -march=native -ffast-math -o hills hills.c -lm
 *   ./hills W H SEED out.ppm
 *
 * License: GPL-3.0-or-later (code); rendered images CC-BY-SA-4.0.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float r, g, b; } rgb;
static int W, H;
static rgb *img;

/* ---------------------------------------------------------------- utils -- */
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline float smooth(float a, float b, float x) {
    float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t);
}
static inline rgb C(float r, float g, float b) { rgb c = {r / 255.f, g / 255.f, b / 255.f}; return c; }
static inline rgb mixc(rgb a, rgb b, float t) { rgb c = {mixf(a.r, b.r, t), mixf(a.g, b.g, t), mixf(a.b, b.b, t)}; return c; }
static inline rgb scale(rgb a, float s) { rgb c = {a.r * s, a.g * s, a.b * s}; return c; }
static inline rgb addc(rgb a, rgb b) { rgb c = {a.r + b.r, a.g + b.g, a.b + b.b}; return c; }
static inline rgb screen(rgb a, rgb b) {
    rgb c = {1 - (1 - a.r) * (1 - b.r), 1 - (1 - a.g) * (1 - b.g), 1 - (1 - a.b) * (1 - b.b)}; return c;
}
#define PX(x, y) img[(size_t)(y) * W + (x)]

static uint32_t rng_state = 1;
static inline float frand(void) {   /* xorshift32 -> [0,1) */
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 17; rng_state ^= rng_state << 5;
    return (rng_state & 0xFFFFFF) / 16777216.0f;
}

/* -------------------------------------------------------- perlin noise -- */
static int perm[512];
static void noise_seed(uint32_t s) {
    int p[256];
    for (int i = 0; i < 256; i++) p[i] = i;
    rng_state = s * 2654435761u + 1;
    for (int i = 255; i > 0; i--) { int j = (int)(frand() * (i + 1)); int t = p[i]; p[i] = p[j]; p[j] = t; }
    for (int i = 0; i < 512; i++) perm[i] = p[i & 255];
}
static inline float grad(int h, float x, float y) {
    switch (h & 7) {
    case 0: return x + y; case 1: return x - y; case 2: return -x + y; case 3: return -x - y;
    case 4: return x; case 5: return -x; case 6: return y; default: return -y;
    }
}
static inline float fade(float t) { return t * t * t * (t * (t * 6 - 15) + 10); }
static float noise(float x, float y) {           /* ~[-1,1] */
    int xi = (int)floorf(x), yi = (int)floorf(y);
    float xf = x - xi, yf = y - yi;
    xi &= 255; yi &= 255;
    int aa = perm[perm[xi] + yi], ab = perm[perm[xi] + yi + 1];
    int ba = perm[perm[xi + 1] + yi], bb = perm[perm[xi + 1] + yi + 1];
    float u = fade(xf), v = fade(yf);
    float x1 = mixf(grad(aa, xf, yf), grad(ba, xf - 1, yf), u);
    float x2 = mixf(grad(ab, xf, yf - 1), grad(bb, xf - 1, yf - 1), u);
    return mixf(x1, x2, v) * 0.85f;
}
static float fbm(float x, float y, int oct) {
    float s = 0, a = 0.5f, n = 0;
    for (int i = 0; i < oct; i++) { s += a * noise(x, y); n += a; x = x * 2.03f + 17.1f; y = y * 2.03f + 9.7f; a *= 0.5f; }
    return s / n;
}

/* --------------------------------------------------------------- scene -- */
static float HORIZON, SUNX, SUNY;

static rgb sky_at(float x, float y) {
    float t = clampf(y / HORIZON, 0, 1.2f);
    rgb top = C(18, 92, 196), mid = C(64, 156, 232), hor = C(196, 234, 252);
    rgb c = t < 0.55f ? mixc(top, mid, smooth(0, 0.55f, t)) : mixc(mid, hor, smooth(0.55f, 1.0f, t));
    /* brighter, warmer air around the sun */
    float d = hypotf(x - SUNX, y - SUNY) / W;
    c = screen(c, scale(C(255, 250, 225), 0.55f * expf(-d * 4.0f)));
    return c;
}

/* Cumulus: a few cloud clusters (soft ellipses) whose edges are eroded by
 * billowy noise into cauliflower puffs, with flatter bottoms. A thin layer
 * of high cirrus wisps sits above. */
static const struct { float x, y, rx, ry; } CLUSTERS[] = {
    {0.12f, 0.22f, 0.15f, 0.120f}, {0.28f, 0.15f, 0.11f, 0.095f}, {0.05f, 0.40f, 0.10f, 0.070f},
    {0.43f, 0.36f, 0.085f, 0.075f}, {0.58f, 0.49f, 0.06f, 0.045f}, {0.98f, 0.42f, 0.09f, 0.070f},
    {0.30f, 0.50f, 0.07f, 0.040f}, {0.71f, 0.55f, 0.05f, 0.028f},
};
static float billow(float x, float y, int oct) {
    float s = 0, a = 0.5f, n = 0;
    for (int i = 0; i < oct; i++) { s += a * fabsf(noise(x, y)); n += a; x = x * 2.07f + 5.3f; y = y * 2.07f + 1.9f; a *= 0.52f; }
    return s / n;     /* ~[0,0.7] */
}
static float cloud_density(float x, float y) {
    float nx = x / W, ny = y / H;          /* ny relative to full height */
    float shape = 0;
    for (size_t i = 0; i < sizeof CLUSTERS / sizeof CLUSTERS[0]; i++) {
        float dx = (nx - CLUSTERS[i].x) / CLUSTERS[i].rx, dy = (ny - CLUSTERS[i].y) / CLUSTERS[i].ry;
        if (dy > 0) dy *= 2.4f;                               /* flatter base */
        shape += expf(-(dx * dx + dy * dy) * 1.6f);
    }
    float u = nx * 5.0f, v = ny * 6.0f;
    float wx = fbm(u * 0.5f + 3.1f, v * 0.5f, 3) * 0.6f;
    float puff = billow(u + wx, v + wx * 0.5f, 6);
    float d = shape * 1.45f - 0.66f + puff * 1.30f;
    /* high, thin cirrus wisps */
    float cir = fbm(nx * 2.2f + 9.0f, ny * 16.0f, 5) * smooth(0.30f, 0.05f, ny);
    d = fmaxf(d, (cir - 0.12f) * 0.9f * clampf(1 - shape * 1.5f, 0, 1));
    return d * smooth(0.66f, 0.58f, ny);
}

static void render_sky(void) {
    float lx = SUNX, ly = SUNY;
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++) {
            rgb c = sky_at(x, y);
            if (y < HORIZON * 1.02f) {
                float d = cloud_density(x, y);
                float a = smooth(0.0f, 0.22f, d);
                if (a > 0.001f) {
                    /* light: compare density a few px toward the sun */
                    float dx = lx - x, dy = ly - y, len = hypotf(dx, dy) + 1e-3f;
                    float step = W * 0.010f;
                    float d2 = cloud_density(x + dx / len * step, y + dy / len * step);
                    float d3 = cloud_density(x, y - W * 0.008f);         /* density above */
                    float lit = clampf(0.50f + (d - d2) * 3.0f + (d - d3) * 4.0f, 0, 1);
                    float thick = smooth(0.15f, 0.65f, d);
                    rgb shadow = C(128, 150, 186), mids = C(214, 226, 242), light = C(255, 255, 255);
                    rgb cc = mixc(shadow, mids, lit);
                    cc = mixc(cc, light, lit * lit * (1 - 0.35f * thick));
                    /* silver lining near the sun */
                    float sd = hypotf(x - SUNX, y - SUNY) / W;
                    cc = addc(cc, scale(C(255, 248, 220), 0.35f * expf(-sd * 6) * (1 - thick)));
                    /* thin cloud edges let sky through */
                    c = mixc(c, cc, a * (0.55f + 0.45f * thick));
                }
            }
            PX(x, y) = c;
        }
    }
}

/* hill ridge lines: y in pixels for layer L (0 far, 1 mid, 2 near) */
static float ridge(int L, float x) {
    float t = x / W, PI2 = 6.2831853f;
    switch (L) {
    case 0: return H * (0.600f + 0.025f * sinf(PI2 * t * 1.30f + 0.5f) + 0.012f * sinf(PI2 * t * 3.1f + 1.7f)
                        + 0.006f * noise(t * 9, 0.5f));
    case 1: return H * (0.655f + 0.048f * sinf(PI2 * t * 0.85f + 2.4f) + 0.016f * sinf(PI2 * t * 2.3f + 0.4f)
                        + 0.005f * noise(t * 11, 3.5f));
    default: return H * (0.765f + 0.085f * sinf(PI2 * t * 0.62f + 3.75f) + 0.018f * sinf(PI2 * t * 1.9f + 1.1f)
                         + 0.004f * noise(t * 13, 7.5f));
    }
}

static rgb grass_color(int L, float x, float y) {
    float r = ridge(L, x);
    float dy = y - r;
    float slope = (ridge(L, x + 2) - ridge(L, x - 2)) / 4.0f;            /* >0: falls to the right */
    float toward_sun = clampf((SUNX - x) / (W * 0.35f), -1, 1);
    float facing = clampf(slope * toward_sun * 6.0f, -1, 1);
    float depthscale = (L == 0 ? 0.05f : L == 1 ? 0.08f : 0.14f) * H;
    float crest = expf(-dy / (depthscale * 0.45f));
    float down = smooth(0, depthscale * 2.2f, dy);

    rgb top = C(196, 238, 70), body = C(104, 182, 30), low = C(36, 112, 16);
    rgb c = mixc(top, body, smooth(0, depthscale * 0.7f, dy));
    c = mixc(c, low, down * 0.75f);
    float light = 0.86f + 0.22f * facing + 0.20f * crest;

    /* large mottling (cloud shadows, patches) */
    float m = fbm(x / W * 5 + L * 10, y / H * 14, 5);
    light *= 0.88f + 0.30f * m;
    /* fine anisotropic blade texture; finer for farther layers */
    float f = (L == 0 ? 2.6f : L == 1 ? 1.6f : 1.0f);
    /* perspective: on the near hill, blades get bigger toward the viewer */
    float near = L == 2 ? smooth(0, H * 0.28f, dy) : 0;
    f *= 1.0f - 0.55f * near;
    float b1 = noise(x * 0.85f * f, y * 0.11f * f + L * 33);
    float b2 = noise(x * 1.9f * f + 5, y * 0.26f * f);
    float b3 = noise(x * 3.7f * f + 9, y * 0.55f * f);
    float blade = 0.5f * b1 + 0.3f * b2 + 0.2f * b3;
    light *= 0.90f + (0.26f + 0.22f * near) * blade;
    /* yellowing where the grass catches the sun */
    c = mixc(c, C(226, 244, 110), clampf(blade * 0.35f + crest * 0.25f, 0, 0.45f));
    c = scale(c, light);
    /* aerial perspective */
    float haze = L == 0 ? 0.50f : L == 1 ? 0.22f : 0.0f;
    rgb hz = C(184, 222, 236);
    return mixc(c, hz, haze * (1 - 0.4f * down));
}

static void render_hill(int L) {
    {
        for (int x = 0; x < W; x++) {
            float r = ridge(L, x);
            int y0 = (int)floorf(r);
            if (y0 < 0) y0 = 0;
            for (int y = y0; y < H; y++) {
                rgb g = grass_color(L, x, y);
                float cov = clampf(y + 1 - r, 0, 1);         /* anti-aliased ridge */
                PX(x, y) = mixc(PX(x, y), g, cov);
            }
        }
    }
}

/* ------------------------------------------------------ grass blades --- */
static void blend_px(rgb *buf, float *alpha, int x, int y, rgb c, float a) {
    if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return;
    size_t i = (size_t)y * W + x;
    buf[i] = mixc(buf[i], c, a);
    if (alpha) alpha[i] = alpha[i] + (1 - alpha[i]) * a;
}

static void blade(rgb *buf, float *alpha, float x0, float y0, float len, float lean, float w, rgb base, rgb tip, float opacity) {
    float steps = len * 2.0f;
    for (int i = 0; i <= (int)steps; i++) {
        float t = i / steps;
        float x = x0 + lean * len * t * t;          /* curves over as it rises */
        float y = y0 - len * t;
        float rad = w * (1 - t) * 0.5f + 0.25f;
        rgb c = mixc(base, tip, t);
        int xa = (int)floorf(x - rad - 1), xb = (int)ceilf(x + rad + 1);
        int ya = (int)floorf(y - rad - 1), yb = (int)ceilf(y + rad + 1);
        for (int yy = ya; yy <= yb; yy++)
            for (int xx = xa; xx <= xb; xx++) {
                float d = hypotf(xx + 0.5f - x, yy + 0.5f - y);
                float cov = clampf(rad + 0.5f - d, 0, 1);
                if (cov > 0) blend_px(buf, alpha, xx, yy, c, cov * opacity * 0.65f);
            }
    }
}

static void ridge_blades(int L, float density, float minlen, float maxlen, float width) {
    int n = (int)(W * density);
    for (int i = 0; i < n; i++) {
        float x = frand() * W;
        float r = ridge(L, x) + frand() * (maxlen * 0.6f);
        rgb base = grass_color(L, x, r + 2);
        float len = mixf(minlen, maxlen, frand() * frand());
        float lean = (frand() - 0.45f) * 0.55f;
        rgb tip = mixc(scale(base, 1.18f), C(236, 255, 150), 0.25f + 0.3f * frand());
        if (L == 0) tip = mixc(tip, C(184, 222, 236), 0.4f);
        blade(img, NULL, x, r, len, lean, width * (0.7f + 0.6f * frand()), scale(base, 0.92f), tip, 1.0f);
    }
}

/* ------------------------------------------- separable box blur helpers -- */
static void box_blur(rgb *b, int w, int h, int r, int passes) {
    rgb *tmp = malloc(sizeof(rgb) * (size_t)(w > h ? w : h));
    for (int p = 0; p < passes; p++) {
        for (int y = 0; y < h; y++) {
            rgb *row = b + (size_t)y * w; rgb acc = {0, 0, 0}; int cnt = 0;
            for (int x = -r; x <= r; x++) if (x >= 0 && x < w) { acc = addc(acc, row[x]); cnt++; }
            for (int x = 0; x < w; x++) {
                tmp[x] = scale(acc, 1.0f / cnt);
                int xo = x - r, xi = x + r + 1;
                if (xo >= 0) { acc.r -= row[xo].r; acc.g -= row[xo].g; acc.b -= row[xo].b; cnt--; }
                if (xi < w) { acc = addc(acc, row[xi]); cnt++; }
            }
            memcpy(row, tmp, sizeof(rgb) * w);
        }
        for (int x = 0; x < w; x++) {
            rgb acc = {0, 0, 0}; int cnt = 0;
            for (int y = -r; y <= r; y++) if (y >= 0 && y < h) { acc = addc(acc, b[(size_t)y * w + x]); cnt++; }
            for (int y = 0; y < h; y++) {
                tmp[y] = scale(acc, 1.0f / cnt);
                int yo = y - r, yi = y + r + 1;
                if (yo >= 0) { rgb o = b[(size_t)yo * w + x]; acc.r -= o.r; acc.g -= o.g; acc.b -= o.b; cnt--; }
                if (yi < h) { acc = addc(acc, b[(size_t)yi * w + x]); cnt++; }
            }
            for (int y = 0; y < h; y++) b[(size_t)y * w + x] = tmp[y];
        }
    }
    free(tmp);
}

/* bloom: bright pass at quarter size, blurred, screened back */
static void bloom(float thresh, float amount) {
    int w = W / 4, h = H / 4;
    rgb *s = calloc((size_t)w * h, sizeof(rgb));
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            rgb a = {0, 0, 0};
            for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) a = addc(a, PX(x * 4 + i, y * 4 + j));
            a = scale(a, 1 / 16.f);
            float l = 0.3f * a.r + 0.6f * a.g + 0.1f * a.b;
            float k = smooth(thresh, 1.0f, l);
            s[(size_t)y * w + x] = scale(a, k);
        }
    box_blur(s, w, h, W / 160, 3);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float fx = x / 4.0f - 0.5f, fy = y / 4.0f - 0.5f;
            int x0 = (int)clampf(floorf(fx), 0, w - 2), y0 = (int)clampf(floorf(fy), 0, h - 2);
            float tx = clampf(fx - x0, 0, 1), ty = clampf(fy - y0, 0, 1);
            rgb a = mixc(mixc(s[y0 * w + x0], s[y0 * w + x0 + 1], tx), mixc(s[(y0 + 1) * w + x0], s[(y0 + 1) * w + x0 + 1], tx), ty);
            PX(x, y) = screen(PX(x, y), scale(a, amount));
        }
    free(s);
}

/* ------------------------------------------------------- sun + flare --- */
static void sun_and_flare(void) {
    float cx = W * 0.5f, cy = H * 0.5f;
    float dx = cx - SUNX, dy = cy - SUNY;
    struct { float t, r, i; rgb c; int ring; } ghosts[] = {
        {0.22f, 0.020f, 0.16f, {0.75f, 1.0f, 0.75f}, 0}, {0.42f, 0.045f, 0.07f, {0.55f, 0.85f, 1.0f}, 0},
        {0.58f, 0.012f, 0.20f, {1.0f, 0.85f, 0.55f}, 0}, {0.80f, 0.075f, 0.05f, {0.60f, 0.95f, 0.85f}, 1},
        {1.15f, 0.030f, 0.10f, {0.85f, 0.70f, 1.0f}, 0}, {1.42f, 0.110f, 0.035f, {0.55f, 0.80f, 1.0f}, 1},
        {1.62f, 0.018f, 0.12f, {1.0f, 0.95f, 0.70f}, 0},
    };
    int ng = sizeof ghosts / sizeof ghosts[0];
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float d = hypotf(x - SUNX, y - SUNY) / W;
            float ang = atan2f(y - SUNY, x - SUNX);
            rgb add = {0, 0, 0};
            /* core + halo */
            float core = expf(-d * d / (0.0009f)) * 1.2f + expf(-d * 14) * 0.45f + expf(-d * 4) * 0.10f;
            add = addc(add, scale(C(255, 252, 235), core));
            /* glare rays */
            float rays = powf(0.5f + 0.5f * noise(ang * 9.0f + 40, 3.3f), 7) + 0.6f * powf(0.5f + 0.5f * noise(ang * 23.0f, 9.1f), 9);
            add = addc(add, scale(C(255, 250, 230), rays * expf(-d * 7) * 0.55f));
            /* rainbow halo ring */
            float rr = fabsf(d - 0.16f);
            if (rr < 0.02f) {
                float h = (d - 0.14f) / 0.04f;
                rgb rb = {clampf(1.5f - fabsf(h * 3 - 0.5f) * 1.5f, 0, 1), clampf(1.5f - fabsf(h * 3 - 1.5f) * 1.5f, 0, 1),
                          clampf(1.5f - fabsf(h * 3 - 2.5f) * 1.5f, 0, 1)};
                add = addc(add, scale(rb, 0.05f * (1 - rr / 0.02f)));
            }
            /* ghosts along the line through the image centre */
            for (int g = 0; g < ng; g++) {
                float gx = SUNX + dx * ghosts[g].t, gy = SUNY + dy * ghosts[g].t;
                float gd = hypotf(x - gx, y - gy) / W, R = ghosts[g].r;
                float a;
                if (ghosts[g].ring) a = expf(-powf((gd - R) / (R * 0.10f), 2)) + 0.25f * smooth(R, R * 0.9f, gd);
                else a = smooth(R, R * 0.75f, gd) * (0.6f + 0.4f * gd / R);
                add = addc(add, scale(ghosts[g].c, a * ghosts[g].i));
            }
            PX(x, y) = screen(PX(x, y), add);
        }
}

/* ---------------------------------------------------- bubbles + bokeh --- */
static rgb hsv(float h, float s, float v) {
    h = h - floorf(h); float i = floorf(h * 6), f = h * 6 - i;
    float p = v * (1 - s), q = v * (1 - f * s), t = v * (1 - (1 - f) * s);
    switch ((int)i % 6) {
    case 0: return (rgb){v, t, p}; case 1: return (rgb){q, v, p}; case 2: return (rgb){p, v, t};
    case 3: return (rgb){p, q, v}; case 4: return (rgb){t, p, v}; default: return (rgb){v, p, q};
    }
}

static void bubble(const rgb *src, float bx, float by, float R) {
    int x0 = (int)(bx - R - 2), x1 = (int)(bx + R + 2), y0 = (int)(by - R - 2), y1 = (int)(by + R + 2);
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float ex = x + 0.5f - bx, ey = y + 0.5f - by, dist = hypotf(ex, ey), n = dist / R;
            float cov = clampf(R - dist + 0.5f, 0, 1);
            if (cov <= 0) continue;
            float ang = atan2f(ey, ex);
            /* refraction: sample the scene pulled toward the centre, slightly magnified */
            float k = 0.22f * n * n;
            int sx = (int)clampf(bx + ex * (1 - k), 0, W - 1), sy = (int)clampf(by + ey * (1 - k), 0, H - 1);
            rgb c = src[(size_t)sy * W + sx];
            c = mixc(c, C(225, 245, 255), 0.06f);
            /* thin-film iridescence, strongest at the rim */
            float film = 0.10f + 0.28f * smooth(0.55f, 1.0f, n);
            rgb ir = hsv(n * 1.6f + ang * 0.12f + 0.55f + 0.08f * noise(ang * 3, n * 4), 0.55f, 1.0f);
            c = mixc(c, screen(c, ir), film);
            /* rim line */
            c = mixc(c, C(255, 255, 255), 0.55f * smooth(0.93f, 0.99f, n) * smooth(1.02f, 0.99f, n));
            /* window reflection, upper left */
            float rx = (ex / R + 0.42f), ry = (ey / R + 0.42f);
            float cr = cosf(-0.7f), sr = sinf(-0.7f);
            float qx = rx * cr - ry * sr, qy = rx * sr + ry * cr;
            float win = smooth(1.0f, 0.55f, hypotf(qx / 0.34f, qy / 0.17f));
            c = screen(c, scale(C(255, 255, 255), 0.85f * win));
            /* small secondary highlight, lower right along the rim */
            float da = fabsf(remainderf(ang - 0.75f, 6.2831853f));
            float crescent = smooth(0.45f, 0.0f, da) * smooth(0.78f, 0.9f, n) * smooth(1.0f, 0.95f, n);
            c = screen(c, scale(C(220, 250, 255), 0.45f * crescent));
            PX(x, y) = mixc(PX(x, y), c, cov);
        }
}

static void bokeh(float bx, float by, float R, rgb tint, float strength) {
    int x0 = (int)(bx - R - 3), x1 = (int)(bx + R + 3), y0 = (int)(by - R - 3), y1 = (int)(by + R + 3);
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float n = hypotf(x + 0.5f - bx, y + 0.5f - by) / R;
            float edge = smooth(1.0f, 0.97f - 3.0f / R, n);
            float a = edge * (0.55f + 0.45f * smooth(0.6f, 0.97f, n));
            PX(x, y) = screen(PX(x, y), scale(tint, a * strength));
        }
}

/* --------------------------------------------- foreground soft blades --- */
static void foreground_grass(void) {
    rgb *layer = calloc((size_t)W * H, sizeof(rgb));
    float *alpha = calloc((size_t)W * H, sizeof(float));
    int n = W / 6;
    for (int i = 0; i < n; i++) {
        /* only the bottom corners, leaving the centre (and taskbar area) calm */
        float x = frand() < 0.5f ? frand() * W * 0.22f : W - frand() * W * 0.20f;
        float len = H * (0.06f + 0.14f * frand() * frand());
        rgb base = C(30 + 20 * frand(), 92 + 30 * frand(), 14);
        rgb tip = mixc(C(150, 220, 60), C(226, 250, 140), frand());
        blade(layer, alpha, x, H + 4, len, (frand() - 0.5f) * 0.7f, W * 0.0035f * (0.6f + frand()), base, tip, 1.0f);
    }
    /* depth of field: blur the layer and its alpha together */
    rgb *a3 = malloc(sizeof(rgb) * (size_t)W * H);
    for (size_t i = 0; i < (size_t)W * H; i++) { a3[i].r = a3[i].g = a3[i].b = alpha[i]; layer[i] = scale(layer[i], 1.0f); }
    int r = W / 400 + 1;
    box_blur(layer, W, H, r, 3); box_blur(a3, W, H, r, 3);
    for (size_t i = 0; i < (size_t)W * H; i++) {
        float a = clampf(a3[i].r, 0, 1);
        if (a > 0.002f) img[i] = mixc(img[i], scale(layer[i], 1.0f / (a > 0.05f ? a : 0.05f) * (a > 0.05f ? 1 : a / 0.05f)), a * 0.9f);
    }
    free(layer); free(alpha); free(a3);
}

/* -------------------------------------------------------------- finish --- */
static void finish(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            rgb c = PX(x, y);
            /* gentle S-curve and saturation boost: the glossy stock-photo grade */
            float l = 0.3f * c.r + 0.59f * c.g + 0.11f * c.b;
            c = mixc((rgb){l, l, l}, c, 1.12f);
            c.r = clampf(c.r, 0, 1); c.g = clampf(c.g, 0, 1); c.b = clampf(c.b, 0, 1);
            c.r = c.r + 0.08f * sinf(6.2831853f * c.r) * -0.25f;
            c.g = c.g + 0.08f * sinf(6.2831853f * c.g) * -0.25f;
            c.b = c.b + 0.08f * sinf(6.2831853f * c.b) * -0.25f;
            /* vignette */
            float vx = (x - W * 0.5f) / (W * 0.5f), vy = (y - H * 0.5f) / (H * 0.5f);
            float v = 1 - 0.16f * powf(clampf((vx * vx + vy * vy) / 2, 0, 1), 1.4f);
            c = scale(c, v);
            /* film grain */
            float g = (frand() + frand() + frand() - 1.5f) * 0.012f;
            c.r += g; c.g += g; c.b += g;
            PX(x, y) = c;
        }
}

static void write_ppm(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); exit(1); }
    fprintf(f, "P6\n%d %d\n255\n", W, H);
    unsigned char *row = malloc((size_t)W * 3);
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++) {
            rgb c = PX(x, y);
            row[x * 3 + 0] = (unsigned char)lrintf(clampf(c.r, 0, 1) * 255);
            row[x * 3 + 1] = (unsigned char)lrintf(clampf(c.g, 0, 1) * 255);
            row[x * 3 + 2] = (unsigned char)lrintf(clampf(c.b, 0, 1) * 255);
        }
        fwrite(row, 1, (size_t)W * 3, f);
    }
    free(row); fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s W H SEED out.ppm\n", argv[0]); return 2; }
    W = atoi(argv[1]); H = atoi(argv[2]);
    uint32_t seed = (uint32_t)atoi(argv[3]);
    img = calloc((size_t)W * H, sizeof(rgb));
    noise_seed(seed);
    HORIZON = H * 0.66f; SUNX = W * 0.80f; SUNY = H * 0.11f;

    render_sky();
    /* back to front, each hill's ridge blades before the next hill covers them */
    rng_state = seed * 7919u + 3;
    render_hill(0); ridge_blades(0, 1.2f, H * 0.002f, H * 0.006f, H * 0.0012f);
    render_hill(1); ridge_blades(1, 1.6f, H * 0.003f, H * 0.011f, H * 0.0016f);
    render_hill(2); ridge_blades(2, 2.4f, H * 0.005f, H * 0.020f, H * 0.0024f);
    bloom(0.80f, 0.55f);
    sun_and_flare();

    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    float s = W / 1920.0f;
    bokeh(W * 0.16f, H * 0.17f, 120 * s, C(255, 255, 255), 0.10f);
    bokeh(W * 0.93f, H * 0.33f, 70 * s, C(210, 245, 255), 0.12f);
    bokeh(W * 0.36f, H * 0.42f, 46 * s, C(230, 255, 220), 0.10f);
    bokeh(W * 0.55f, H * 0.08f, 34 * s, C(255, 255, 255), 0.10f);
    struct { float x, y, r; } bub[] = {
        {0.760f, 0.270f, 96}, {0.835f, 0.455f, 44}, {0.125f, 0.660f, 74}, {0.215f, 0.585f, 30},
        {0.505f, 0.470f, 22}, {0.640f, 0.700f, 38}, {0.395f, 0.250f, 18}, {0.060f, 0.350f, 24},
        {0.930f, 0.640f, 28}, {0.300f, 0.760f, 16},
    };
    for (size_t i = 0; i < sizeof bub / sizeof bub[0]; i++) bubble(snap, bub[i].x * W, bub[i].y * H, bub[i].r * s);
    free(snap);

    rng_state = seed * 104729u + 11;
    foreground_grass();
    rng_state = seed * 31u + 7;
    finish();
    write_ppm(argv[4]);
    return 0;
}
