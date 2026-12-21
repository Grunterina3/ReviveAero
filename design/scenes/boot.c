/*
 * ReviveAero boot scene "Deep Water": a calm, dark aqua backdrop for the
 * GRUB menu and the Plymouth splash. Light filters down from the surface,
 * a soft glow waits at the centre for the orb, and a few out-of-focus
 * bubbles drift. Dark on purpose: no white flash at power-on.
 * Fully procedural; no photographs.
 */
#include "wp.h"

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 2246822519u + 77;
    HORIZON = H; SUNX = -W; SUNY = -H;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float t = (float)y / H, u = (float)x / W;
            rgb c = mixc(C(14, 92, 150), C(4, 44, 86), smooth(0.0f, 0.55f, t));
            c = mixc(c, C(2, 20, 44), smooth(0.5f, 1.0f, t));
            /* surface shimmer at the very top */
            c = screen(c, scale(C(150, 230, 255), smooth(0.10f, 0.0f, t) * (0.10f + 0.30f * caustic(u * 12, t * 60))));
            /* centre glow where the orb sits */
            float d = hypotf((u - 0.5f) * 1.6f, t - 0.42f);
            c = screen(c, scale(C(60, 200, 245), 0.40f * expf(-d * d / 0.035f)));
            c = scale(c, 0.95f + 0.08f * fbm(u * 3, t * 3, 4));
            PX(x, y) = c;
        }
    god_rays(0.22f, 0.45f, 0.45f);
    float s = W / 1920.0f;
    for (int i = 0; i < 36; i++) {
        float x = frand() * W, y = frand() * H;
        if (fabsf(x - W * 0.5f) < W * 0.2f && fabsf(y - H * 0.42f) < H * 0.25f) continue;  /* keep the centre clear */
        bokeh_soft(x, y, s * (6 + 34 * frand()), C(170, 235, 255), 0.05f + 0.10f * frand(), 0.55f, 0);
    }
    bloom(0.7f, 0.35f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
