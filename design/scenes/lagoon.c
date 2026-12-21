/*
 * ReviveAero wallpaper "Coral Lagoon": a sunlit turquoise lagoon with a
 * rippled sand floor under moving caustics, rounded coral, swaying sea
 * grass, modelled reef fish (yellow tang, parrotfish, butterflyfish and
 * chromis types) and a far school of silver fish. Drawn procedurally here;
 * no characters or photographs.
 */
#include "wp.h"

static float floor_y(float x) {
    float t = x / W;
    return H * (0.80f + 0.05f * sinf(6.2831853f * t * 0.8f + 1.0f) + 0.02f * sinf(6.2831853f * t * 2.3f));
}

/* ------------------------------------------------------------- fish ---
 * Generic reef fish, modelled rather than cartooned: a laterally compressed
 * body with countershading and cylindrical shading, a scale lattice, gill
 * cover, lateral line, translucent rayed fins, a forked tail and a real eye
 * (iris ring, pupil, catchlight). Colour schemes follow common reef fish
 * types; none is a particular character. */
enum { PLAIN, TANG, BUTTERFLY, PARROT, SILVER };
typedef struct {
    rgb back, side, belly, fin;
    float depth;          /* body half-height / length */
    int pattern;
    rgb mark;             /* pattern colour */
    float fin_a;          /* fin opacity */
    rgb iris;
} species;


/* Fish centred at (cx,cy), length L px, facing dir (+1 right). bend curves the
   body as if mid-stroke. blur softens the edges of distant fish;
   tint_depth mixes in the water colour. */
