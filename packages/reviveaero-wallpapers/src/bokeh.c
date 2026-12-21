/*
 * ReviveAero wallpaper "Aqua Bokeh": glossy light ribbons sweeping across a
 * deep aqua field of out-of-focus lights in cyan, lime and white.
 * Fully procedural; no photographs.
 */
#include "wp.h"

/* One glossy ribbon: centreline y(x), width w(x); bright core, crisp edges. */
static void ribbon(float y0, float amp, float freq, float phase, float width, float strength, rgb tint) {
    for (int x = 0; x < W; x++) {
        float t = (float)x / W;
        float cy = H * (y0 + amp * sinf(6.2831853f * (t * freq) + phase) + 0.03f * sinf(6.2831853f * t * 2.7f + phase * 2));
        float w = H * width * (0.35f + 0.65f * powf(sinf(3.14159f * clampf(t * 1.1f - 0.05f, 0, 1)), 0.8f));
        for (int y = (int)(cy - w - 3); y <= (int)(cy + w + 3); y++) {
            if (y < 0 || y >= H) continue;
            float d = (y + 0.5f - cy) / w;                       /* -1..1 across the band */
            float a = fabsf(d);
            if (a > 1.05f) continue;
            float body = smooth(1.0f, 0.0f, a) * 0.35f;
            float edge = expf(-powf((a - 0.96f) / 0.035f, 2)) * 0.9f;
            float gloss = d < 0 ? expf(-powf((d + 0.45f) / 0.25f, 2)) * 0.5f : 0;
            float fade = smooth(0.0f, 0.15f, t) * smooth(1.0f, 0.82f, t);
            PX(x, y) = screen(PX(x, y), scale(tint, (body + edge + gloss) * strength * fade));
        }
    }
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 3266489917u + 9;
    HORIZON = H; SUNX = -W; SUNY = -H;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float u = (float)x / W, v = (float)y / H;
            float d = hypotf((u - 0.35f) * 1.3f, v - 0.45f);
            rgb c = mixc(C(24, 160, 214), C(4, 46, 84), smooth(0.05f, 0.85f, d));
            float g = hypotf(u - 0.85f, v - 0.85f);
            c = screen(c, scale(C(120, 210, 40), 0.55f * smooth(0.55f, 0.0f, g)));
            c = scale(c, 0.94f + 0.1f * fbm(u * 3, v * 3, 4));
            PX(x, y) = c;
        }
    rgb pal[] = {C(120, 235, 255), C(200, 250, 255), C(180, 255, 120), C(255, 255, 255), C(90, 200, 255), C(230, 255, 180)};
    float s = W / 1920.0f;
    /* three depth layers: many small sharp, then medium, then few huge soft */
    for (int i = 0; i < 140; i++)
        bokeh_soft(frand() * W, frand() * H, s * (5 + 14 * frand()), pal[(int)(frand() * 6)], 0.15f + 0.35f * frand(), 0.15f, frand() < 0.3f);
    ribbon(0.62f, 0.10f, 0.75f, 0.8f, 0.055f, 0.75f, C(200, 250, 255));
    ribbon(0.70f, 0.08f, 0.85f, 1.6f, 0.030f, 0.55f, C(190, 255, 150));
    for (int i = 0; i < 60; i++)
        bokeh_soft(frand() * W, frand() * H, s * (20 + 50 * frand()), pal[(int)(frand() * 6)], 0.10f + 0.22f * frand(), 0.35f, frand() < 0.4f);
    ribbon(0.48f, 0.12f, 0.6f, 2.9f, 0.022f, 0.45f, C(255, 255, 255));
    for (int i = 0; i < 14; i++)
        bokeh_soft(frand() * W, frand() * H, s * (90 + 120 * frand()), pal[(int)(frand() * 6)], 0.06f + 0.08f * frand(), 0.7f, 0);
    /* sparkles: four-point stars */
    for (int i = 0; i < 18; i++) {
        float x = frand() * W, y = frand() * H, L = s * (12 + 30 * frand());
        for (int yy = (int)(y - L); yy <= (int)(y + L); yy++)
            for (int xx = (int)(x - L); xx <= (int)(x + L); xx++) {
                if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
                float dx = fabsf(xx - x), dy = fabsf(yy - y);
                float a = expf(-dy * dy / 2.0f) * smooth(L, 0, dx) + expf(-dx * dx / 2.0f) * smooth(L, 0, dy)
                          + 0.8f * expf(-(dx * dx + dy * dy) / (s * 20));
                PX(xx, yy) = screen(PX(xx, yy), scale(C(255, 255, 255), clampf(a, 0, 1) * 0.8f));
            }
    }
    bloom(0.75f, 0.5f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
