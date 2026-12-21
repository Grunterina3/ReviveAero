/*
 * ReviveAero wallpaper "Above the Clouds": a sea of sunlit cloud tops in
 * perspective under a clear sky, the sun low over the horizon with bloom,
 * an anamorphic streak and lens-flare ghosts.
 * Fully procedural; no photographs.
 */
#include "wp.h"

static float cloud_height(float u, float v) {
    float w = fbm(u * 0.4f + 2.0f, v * 0.4f, 3) * 0.8f;
    return billow(u + w, v + w * 0.6f, 6);
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 1597334677u + 1;
    HORIZON = H * 0.46f; SUNX = W * 0.66f; SUNY = H * 0.38f;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            rgb c;
            if (y < HORIZON + H * 0.02f) {
                float t = clampf(y / HORIZON, 0, 1);
                c = mixc(C(16, 86, 190), C(70, 160, 236), smooth(0, 0.6f, t));
                c = mixc(c, C(250, 238, 205), smooth(0.55f, 1.0f, t));
                float d = hypotf(x - SUNX, y - SUNY) / W;
                c = screen(c, scale(C(255, 240, 200), 0.65f * expf(-d * 3.5f)));
            } else c = C(0, 0, 0);
            if (y >= HORIZON - 2) {
                /* perspective projection of a cloud plane below the viewer */
                float dy = (y - HORIZON + 3) / (H - HORIZON);
                float z = 1.0f / (dy + 0.02f);
                float u = (x - W * 0.5f) / W * z * 1.7f, v = z * 0.75f;
                float h = cloud_height(u, v);
                float toward = clampf((SUNX - x) / (W * 0.3f), -1, 1);
                float hl = cloud_height(u + 0.04f * toward, v + 0.05f);
                float hs = smooth(0.12f, 0.50f, h);
                float lit = clampf(0.30f + (h - hl) * 7.0f + hs * 0.75f, 0, 1.2f);
                rgb valley = C(92, 124, 186), top = C(255, 250, 238);
                rgb cc = mixc(valley, top, clampf(lit, 0, 1));
                /* warm sunward glow on the tops, haze toward the horizon */
                float sd = fabsf(x - SUNX) / W;
                cc = screen(cc, scale(C(255, 220, 160), 0.45f * expf(-sd * 5) * expf(-dy * 3)));
                float haze = expf(-dy * 7.0f);
                cc = mixc(cc, C(250, 236, 210), haze * 0.85f);
                float a = smooth(HORIZON - 2, HORIZON + 3, y);
                c = mixc(c, cc, a);
            }
            PX(x, y) = c;
        }
    bloom(0.78f, 0.6f);
    sun_and_flare();
    /* anamorphic streak through the sun */
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float dy = fabsf(y - SUNY) / (H * 0.004f), dx = fabsf(x - SUNX) / W;
            float a = expf(-dy * dy) * expf(-dx * 2.2f) * 0.55f;
            PX(x, y) = screen(PX(x, y), scale(C(190, 225, 255), a));
        }
    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    float s = W / 1920.0f;
    bubble(snap, W * 0.18f, H * 0.22f, 70 * s);
    bubble(snap, W * 0.27f, H * 0.34f, 28 * s);
    bubble(snap, W * 0.88f, H * 0.18f, 40 * s);
    free(snap);
    finish();
    write_ppm(argv[4]);
    return 0;
}
