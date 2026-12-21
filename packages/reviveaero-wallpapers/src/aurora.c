/*
 * ReviveAero wallpaper "Aurora": green and cyan aurora curtains over snowy
 * hills, a starry sky, and a still lake reflecting it all.
 * Fully procedural; no photographs.
 */
#include "wp.h"

static float SHORE;

static float curtain_y(int k, float x) {
    float t = x / W;
    if (k == 0) return H * (0.30f + 0.10f * sinf(6.2831853f * t * 0.9f + 0.4f) + 0.03f * noise(t * 6, 1.3f));
    return H * (0.14f + 0.08f * sinf(6.2831853f * t * 1.2f + 2.1f) + 0.06f * t + 0.03f * noise(t * 7, 5.1f));
}

static rgb sky(float x, float y) {
    float t = clampf(y / SHORE, 0, 1);
    rgb c = mixc(C(4, 10, 30), C(12, 46, 78), smooth(0.1f, 1.0f, t));
    c = mixc(c, C(40, 120, 120), smooth(0.70f, 1.0f, t) * 0.75f);
    /* aurora curtains: bright lower edge, rays fading upward */
    for (int k = 0; k < 2; k++) {
        float cy = curtain_y(k, x);
        float d = cy - y;                                    /* >0 above the edge */
        float rays = 0.45f + 0.55f * powf(0.5f + 0.5f * noise(x / W * 90 + k * 50, y / H * 1.5f), 2);
        float fold = 0.6f + 0.4f * fbm(x / W * 6 + k * 3, 0.5f, 4);
        float body = d > 0 ? expf(-d / (H * (0.16f + 0.05f * k))) : expf(d / (H * 0.010f)) * 0.8f + 0.45f * expf(d / (H * 0.16f));
        body += 0.55f * expf(-powf(d / (H * 0.011f), 2));      /* bright lower hem */
        float a = body * rays * fold * (k == 0 ? 1.0f : 0.65f);
        float hgt = clampf(d / (H * 0.22f), 0, 1);
        rgb col = mixc(C(110, 255, 170), C(60, 220, 230), smooth(0.0f, 0.5f, hgt));
        col = mixc(col, C(170, 90, 230), smooth(0.45f, 1.0f, hgt));
        c = screen(c, scale(col, a * 1.25f));
    }
    return c;
}

static float hills_base(float x) {
    float t = x / W;
    return H * (0.585f + 0.07f * sinf(6.2831853f * t * 0.7f + 2.0f) + 0.035f * sinf(6.2831853f * t * 1.9f + 0.4f));
}

static float hills_y(float x) {
    float t = x / W;
    return H * (0.585f + 0.07f * sinf(6.2831853f * t * 0.7f + 2.0f) + 0.035f * sinf(6.2831853f * t * 1.9f + 0.4f)
                + 0.02f * fbm(t * 6, 2.0f, 4));
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 374761393u + 17;
    SHORE = H * 0.70f; HORIZON = SHORE; SUNX = -W; SUNY = -H;
    for (int y = 0; y < SHORE; y++)
        for (int x = 0; x < W; x++) PX(x, y) = sky(x, y);
    /* stars */
    float s = W / 1920.0f;
    for (int i = 0; i < W * H / 450; i++) {
        float x = frand() * W, y = frand() * SHORE * 0.95f, b = powf(frand(), 6);
        bokeh_soft(x, y, s * (0.8f + 1.8f * b), C(235, 245, 255), 0.25f + 0.75f * b, 0.6f, 0);
    }
    /* snowy hills lit by the aurora */
    for (int x = 0; x < W; x++) {
        float hy = hills_y(x);
        for (int y = (int)hy; y < SHORE; y++) {
            float hb = hills_base(x);
            float d = clampf((y - hb) / (SHORE - hb + 1), 0, 1);
            float sp = W * 0.012f;
            float sl = (hills_base(x + sp) - hills_base(x - sp)) / (2 * sp);
            rgb snow = mixc(C(96, 170, 176), C(12, 30, 52), smooth(0.0f, 0.30f, d));
            snow = scale(snow, 0.85f + 0.3f * clampf(-sl * 4, -0.5f, 0.5f) + 0.12f * fbm(x / (float)W * 30, y / (float)H * 30, 4));
            PX(x, y) = mixc(PX(x, y), snow, clampf(y + 1 - hy, 0, 1));
        }
    }
    /* lake: rippled reflection, darkened, with glints */
    for (int y = (int)SHORE; y < H; y++)
        for (int x = 0; x < W; x++) {
            float d = (y - SHORE) / (H - SHORE);
            float rip = noise(x / (float)W * 6, (y - SHORE) / (float)H * 120 / (d + 0.15f)) * (4 + 30 * d) * s;
            int ry = (int)clampf(2 * SHORE - y + rip * 0.3f, 0, SHORE - 1);
            int rx = (int)clampf(x + rip, 0, W - 1);
            rgb c = scale(PX(rx, ry), 0.72f - 0.25f * d);
            c = mixc(c, C(4, 20, 40), 0.25f * d);
            float glint = powf(clampf(noise(x / (float)W * 80, (y - SHORE) / (float)H * 400 / (d + 0.2f)), 0, 1), 6);
            c = screen(c, scale(C(150, 255, 220), glint * 0.25f * (1 - d)));
            PX(x, y) = c;
        }
    bloom(0.55f, 0.55f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
