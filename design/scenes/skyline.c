/*
 * ReviveAero wallpaper "Garden Skyline": a sunny cumulus sky over a green
 * field, with a far city of glass-and-white towers wrapped in hanging
 * gardens, a sky bridge, rooftop trees, solar crowns and wind turbines.
 * Fully procedural; no photographs, and no real buildings or skylines.
 * Build: see tools/wallpapers/render.sh.
 */
#include "wp.h"

static const cluster SKY_CLOUDS[] = {
    {0.08f, 0.20f, 0.13f, 0.10f}, {0.30f, 0.10f, 0.10f, 0.075f}, {0.56f, 0.15f, 0.15f, 0.10f},
    {0.86f, 0.22f, 0.12f, 0.095f}, {0.70f, 0.36f, 0.07f, 0.045f}, {0.18f, 0.40f, 0.08f, 0.05f},
    {0.45f, 0.44f, 0.06f, 0.035f}, {0.98f, 0.46f, 0.06f, 0.04f},
};

/* ------------------------------------------------------------ the field --- */
static float ridge(int L, float x) {
    float t = x / W, PI2 = 6.2831853f;
    switch (L) {
    case 0: return H * (0.640f + 0.010f * sinf(PI2 * t * 1.7f + 0.3f) + 0.006f * noise(t * 9, 0.5f));
    case 1: return H * (0.700f + 0.026f * sinf(PI2 * t * 0.9f + 2.0f) + 0.010f * sinf(PI2 * t * 2.6f + 0.4f)
                        + 0.004f * noise(t * 11, 3.5f));
    default: return H * (0.800f + 0.060f * sinf(PI2 * t * 0.55f + 4.1f) + 0.014f * sinf(PI2 * t * 1.9f + 1.1f)
                         + 0.004f * noise(t * 13, 7.5f));
    }
}

static rgb grass_color(int L, float x, float y) {
    float dy = y - ridge(L, x);
    float slope = (ridge(L, x + 2) - ridge(L, x - 2)) / 4.0f;
    float toward_sun = clampf((SUNX - x) / (W * 0.35f), -1, 1);
    float facing = clampf(slope * toward_sun * 6.0f, -1, 1);
    float depthscale = (L == 0 ? 0.04f : L == 1 ? 0.07f : 0.14f) * H;
    float crest = expf(-dy / (depthscale * 0.45f));
    float down = smooth(0, depthscale * 2.2f, dy);
    rgb c = mixc(C(196, 238, 70), C(104, 182, 30), smooth(0, depthscale * 0.7f, dy));
    c = mixc(c, C(40, 118, 18), down * 0.7f);
    float light = 0.88f + 0.20f * facing + 0.18f * crest;
    light *= 0.88f + 0.30f * fbm(x / W * 5 + L * 10, y / H * 14, 5);
    float f = (L == 0 ? 2.6f : L == 1 ? 1.6f : 1.0f);
    float near = L == 2 ? smooth(0, H * 0.25f, dy) : 0;
    f *= 1.0f - 0.55f * near;
    float blade = 0.5f * noise(x * 0.85f * f, y * 0.11f * f + L * 33) + 0.3f * noise(x * 1.9f * f + 5, y * 0.26f * f)
                + 0.2f * noise(x * 3.7f * f + 9, y * 0.55f * f);
    light *= 0.90f + (0.26f + 0.22f * near) * blade;
    c = mixc(c, C(226, 244, 110), clampf(blade * 0.35f + crest * 0.25f, 0, 0.45f));
    c = scale(c, light);
    float haze = L == 0 ? 0.42f : L == 1 ? 0.16f : 0.0f;
    return mixc(c, C(186, 224, 238), haze * (1 - 0.4f * down));
}

static void render_hill(int L) {
    for (int x = 0; x < W; x++) {
        float r = ridge(L, x);
        int y0 = (int)floorf(r); if (y0 < 0) y0 = 0;
        for (int y = y0; y < H; y++) PX(x, y) = mixc(PX(x, y), grass_color(L, x, y), clampf(y + 1 - r, 0, 1));
    }
}

