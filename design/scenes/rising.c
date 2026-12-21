/*
 * ReviveAero wallpaper "Rising Bubbles": sunlit shallow water with light
 * rays from the surface, a shimmering surface band, drifting specks, and
 * bubbles at several depths (sharp near ones, soft far ones).
 * Fully procedural; no photographs.
 */
#include "wp.h"

static void water(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float t = (float)y / H;
            rgb c = mixc(C(150, 236, 250), C(18, 160, 214), smooth(0.0f, 0.45f, t));
            c = mixc(c, C(6, 70, 140), smooth(0.40f, 1.0f, t));
            /* surface shimmer seen from below */
            float band = smooth(0.16f, 0.0f, t);
            float cs = caustic(x / (float)W * 14, t * 60);
            c = screen(c, scale(C(230, 255, 255), band * (0.25f + 0.6f * cs)));
            /* slow large-scale variation */
            c = scale(c, 0.93f + 0.12f * fbm(x / (float)W * 3, t * 3, 4));
            PX(x, y) = c;
        }
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 2246822519u + 3;
    HORIZON = H; SUNX = W * 0.6f; SUNY = -H;
    water();
    god_rays(0.25f, 1.10f, 0.65f);
    god_rays(0.18f, 0.35f, 0.40f);
    float s = W / 1920.0f;
    /* far bubbles: soft bokeh */
    for (int i = 0; i < 70; i++)
        bokeh_soft(frand() * W, frand() * H, s * (6 + 30 * frand()), C(200, 245, 255), 0.10f + 0.12f * frand(), 0.6f, 0);
    /* specks */
    for (int i = 0; i < W / 3; i++) {
        float x = frand() * W, y = frand() * H;
        bokeh_soft(x, y, s * (1 + 2 * frand()), C(220, 250, 255), 0.25f * frand(), 0.5f, 0);
    }
    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    /* bubble streams: irregular chains that sway as they rise */
    float streams[][3] = {{0.18f, 0.97f, 1.0f}, {0.62f, 1.02f, 0.8f}, {0.83f, 0.92f, 1.2f}, {0.30f, 0.80f, 0.7f}, {0.95f, 1.0f, 0.9f}};
    for (int k = 0; k < 5; k++) {
        float x = streams[k][0] * W, y = streams[k][1] * H, base = s * 5 * streams[k][2];
        float top = H * (0.05f + 0.25f * frand());
        while (y > top) {
            float r = base * (0.5f + 1.1f * frand() * frand()) * (1 + 1.6f * (1 - y / H));
            bubble(snap, x + sinf(y / (H * 0.09f) + k * 1.7f) * W * 0.02f + (frand() - 0.5f) * s * 8, y, r);
            y -= r * 2.2f + s * (6 + 40 * frand() * frand());
        }
    }
    /* loose mid-depth bubbles */
    for (int i = 0; i < 28; i++)
        bubble(snap, frand() * W, H * (0.08f + 0.85f * frand()), s * (6 + 22 * frand() * frand()));
    /* hero bubbles */
    struct { float x, y, r; } hero[] = {{0.40f, 0.40f, 110}, {0.50f, 0.62f, 52}, {0.30f, 0.66f, 36}, {0.72f, 0.30f, 64},
                                        {0.08f, 0.35f, 44}, {0.93f, 0.55f, 40}, {0.55f, 0.18f, 26}};
    for (size_t i = 0; i < sizeof hero / sizeof hero[0]; i++) bubble(snap, hero[i].x * W, hero[i].y * H, hero[i].r * s);
    free(snap);
    bloom(0.80f, 0.5f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
