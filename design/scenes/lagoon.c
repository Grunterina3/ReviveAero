/*
 * ReviveAero wallpaper "Coral Lagoon": a sunlit turquoise lagoon with a
 * rippled sand floor under moving caustics, rounded coral, swaying sea
 * grass, original tropical fish and a far school of silver fish.
 * The fish are generic shapes drawn here; no characters or photographs.
 */
#include "wp.h"

static float floor_y(float x) {
    float t = x / W;
    return H * (0.80f + 0.05f * sinf(6.2831853f * t * 0.8f + 1.0f) + 0.02f * sinf(6.2831853f * t * 2.3f));
}

typedef struct { rgb top, belly, accent, fin; int stripes; } species;

/* Fish with body centred at (cx,cy), length L, facing dir (+1 right).
   blur>0 softens the edge for distant fish. */
static void fish(float cx, float cy, float L, int dir, species sp, float blur, float tint_depth) {
    float x0 = cx - L * 0.9f, x1 = cx + L * 0.9f, y0 = cy - L * 0.45f, y1 = cy + L * 0.45f;
    rgb water = C(20, 120, 170);
    for (int y = (int)y0; y <= (int)y1; y++)
        for (int x = (int)x0; x <= (int)x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float u = (x + 0.5f - cx) / L * dir, v = (y + 0.5f - cy) / L;   /* u: +front */
            float soft = 0.6f / L + blur;
            float a = 0; rgb c = sp.top;
            /* body: rounded nose, tapering to the tail stem */
            if (u > -0.52f && u < 0.50f) {
                float t = (u + 0.52f) / 1.02f;                            /* 0 tail .. 1 nose */
                float h = 0.21f * powf(sinf(3.14159f * powf(t, 0.75f)), 0.85f) + 0.03f;
                float d = (fabsf(v + 0.01f) - h) / 0.01f;
                a = clampf(0.5f - d * 0.01f / soft, 0, 1);
                float vv = (v + h) / (2 * h);                             /* 0 top .. 1 belly */
                c = mixc(sp.top, sp.belly, smooth(0.25f, 0.85f, vv));
                if (sp.stripes) {
                    float sx = fabsf(remainderf(u * 6.0f, 2.0f)) ;
                    float band = smooth(0.35f, 0.2f, sx) * (u > -0.35f ? 1 : 0);
                    c = mixc(c, sp.accent, band);
                }
                /* gloss along the back and soft shading */
                c = screen(c, scale(C(255, 255, 255), 0.45f * expf(-powf((vv - 0.22f) / 0.10f, 2)) * smooth(-0.4f, 0.1f, u)));
                c = scale(c, 0.78f + 0.3f * (1 - vv));
                /* eye */
                float ex = u - 0.33f, ey = v + 0.04f, er = hypotf(ex, ey);
                if (er < 0.050f) {
                    c = mixc(C(250, 250, 245), C(10, 20, 30), smooth(0.032f, 0.026f, er));
                    if (hypotf(ex - 0.008f, ey + 0.010f) < 0.009f) c = C(255, 255, 255);
                }
            }
            /* tail fin: forked */
            if (u <= -0.44f && u > -0.82f) {
                float t = (-0.44f - u) / 0.38f;
                float spread = 0.05f + 0.25f * t;
                float notch = 0.12f * t * t;
                float d = fabsf(v) - spread;
                float inner = notch - fabsf(v);
                float at = clampf(0.5f - d / (soft * 2), 0, 1) * clampf(0.5f - inner / (soft * 2) * (t > 0.6f), 0, 1);
                if (at > a) { a = at; c = mixc(sp.fin, scale(sp.fin, 0.7f), t); }
            }
            /* dorsal fin */
            if (u > -0.25f && u < 0.22f && v < 0) {
                float t = (u + 0.25f) / 0.47f;
                float top = -0.21f - 0.13f * sinf(3.14159f * powf(t, 0.6f)) * (1 - t * 0.4f);
                float d = top - v;
                float ad = clampf(0.5f - d / (soft * 2), 0, 1);
                if (ad > a * 0.99f && v < -0.18f) { a = fmaxf(a, ad); c = mixc(sp.fin, C(255, 255, 255), 0.15f); }
            }
            if (a <= 0) continue;
            c = mixc(c, water, tint_depth);
            PX(x, y) = mixc(PX(x, y), c, a);
        }
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 668265263u + 13;
    HORIZON = H; SUNX = -W; SUNY = -H;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float t = (float)y / H;
            rgb c = mixc(C(130, 234, 240), C(16, 170, 200), smooth(0.0f, 0.5f, t));
            c = mixc(c, C(8, 110, 160), smooth(0.45f, 1.0f, t));
            c = screen(c, scale(C(230, 255, 250), smooth(0.12f, 0.0f, t) * (0.3f + 0.5f * caustic(x / (float)W * 12, t * 50))));
            float fy = floor_y(x);
            if (y > fy) {
                float d = (y - fy) / (H - fy + 1);
                rgb sand = mixc(C(236, 220, 170), C(196, 176, 128), d * 0.6f);
                float ripple = noise(x / (float)W * 40 + 3 * noise(x / (float)W * 4, y / (float)H * 4), y / (float)H * 9);
                sand = scale(sand, 0.9f + 0.12f * ripple);
                float cs = caustic(x / (float)W * 9 + d, y / (float)H * 22);
                sand = screen(sand, scale(C(255, 255, 240), 0.55f * cs));
                sand = mixc(sand, C(40, 170, 190), 0.35f * (1 - d));
                c = mixc(c, sand, clampf(y - fy, 0, 1));
            }
            PX(x, y) = c;
        }
    god_rays(0.18f, 0.9f, 0.6f);
    float s = W / 1920.0f;
    /* rounded coral heads on the floor */
    float corals[][4] = {{0.07f, 0, 140, 0}, {0.18f, 0, 90, 1}, {0.88f, 0, 150, 2}, {0.77f, 0, 85, 0}, {0.97f, 0, 80, 1}};
    rgb ccol[] = {C(255, 130, 140), C(255, 170, 90), C(200, 120, 230)};
    for (int k = 0; k < 5; k++) {
        float bx = corals[k][0] * W, R = corals[k][2] * s, by = floor_y(bx) + R * 0.2f;
        rgb base = ccol[(int)corals[k][3]];
        for (int j = 0; j < 14; j++) {
            float ox = bx + (frand() - 0.5f) * R * 1.6f, oy = by - frand() * R * 0.9f, r = R * (0.25f + 0.35f * frand());
            for (int y = (int)(oy - r); y <= (int)(oy + r); y++)
                for (int x = (int)(ox - r); x <= (int)(ox + r); x++) {
                    if (x < 0 || y < 0 || x >= W || y >= H) continue;
                    float n = hypotf(x - ox, y - oy) / r;
                    if (n > 1) continue;
                    float bump = 0.85f + 0.15f * noise(x * 0.25f / s, y * 0.25f / s);
                    rgb c = scale(mixc(scale(base, 1.15f), scale(base, 0.55f), smooth(-0.6f, 1.0f, (y - oy) / r)), bump);
                    c = screen(c, scale(C(255, 255, 255), 0.35f * smooth(0.6f, 0.0f, hypotf((x - ox) / r + 0.35f, (y - oy) / r + 0.45f))));
                    PX(x, y) = mixc(PX(x, y), mixc(c, C(30, 150, 180), 0.2f), clampf((1 - n) * r, 0, 1));
                }
        }
    }
    /* sea grass */
    for (int i = 0; i < 160; i++) {
        float x = frand() < 0.5f ? frand() * W * 0.3f : W * (0.68f + 0.32f * frand());
        float len = H * (0.06f + 0.16f * frand());
        blade(img, NULL, x, floor_y(x) + H * 0.02f * frand(), len, (frand() - 0.5f) * 0.9f, s * (4 + 5 * frand()),
              C(30, 120, 60), C(150, 230, 120), 1.0f);
    }
    /* far school of silver fish */
    species silver = {C(150, 190, 210), C(235, 245, 250), C(0, 0, 0), C(140, 180, 200), 0};
    for (int i = 0; i < 46; i++) {
        float fx = W * (0.52f + 0.30f * frand()), fy = H * (0.16f + 0.22f * frand());
        fish(fx, fy, s * (24 + 10 * frand()), -1, silver, 0.015f, 0.45f);
    }
    /* foreground fish (original colour schemes) */
    species aqua = {C(20, 90, 220), C(120, 210, 255), C(0, 0, 0), C(255, 210, 40), 0};
    species lime = {C(140, 200, 20), C(240, 255, 170), C(30, 170, 220), C(30, 170, 220), 1};
    species coral = {C(255, 120, 110), C(255, 210, 170), C(255, 250, 240), C(255, 150, 90), 1};
    fish(W * 0.30f, H * 0.42f, 230 * s, 1, aqua, 0, 0.0f);
    fish(W * 0.64f, H * 0.56f, 170 * s, -1, lime, 0, 0.05f);
    fish(W * 0.46f, H * 0.68f, 120 * s, 1, coral, 0, 0.08f);
    fish(W * 0.16f, H * 0.60f, 80 * s, 1, lime, 0.01f, 0.2f);
    rgb *snap = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(snap, img, sizeof(rgb) * (size_t)W * H);
    for (int i = 0; i < 14; i++)
        bubble(snap, W * (0.26f + 0.04f * frand()) + 0.03f * W * i * 0.2f, H * (0.36f - 0.025f * i), s * (5 + 0.8f * i));
    free(snap);
    bloom(0.80f, 0.45f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
