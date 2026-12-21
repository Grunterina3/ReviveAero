/*
 * ReviveAero wallpaper "Morning Hills": cumulus sky, sun with lens flare,
 * rolling grass hills with blades along the ridges, soap bubbles, bokeh.
 * Fully procedural; no photographs. Build: see render.sh.
 */
#include "wp.h"

static const cluster HILLS_CLOUDS[] = {
    {0.12f, 0.22f, 0.15f, 0.120f}, {0.28f, 0.15f, 0.11f, 0.095f}, {0.05f, 0.40f, 0.10f, 0.070f},
    {0.43f, 0.36f, 0.085f, 0.075f}, {0.58f, 0.49f, 0.06f, 0.045f}, {0.98f, 0.42f, 0.09f, 0.070f},
    {0.30f, 0.50f, 0.07f, 0.040f}, {0.71f, 0.55f, 0.05f, 0.028f},
};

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

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    CLUSTERS = HILLS_CLOUDS; NCLUSTERS = sizeof HILLS_CLOUDS / sizeof HILLS_CLOUDS[0];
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
