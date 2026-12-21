/*
 * ReviveAero wallpaper "Ocean Horizon": cumulus over a turquoise sea with a
 * glittering sun path, wave texture in perspective, lens flare and bubbles.
 * Fully procedural; no photographs.
 */
#include "wp.h"

static const cluster OCEAN_CLOUDS[] = {
    {0.08f, 0.40f, 0.12f, 0.060f}, {0.30f, 0.44f, 0.10f, 0.050f}, {0.55f, 0.47f, 0.08f, 0.035f},
    {0.80f, 0.42f, 0.12f, 0.060f}, {0.97f, 0.36f, 0.08f, 0.060f}, {0.42f, 0.16f, 0.12f, 0.050f},
};

static float wave_h(float u, float v) {
    return fbm(u, v * 2.2f, 5) + 0.35f * noise(u * 5.5f + 2, v * 11);
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 2654435789u + 21;
    HORIZON = H * 0.52f; SUNX = W * 0.30f; SUNY = H * 0.17f;
    CLUSTERS = OCEAN_CLOUDS; NCLUSTERS = sizeof OCEAN_CLOUDS / sizeof OCEAN_CLOUDS[0];
    render_sky();
    rgb hz = sky_at(W * 0.5f, HORIZON - 2);
    for (int y = (int)HORIZON; y < H; y++)
        for (int x = 0; x < W; x++) {
            float dy = (y - HORIZON + 1) / (H - HORIZON);
            float z = 1.0f / (dy + 0.015f);
            float u = (x - W * 0.5f) / W * z * 2.2f, v = z * 0.9f;
            float h = wave_h(u, v);
            float hx = wave_h(u + 0.02f, v), hv = wave_h(u, v + 0.02f);
            float nx = (h - hx) * 6, nv = (h - hv) * 6;
            rgb deep = C(6, 98, 140), mid = C(16, 176, 196), far = C(120, 206, 226);
            rgb c = mixc(far, mid, smooth(0.0f, 0.25f, dy));
            c = mixc(c, deep, smooth(0.25f, 1.0f, dy));
            /* sky reflection on wave faces tilted back (fresnel-ish) */
            float refl = clampf(0.35f * (1 - dy) + nv * 0.8f, 0, 0.8f);
            c = mixc(c, hz, refl * 0.6f);
            c = scale(c, 0.92f + nx * 0.25f + 0.1f * h);
            /* sun glitter: a path below the sun widening toward the viewer */
            float pathw = W * (0.03f + 0.20f * dy);
            float path = expf(-powf((x - SUNX) / pathw, 2));
            float sparkle = powf(clampf(0.5f + nv * 1.5f + 0.5f * noise(u * 9, v * 9), 0, 1), 14);
            c = screen(c, scale(C(255, 250, 230), path * (0.25f * (1 - dy) + sparkle * 1.6f)));
            /* foam on near crests */
            float foam = smooth(0.30f, 0.45f, h) * smooth(0.45f, 1.0f, dy) * 0.5f;
            c = mixc(c, C(235, 250, 252), foam * (0.5f + 0.5f * noise(u * 14, v * 14)));
            c = mixc(c, hz, expf(-dy * 40) * 0.8f);       /* horizon haze */
            PX(x, y) = c;
        }
    bloom(0.80f, 0.5f);
    sun_and_flare();
    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    float s = W / 1920.0f;
    bubble(snap, W * 0.80f, H * 0.24f, 84 * s);
    bubble(snap, W * 0.69f, H * 0.36f, 34 * s);
    bubble(snap, W * 0.88f, H * 0.44f, 22 * s);
    bubble(snap, W * 0.12f, H * 0.70f, 46 * s);
    free(snap);
    finish();
    write_ppm(argv[4]);
    return 0;
}