static void fish(float cx, float cy, float L, int dir, species sp, float bend, float blur, float tint_depth) {
    rgb water = C(20, 120, 170);
    float D = sp.depth;
    float x0 = cx - L * 0.75f, x1 = cx + L * 0.75f, y0 = cy - L * (D + 0.25f), y1 = cy + L * (D + 0.25f);
    float px = 1.0f / L;                              /* one pixel in body units */
    float soft = px * (0.8f + blur * L);
    for (int y = (int)y0; y <= (int)y1; y++)
        for (int x = (int)x0; x <= (int)x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float u = (x + 0.5f - cx) / L * dir;          /* + toward the nose */
            float v = (y + 0.5f - cy) / L;
            v -= bend * (u + 0.15f) * (u + 0.15f);       /* swimming curve */

            /* ---- body outline */
            float t = (u + 0.42f) / 0.92f;                /* 0 peduncle .. 1 snout */
            float ab = 0, htop = 0, hbot = 0;
            if (t > -0.02f && t < 1.0f) {
                float tt = clampf(t, 0, 1);
                float prof = powf(sinf(3.14159f * powf(tt, 0.62f)), 0.72f);
                htop = D * prof + 0.032f * (1 - tt);
                hbot = 0.90f * D * prof * (0.9f + 0.1f * tt) + 0.030f * (1 - tt);
                float d = fmaxf(-htop - v, v - hbot);
                d = fmaxf(d, (u - 0.50f));                /* snout tip */
                d = fmaxf(d, (-0.43f - u));               /* peduncle end */
                ab = clampf(0.5f - d / soft, 0, 1);
            }

            /* ---- fins (drawn under the body) */
            float af = 0; rgb cf = sp.fin;
            /* forked tail: rays fanning out from the peduncle */
            if (u < -0.38f && u > -0.66f) {
                float r = (-0.38f - u) / 0.28f;            /* 0..1 along the tail */
                float spread = 0.045f + 0.30f * D / 0.28f * r;
                float fork = 0.22f * D / 0.28f * r * r;
                float d1 = fabsf(v) - spread;
                float d2 = fork - fabsf(v);
                float edge = fmaxf(d1, d2 * (r > 0.45f ? 1.0f : 0.0f) - 0.001f);
                float a = clampf(0.5f - edge / soft, 0, 1);
                float ray = 0.90f + 0.10f * cosf(atan2f(v, -0.38f - u + 0.05f) * 22.0f);
                a *= sp.fin_a * ray * (1.0f - 0.45f * r);           /* thinner toward the edge */
                if (a > af) { af = a; cf = mixc(scale(sp.fin, 0.92f), mixc(sp.fin, C(255, 255, 255), 0.25f), r); }
            }
            /* dorsal fin: a low sail along the back */
            if (t > 0.26f && t < 0.84f && v < 0) {
                float q = (t - 0.26f) / 0.58f;
                float top = -htop - 0.115f * D / 0.28f * powf(sinf(3.14159f * powf(q, 0.75f)), 0.8f);
                float a = clampf(0.5f - (top - v) / soft, 0, 1);
                float ray = 0.90f + 0.10f * cosf(u * 150.0f);
                float out = smooth(-htop, top, v);                  /* 0 at the body .. 1 at the edge */
                a *= sp.fin_a * ray * (1.0f - 0.45f * out);
                if (a > af) { af = a; cf = mixc(scale(sp.fin, 0.90f), mixc(sp.fin, C(255, 255, 255), 0.25f), out); }
            }
            /* anal fin */
            if (t > 0.18f && t < 0.58f && v > 0) {
                float q = (t - 0.18f) / 0.40f;
                float bot = hbot + 0.085f * D / 0.28f * powf(sinf(3.14159f * powf(q, 0.8f)), 0.8f);
                float a = clampf(0.5f - (v - bot) / soft, 0, 1) * sp.fin_a * (0.90f + 0.10f * cosf(u * 150.0f))
                          * (1.0f - 0.45f * smooth(hbot, bot, v));
                if (a > af) { af = a; cf = sp.fin; }
            }

            /* ---- body colour */
            rgb cb = sp.side;
            if (ab > 0) {
                float mid = (hbot - htop) * 0.5f;
                float half = (hbot + htop) * 0.5f + 1e-4f;
                float ny = clampf((v - mid) / half, -1, 1);          /* -1 back .. 1 belly */
                /* countershading */
                cb = ny < 0 ? mixc(sp.side, sp.back, smooth(-0.05f, -0.85f, ny))
                            : mixc(sp.side, sp.belly, smooth(0.15f, 0.85f, ny));
                /* patterns */
                if (sp.pattern == TANG) {                          /* pale spine at the tail base */
                    float sx = hypotf((u + 0.37f) * 1.0f, v * 9.0f);    /* small pale spine, a thin dash */
                    cb = mixc(cb, sp.mark, smooth(0.035f, 0.020f, sx));
                } else if (sp.pattern == BUTTERFLY) {              /* eye bar, yellow rear, eyespot */
                    float bar = fabsf(u - 0.37f + 0.18f * ny * 0.15f);
                    cb = mixc(cb, sp.belly, smooth(0.02f, 0.30f, -u) * 0.0f);
                    cb = mixc(cb, sp.mark, smooth(0.10f, -0.30f, u) * 0.85f);          /* yellow rear */
                    cb = mixc(cb, C(22, 20, 26), smooth(0.040f, 0.030f, bar));         /* eye bar */
                    float spot = hypotf(u + 0.22f, v + htop * 0.35f);
                    cb = mixc(cb, C(20, 18, 24), smooth(0.040f, 0.032f, spot));
                    cb = mixc(cb, C(250, 250, 240), smooth(0.050f, 0.044f, spot) * smooth(0.036f, 0.044f, spot));
                    /* faint diagonal chevrons */
                    float ch = fract((u * 10 + fabsf(ny) * 1.2f));
                    cb = mixc(cb, scale(cb, 0.86f), 0.5f * smooth(0.12f, 0.0f, fabsf(ch - 0.5f)) * smooth(0.25f, 0.0f, u));
                } else if (sp.pattern == PARROT) {                 /* pink-edged scales, banded head */
                    float band = fabsf(u - 0.30f - 0.05f * ny);
                    cb = mixc(cb, sp.mark, smooth(0.030f, 0.012f, band) * 0.8f);
                    cb = mixc(cb, sp.mark, smooth(0.40f, 0.48f, u) * 0.6f);
                } else if (sp.pattern == SILVER) {                 /* blue back, dark spots */
                    float spots = smooth(0.30f, 0.18f, hypotf(fract(u * 9) - 0.5f, (ny + 0.45f) * 2.2f));
                    cb = mixc(cb, scale(sp.back, 0.6f), spots * smooth(0.0f, 0.3f, u + 0.2f) * 0.6f);
                }
                /* scale lattice, fading out on the head */
                float k = 74.0f;
                float p1 = fract((u + v) * k * 0.5f), p2 = fract((u - v) * k * 0.5f);
                float e = fminf(fminf(p1, 1 - p1), fminf(p2, 1 - p2));
                float scl = smooth(0.0f, 0.22f, e);
                float on = smooth(0.28f, 0.18f, u) * smooth(40.0f, 140.0f, L)
                         * (0.4f + 0.6f * smooth(0.6f, -0.6f, ny));          /* seen mostly where lit */
                cb = scale(cb, 1.0f - 0.055f * on * (1 - scl) + 0.02f * on * scl);
                /* head: slightly duller, gill cover edge */
                float gill = 0.27f - 0.55f * v * v - 0.02f;
                cb = mixc(cb, scale(cb, 0.90f), smooth(gill - 0.01f, gill + 0.02f, u) * 0.6f);
                float gd = fabsf(u - gill) * L;
                cb = scale(cb, 1.0f - 0.28f * clampf(1.4f - gd, 0, 1) * (fabsf(ny) < 0.85f));
                /* lateral line */
                float ll = fabsf(v - (-htop * 0.45f - 0.02f * u)) * L;
                cb = scale(cb, 1.0f - 0.10f * clampf(1.1f - ll, 0, 1) * smooth(0.25f, 0.0f, u) * on);
                /* light from above: round body, darker edges, a soft sheen */
                float shade = 0.70f + 0.36f * (-ny) * 0.5f + 0.18f * (1 - ny * ny);
                cb = scale(cb, shade * (1.0f - 0.22f * powf(fabsf(ny), 6)));
                float sheen = expf(-powf((ny + 0.50f) / 0.20f, 2)) * smooth(-0.40f, 0.10f, u);
                cb = screen(cb, scale(C(255, 255, 255), 0.22f * sheen));
                /* sunlight from the surface: caustic dapples on the back */
                float cs = caustic((cx + u * L * dir) / W * 14.0f, (cy + v * L) / H * 30.0f);
                cb = screen(cb, scale(C(255, 255, 235), 0.22f * cs * smooth(0.3f, -0.8f, ny)));
                /* water-blue light bouncing onto the belly */
                cb = mixc(cb, C(70, 180, 205), 0.16f * smooth(0.2f, 1.0f, ny));
                /* eye */
                float ex = u - 0.385f, ey = v + 0.030f - 0.25f * (htop - hbot) * 0.0f + 0.02f;
                float er = hypotf(ex, ey), R = 0.040f;
                if (er < R * 1.35f) {
                    cb = scale(cb, 1.0f - 0.25f * smooth(R * 1.35f, R, er));                  /* socket */
                    if (er < R) {
                        rgb iris = mixc(sp.iris, scale(sp.iris, 0.55f), smooth(R * 0.5f, R, er));
                        rgb ec = mixc(C(8, 10, 14), iris, smooth(R * 0.52f, R * 0.62f, er));
                        ec = mixc(ec, C(10, 14, 20), smooth(R * 0.85f, R, er));
                        if (hypotf(ex + R * 0.25f, ey + R * 0.28f) < R * 0.20f) ec = C(250, 252, 255);
                        cb = mixc(cb, ec, clampf((R - er) * L, 0, 1));
                    }
                }
                /* mouth */
                float md = hypotf((u - 0.475f) * 2.0f, (v - 0.035f) * 6.0f);
                cb = scale(cb, 1.0f - 0.35f * smooth(0.06f, 0.03f, md));
            }

            /* pectoral fin: translucent, over the body behind the gill */
            {
                float fu = u - 0.20f, fv = v - 0.05f;
                float ca = cosf(0.55f), sa = sinf(0.55f);
                float ru = fu * ca - fv * sa, rv = fu * sa + fv * ca;     /* angled back and down */
                float e = hypotf((ru + 0.06f) / 0.075f, rv / 0.028f);
                float a = clampf((1 - e) * 0.15f / soft, 0, 1) * sp.fin_a * 0.75f * (0.8f + 0.2f * cosf(rv * 260));
                if (a > 0 && ab > 0) cb = mixc(cb, mixc(sp.fin, C(255, 255, 255), 0.15f), a);
            }

            float a = ab + af * (1 - ab);
            if (a <= 0.002f) continue;
            rgb c = mixc(cf, cb, ab / a);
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
    species silver = {C(60, 110, 160), C(190, 215, 225), C(240, 246, 248), C(170, 200, 215), 0.17f, SILVER,
                      C(0, 0, 0), 0.55f, C(200, 200, 190)};
    for (int i = 0; i < 46; i++) {
        float fx = W * (0.52f + 0.30f * frand()), fy = H * (0.16f + 0.22f * frand());
        fish(fx, fy, s * (26 + 10 * frand()), -1, silver, 0.06f * (frand() - 0.5f), 0.020f, 0.45f);
    }
    /* foreground fish */
    species tang = {C(236, 196, 20), C(255, 226, 40), C(255, 240, 120), C(250, 214, 40), 0.34f, TANG,
                    C(250, 250, 236), 0.70f, C(40, 40, 46)};
    species chromis = {C(60, 150, 190), C(110, 205, 215), C(200, 240, 235), C(130, 210, 220), 0.27f, PLAIN,
                       C(0, 0, 0), 0.62f, C(70, 140, 160)};
    species butterfly = {C(236, 236, 228), C(250, 250, 244), C(255, 255, 250), C(250, 214, 50), 0.36f, BUTTERFLY,
                         C(255, 210, 40), 0.70f, C(40, 36, 30)};
    species parrot = {C(30, 130, 120), C(60, 185, 160), C(150, 225, 190), C(240, 130, 150), 0.25f, PARROT,
                      C(250, 140, 160), 0.65f, C(230, 170, 60)};
    fish(W * 0.30f, H * 0.42f, 230 * s, 1, tang, 0.10f, 0, 0.0f);
    fish(W * 0.64f, H * 0.56f, 190 * s, -1, parrot, -0.08f, 0, 0.05f);
    fish(W * 0.46f, H * 0.68f, 130 * s, 1, butterfly, 0.06f, 0, 0.08f);
    fish(W * 0.16f, H * 0.60f, 80 * s, 1, chromis, 0.08f, 0.004f, 0.20f);
    fish(W * 0.21f, H * 0.65f, 64 * s, 1, chromis, -0.05f, 0.006f, 0.24f);
    fish(W * 0.12f, H * 0.66f, 58 * s, 1, chromis, 0.04f, 0.006f, 0.26f);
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