static void ridge_blades(int L, float density, float minlen, float maxlen, float width) {
    int n = (int)(W * density);
    for (int i = 0; i < n; i++) {
        float x = frand() * W, r = ridge(L, x) + frand() * (maxlen * 0.6f);
        rgb base = grass_color(L, x, r + 2);
        float len = mixf(minlen, maxlen, frand() * frand());
        rgb tip = mixc(scale(base, 1.18f), C(236, 255, 150), 0.25f + 0.3f * frand());
        if (L == 0) tip = mixc(tip, C(186, 224, 238), 0.4f);
        blade(img, NULL, x, r, len, (frand() - 0.45f) * 0.55f, width * (0.7f + 0.6f * frand()), scale(base, 0.92f), tip, 1.0f);
    }
}

/* ----------------------------------------------------------- the towers --- */
enum { SLENDER, CAPSULE, BULGE };
typedef struct {
    float cx, top, base, w;      /* centre x, top y, base y, max half-width (px) */
    int shape;
    float haze;                  /* 0 near .. 1 lost in the haze */
    float gardens;               /* share of floors with planted terraces */
    int crown;                   /* 0 none, 1 rooftop trees, 2 wind turbine, 3 solar crown */
    float phase;
} tower;

static rgb HAZE;

static float tower_hw(const tower *T, float y) {
    float yn = (y - T->top) / (T->base - T->top);
    if (yn < 0 || yn > 1.05f) return 0;
    float hw;
    switch (T->shape) {
    case SLENDER: hw = T->w * (0.62f + 0.38f * yn) * (1 + 0.05f * sinf(yn * 9 + T->phase)); break;
    case CAPSULE: hw = T->w; break;
    default:      hw = T->w * (0.70f + 0.30f * sinf(3.14159f * fminf(1, yn * 0.9f + 0.2f))); break;
    }
    /* rounded top */
    float rt = (T->shape == CAPSULE ? hw : hw * 1.6f) / (T->base - T->top);
    if (yn < rt) { float q = 1 - yn / rt; hw *= sqrtf(fmaxf(0, 1 - q * q)); }
    return hw;
}

/* glossy foliage blob, lit from the upper left */
static void foliage(float fx, float fy, float r, float haze) {
    for (int y = (int)(fy - r - 1); y <= (int)(fy + r + 1); y++)
        for (int x = (int)(fx - r - 1); x <= (int)(fx + r + 1); x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float dx = (x - fx) / r, dy = (y - fy) / r;
            float n = noise(x * 0.35f, y * 0.35f) * 0.22f + noise(x * 0.9f + 7, y * 0.9f) * 0.10f;
            float d = sqrtf(dx * dx + dy * dy * 1.25f) - (1 + n);
            float a = clampf(-d * r * 0.8f, 0, 1);
            if (a <= 0) continue;
            float lit = clampf(0.55f - 0.45f * dx - 0.55f * dy + n * 1.5f, 0, 1);
            rgb c = mixc(C(30, 105, 30), C(140, 210, 60), lit);
            c = mixc(c, C(210, 245, 120), smooth(0.75f, 1.0f, lit) * 0.6f);
            PX(x, y) = mixc(PX(x, y), mixc(c, HAZE, haze), a);
        }
}

static void draw_tower(const tower *T) {
    float floor_h = fmaxf(3.0f, (T->base - T->top) / 46.0f);
    int y0 = (int)fmaxf(0, T->top), y1 = (int)fminf(H - 1, T->base);
    for (int y = y0; y <= y1; y++) {
        float hw = tower_hw(T, y + 0.5f);
        if (hw <= 0.3f) continue;
        float yn = (y - T->top) / (T->base - T->top);
        for (int x = (int)(T->cx - hw - 1); x <= (int)(T->cx + hw + 1); x++) {
            if (x < 0 || x >= W) continue;
            float xn = (x + 0.5f - T->cx) / hw;
            float a = clampf((1 - fabsf(xn)) * hw + 0.5f, 0, 1);
            if (a <= 0) continue;
            /* glass: reflects the sky, deeper toward the base and the shaded side */
            rgb sky = mixc(C(130, 200, 244), C(26, 104, 178), smooth(0, 1, yn));
            rgb glass = mixc(sky, C(12, 72, 138), 0.30f + 0.40f * smooth(-0.6f, 1.0f, xn));
            float fres = powf(fabsf(xn), 4);
            glass = mixc(glass, C(210, 238, 252), 0.45f * fres);
            /* reflected clouds drifting across the glass */
            float cl = smooth(0.35f, 0.75f, fbm(x / (float)W * 9 + T->phase, y / (float)H * 5, 4) * 0.5f + 0.5f);
            glass = mixc(glass, C(236, 246, 252), 0.45f * cl * (1 - yn * 0.6f));
            /* vertical highlight from the sun on the left */
            glass = screen(glass, scale(C(255, 255, 255), 0.55f * expf(-powf((xn + 0.50f) / 0.10f, 2))));
            /* mullions */
            float mx = fract((xn * hw) / fmaxf(3.0f, floor_h * 0.9f));
            glass = scale(glass, 1.0f - 0.10f * smooth(0.08f, 0.0f, fminf(mx, 1 - mx)));
            rgb c = glass;
            /* white floor slabs: lit on the sun side */
            float fl = fract((y - T->top) / floor_h);
            if (fl < 0.22f) {
                rgb slab = scale(C(244, 248, 250), 0.80f + 0.20f * (0.5f - 0.5f * xn));
                c = mixc(c, slab, smooth(0.22f, 0.12f, fl));
            }
            /* diagrid on the bulging towers */
            if (T->shape == BULGE) {
                float g1 = fract((xn * hw + (y - T->top)) / (floor_h * 6)), g2 = fract((xn * hw - (y - T->top)) / (floor_h * 6));
                float g = fminf(fminf(g1, 1 - g1), fminf(g2, 1 - g2));
                c = mixc(c, C(240, 246, 250), 0.85f * smooth(0.05f, 0.02f, g));
            }
            c = mixc(c, HAZE, T->haze);
            PX(x, y) = mixc(PX(x, y), c, a);
        }
    }
    /* planted terraces: a hedge along some floors, spilling a little past the
       edge, with the odd small tree and vines hanging down the shaded side */
    int floors = (int)((T->base - T->top) / floor_h);
    for (int f = 4; f < floors; f++) {
        uint32_t h = (uint32_t)(f * 2654435761u) ^ (uint32_t)(T->phase * 7919);
        h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
        if ((h % 1000) / 1000.0f > T->gardens) continue;
        float y = T->top + f * floor_h;
        float hw = tower_hw(T, y);
        float hh = floor_h * (0.55f + 0.35f * ((h >> 4) % 100) / 100.0f);
        for (int x = (int)(T->cx - hw * 1.05f); x <= (int)(T->cx + hw * 1.05f); x++) {
            if (x < 0 || x >= W) continue;
            float xn = (x - T->cx) / hw;
            float top = y - hh * (0.75f + 0.25f * noise(x * 0.45f + f, f * 3.1f) + 0.2f * noise(x * 1.3f, f));
            for (int py = (int)top; py <= (int)(y + 1); py++) {
                if (py < 0 || py >= H) continue;
                float a = clampf(py + 1 - top, 0, 1);
                float lit = clampf(0.65f - 0.40f * xn - 0.6f * (py - top) / (hh + 1) + 0.35f * noise(x * 0.8f, py * 0.8f), 0, 1);
                rgb c = mixc(C(28, 96, 34), C(128, 200, 58), lit);
                c = mixc(c, C(206, 240, 120), smooth(0.8f, 1.0f, lit) * 0.5f);
                PX(x, py) = mixc(PX(x, py), mixc(c, HAZE, T->haze), a);
            }
        }
        if (((h >> 9) & 3) == 0)
            foliage(T->cx + (((h >> 12) & 1) ? 0.5f : -0.5f) * hw, y - hh, floor_h * 1.1f, T->haze);
        if ((h >> 7) & 1) {
            float vx = T->cx + hw * 0.95f;
            for (int k = 0; k < 5; k++) {
                float len = floor_h * (1.2f + 2.8f * frand());
                blade(img, NULL, vx - k * floor_h * 0.30f, y + len, len, 0.0f, floor_h * 0.22f,
                      mixc(C(36, 110, 40), HAZE, T->haze), mixc(C(96, 176, 54), HAZE, T->haze), 0.9f);
            }
        }
    }
    /* crowns */
    float tw = tower_hw(T, T->top + (T->base - T->top) * 0.06f);
    if (T->crown == 1) {
        for (int k = 0; k < 5; k++)
            foliage(T->cx + (k - 2) * tw * 0.35f, T->top + floor_h * 0.6f - (k % 2) * floor_h * 0.6f, floor_h * 1.6f, T->haze);
    } else if (T->crown == 2) {   /* wind turbine on a slim mast */
        float mx = T->cx, my = T->top - floor_h * 8;
        for (int y = (int)my; y < (int)T->top + 2; y++)
            for (int x = (int)(mx - 1); x <= (int)(mx + 1); x++)
                if (x >= 0 && x < W && y >= 0) PX(x, y) = mixc(PX(x, y), mixc(C(240, 244, 246), HAZE, T->haze), 0.9f);
        for (int b = 0; b < 3; b++) {
            float ang = T->phase + b * 2.0944f;
            float bl = floor_h * 6.5f;
            for (float t = 0; t < 1; t += 0.5f / bl) {
                float bx = mx + cosf(ang) * bl * t, by = my + sinf(ang) * bl * t;
                float wdt = 1.2f + 1.4f * (1 - t) * (t > 0.08f);
                for (int y = (int)(by - wdt); y <= (int)(by + wdt); y++)
                    for (int x = (int)(bx - wdt); x <= (int)(bx + wdt); x++) {
                        if (x < 0 || y < 0 || x >= W || y >= H) continue;
                        float d = hypotf(x + 0.5f - bx, y + 0.5f - by);
                        PX(x, y) = mixc(PX(x, y), mixc(C(250, 252, 252), HAZE, T->haze), clampf(wdt - d + 0.5f, 0, 1) * 0.9f);
                    }
            }
        }
    } else if (T->crown == 3) {   /* solar crown: tilted panels ringing the roof */
        for (int k = -3; k <= 3; k++) {
            float px = T->cx + k * tw * 0.30f, py = T->top + floor_h * 1.2f - (3 - abs(k)) * floor_h * 0.5f;
            for (int y = (int)(py - floor_h); y <= (int)(py + floor_h * 0.3f); y++)
                for (int x = (int)(px - tw * 0.14f); x <= (int)(px + tw * 0.14f); x++) {
                    if (x < 0 || y < 0 || x >= W || y >= H) continue;
                    float gx = fract((x - px) / 3.0f), gy = fract((y - py) / 3.0f);
                    rgb c = mixc(C(28, 52, 110), C(90, 150, 220), smooth(py, py - floor_h, y));
                    if (fminf(gx, gy) < 0.18f) c = mixc(c, C(200, 220, 240), 0.5f);
                    PX(x, y) = mixc(PX(x, y), mixc(c, HAZE, T->haze), 0.95f);
                }
        }
    }
}

/* a glass sky bridge with a planted top, between two towers */
static void sky_bridge(const tower *A, const tower *B, float y, float thick) {
    float xa = A->cx + tower_hw(A, y) * 0.9f, xb = B->cx - tower_hw(B, y) * 0.9f;
    float haze = (A->haze + B->haze) * 0.5f;
    for (int x = (int)xa; x <= (int)xb; x++) {
        float t = (x - xa) / (xb - xa + 1);
        float yy = y + sinf(3.14159f * t) * thick * 0.6f;      /* gentle sag */
        for (int k = 0; k < (int)thick; k++) {
            int py = (int)(yy + k);
            if (py < 0 || py >= H || x < 0 || x >= W) continue;
            float q = k / thick;
            rgb c = mixc(C(220, 240, 250), C(60, 140, 200), q);
            if (q < 0.2f || q > 0.85f) c = C(240, 246, 250);
            PX(x, py) = mixc(c, HAZE, haze);
        }
        if (((x / 7) % 3) == 0) foliage(x, yy - thick * 0.1f, thick * 0.45f, haze);
    }
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    CLUSTERS = SKY_CLOUDS; NCLUSTERS = sizeof SKY_CLOUDS / sizeof SKY_CLOUDS[0];
    HORIZON = H * 0.64f; SUNX = W * 0.17f; SUNY = H * 0.12f;
    HAZE = C(186, 224, 240);
    render_sky();

    float s = W / 1920.0f, gy = H * 0.66f;
    rng_state = seed * 2654435761u + 5;
    /* far row first (hazier, smaller), then the nearer towers */
    tower far[] = {
        {0.36f * W, 0.36f * H, gy, 24 * s, SLENDER, 0.58f, 0.20f, 0, 1.0f},
        {0.41f * W, 0.43f * H, gy, 34 * s, CAPSULE, 0.58f, 0.22f, 1, 2.0f},
        {0.50f * W, 0.30f * H, gy, 28 * s, SLENDER, 0.56f, 0.20f, 2, 9.0f},
        {0.60f * W, 0.40f * H, gy, 44 * s, CAPSULE, 0.55f, 0.22f, 3, 4.0f},
        {0.77f * W, 0.33f * H, gy, 30 * s, SLENDER, 0.56f, 0.20f, 0, 10.0f},
        {0.92f * W, 0.37f * H, gy, 32 * s, SLENDER, 0.56f, 0.20f, 2, 3.0f},
        {0.98f * W, 0.45f * H, gy, 40 * s, CAPSULE, 0.58f, 0.22f, 1, 11.0f},
    };
    tower nearT[] = {
        {0.46f * W, 0.27f * H, gy, 48 * s, BULGE,   0.26f, 0.30f, 1, 8.0f},
        {0.555f * W, 0.11f * H, gy, 58 * s, SLENDER, 0.20f, 0.32f, 2, 5.0f},
        {0.69f * W, 0.17f * H, gy, 82 * s, BULGE,   0.18f, 0.30f, 1, 6.0f},
        {0.83f * W, 0.26f * H, gy, 52 * s, CAPSULE, 0.22f, 0.34f, 3, 7.0f},
    };
    for (size_t i = 0; i < sizeof far / sizeof far[0]; i++) draw_tower(&far[i]);
    for (size_t i = 0; i < sizeof nearT / sizeof nearT[0]; i++) draw_tower(&nearT[i]);
    sky_bridge(&nearT[2], &nearT[3], H * 0.40f, 9 * s);
    /* low-rise: rounded white terraces with green roofs around the tower feet */
    for (int i = 0; i < 9; i++) {
        float bx = W * (0.36f + 0.60f * i / 8.0f + 0.02f * (frand() - 0.5f));
        float bw = W * (0.030f + 0.020f * frand()), bh = H * (0.030f + 0.030f * frand());
        float top = gy - bh;
        for (int y = (int)top; y < (int)gy + 2; y++)
            for (int x = (int)(bx - bw); x <= (int)(bx + bw); x++) {
                if (x < 0 || x >= W || y < 0 || y >= H) continue;
                float xn = (x - bx) / bw, yn = (y - top) / bh;
                float r = 0.35f;                                         /* rounded corners */
                float cx2 = fmaxf(fabsf(xn) - (1 - r), 0) / r, cy2 = fmaxf(r - yn, 0) / r;
                if (cx2 * cx2 + cy2 * cy2 > 1) continue;
                float band = fract(yn * 3.0f);
                rgb c = band < 0.35f ? scale(C(246, 249, 250), 0.86f + 0.14f * (0.5f - 0.5f * xn))
                                     : mixc(C(120, 196, 240), C(30, 110, 180), 0.4f + 0.4f * xn);
                PX(x, y) = mixc(c, HAZE, 0.30f);
            }
        for (int k = -2; k <= 2; k++) foliage(bx + k * bw * 0.38f, top - bh * 0.05f, bh * 0.22f, 0.30f);
    }

    /* the field: back to front */
    rng_state = seed * 7919u + 3;
    render_hill(0); ridge_blades(0, 1.2f, H * 0.002f, H * 0.006f, H * 0.0012f);
    /* round trees along the far field edge */
    for (int i = 0; i < 26; i++) {
        float x = W * (0.30f + 0.70f * frand());
        float r = H * (0.010f + 0.010f * frand());
        HAZE = C(186, 224, 240);
        foliage(x, ridge(0, x) - r * 0.6f, r, 0.30f);
    }
    render_hill(1); ridge_blades(1, 1.6f, H * 0.003f, H * 0.011f, H * 0.0016f);
    render_hill(2); ridge_blades(2, 2.4f, H * 0.005f, H * 0.020f, H * 0.0024f);
    bloom(0.80f, 0.50f);
    sun_and_flare();

    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    bokeh(W * 0.08f, H * 0.30f, 90 * s, C(255, 255, 255), 0.10f);
    bokeh(W * 0.30f, H * 0.46f, 40 * s, C(230, 255, 220), 0.10f);
    struct { float x, y, r; } bub[] = {
        {0.240f, 0.300f, 70}, {0.300f, 0.520f, 30}, {0.120f, 0.620f, 48}, {0.900f, 0.600f, 26}, {0.620f, 0.760f, 18},
    };
    for (size_t i = 0; i < sizeof bub / sizeof bub[0]; i++) bubble(snap, bub[i].x * W, bub[i].y * H, bub[i].r * s);
    free(snap);
    rng_state = seed * 31u + 7;
    finish();
    write_ppm(argv[4]);
    return 0;
}
