/*
 * ReviveAero wallpaper "Dewdrops": water droplets on glass in front of a
 * defocused aqua-and-lime garden. Each drop refracts an inverted, magnified
 * view of the background, with a dark rim, a window highlight and a caustic.
 * Fully procedural; no photographs.
 */
#include "wp.h"

typedef struct { float x, y, r; } drop;

static void background(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float t = (float)y / H, u = (float)x / W;
            rgb c = mixc(C(40, 170, 230), C(150, 225, 250), smooth(0.0f, 0.55f, t));
            c = mixc(c, C(110, 200, 40), smooth(0.45f, 1.0f, t) * smooth(0.1f, 0.9f, u));
            c = mixc(c, C(30, 120, 30), smooth(0.75f, 1.0f, t) * 0.6f);
            PX(x, y) = c;
        }
    /* garden lights and leaves, later thrown out of focus */
    rgb pal[] = {C(255, 255, 255), C(200, 250, 255), C(214, 255, 140), C(120, 220, 80), C(255, 250, 200)};
    for (int i = 0; i < 70; i++) {
        float bx = frand() * W, by = frand() * H, R = W * (0.02f + 0.07f * frand() * frand());
        bokeh_soft(bx, by, R, pal[(int)(frand() * 5)], 0.25f + 0.35f * frand(), 0.4f, 0);
    }
    for (int i = 0; i < 26; i++) {   /* leafy darks */
        float bx = frand() * W, by = H * (0.55f + 0.45f * frand()), R = W * (0.04f + 0.06f * frand());
        int x0 = (int)(bx - R), x1 = (int)(bx + R), y0 = (int)(by - R), y1 = (int)(by + R);
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float n = hypotf(x - bx, y - by) / R;
            if (n < 1) PX(x, y) = mixc(PX(x, y), C(20, 90, 25), 0.45f * smooth(1, 0.3f, n));
        }
    }
    box_blur(img, W, H, W / 70, 3);
}

static void draw_drop(const rgb *bg, drop d) {
    float R = d.r, rx = R, ry = R * 1.07f;
    int x0 = (int)(d.x - rx - 3), x1 = (int)(d.x + rx + 3), y0 = (int)(d.y - ry - 3), y1 = (int)(d.y + ry + 5);
    float wob = frand() * 10;
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            if (x < 0 || y < 0 || x >= W || y >= H) continue;
            float u = (x + 0.5f - d.x) / rx, v = (y + 0.5f - d.y) / ry;
            float ang = atan2f(v, u);
            float edge = 1.0f + 0.06f * noise(cosf(ang) * 1.5f + wob, sinf(ang) * 1.5f) + 0.05f * smooth(0, 1, v);
            float n = hypotf(u, v) / edge;
            /* contact shadow just outside the drop */
            if (n >= 1.0f && n < 1.18f) {
                float s = smooth(1.18f, 1.0f, n) * (0.18f + 0.12f * smooth(-0.2f, 0.8f, v));
                PX(x, y) = mixc(PX(x, y), C(10, 60, 70), s);
                continue;
            }
            if (n >= 1.0f) continue;
            float cov = clampf((1.0f - n) * R + 0.5f, 0, 1);
            float h = sqrtf(fmaxf(0, 1 - n * n));
            /* refraction: inverted, magnified view of the background */
            int sx = (int)clampf(d.x - u * R * 1.9f, 0, W - 1), sy = (int)clampf(d.y - v * R * 1.9f, 0, H - 1);
            rgb c = bg[(size_t)sy * W + sx];
            c = scale(mixc(c, C(200, 245, 255), 0.10f), 1.05f);
            /* rim darkening, strongest away from the light (upper left) */
            float away = clampf(0.5f + 0.5f * (u * 0.6f + v * 0.8f), 0, 1);
            c = mixc(c, C(8, 55, 75), smooth(0.62f, 1.0f, n) * (0.35f + 0.45f * away));
            /* caustic: focused light at the lower right inside the drop */
            float cx = u - 0.38f, cy = v - 0.42f;
            c = screen(c, scale(C(240, 255, 255), 0.55f * expf(-(cx * cx + cy * cy) / 0.07f)));
            /* window highlight upper left + pinpoint specular */
            float wx = (u + 0.36f) / 0.30f, wy = (v + 0.42f) / 0.17f;
            c = screen(c, scale(C(255, 255, 255), 0.9f * smooth(1.0f, 0.45f, hypotf(wx, wy))));
            float sp = powf(clampf(-u * 0.45f - v * 0.55f + h * 0.7f, 0, 1), 28);
            c = screen(c, scale(C(255, 255, 255), sp));
            PX(x, y) = mixc(PX(x, y), c, cov);
        }
}

int main(int argc, char **argv) {
    uint32_t seed = wp_begin(argc, argv);
    rng_state = seed * 2654435761u + 5;
    HORIZON = H; SUNX = -W; SUNY = -H;
    background();
    rgb *bg = malloc(sizeof(rgb) * (size_t)W * H);
    memcpy(bg, img, sizeof(rgb) * (size_t)W * H);

    /* place drops without overlap: a few big ones, many small */
    int max = 900, n = 0;
    drop *ds = malloc(sizeof(drop) * max);
    float s = W / 1920.0f;
    for (int tries = 0; tries < 40000 && n < max; tries++) {
        float r = s * (4 + 70 * powf(frand(), 5.0f));
        float x = frand() * W, y = frand() * H;
        /* keep the area above the taskbar calmer */
        if (y > H * 0.9f && frand() < 0.7f) continue;
        int ok = 1;
        for (int i = 0; i < n && ok; i++)
            if (hypotf(ds[i].x - x, ds[i].y - y) < (ds[i].r + r) * 1.15f) ok = 0;
        if (ok) ds[n++] = (drop){x, y, r};
    }
    for (int i = 0; i < n; i++) draw_drop(bg, ds[i]);
    /* fine mist */
    for (int i = 0; i < W * 2; i++) {
        float x = frand() * W, y = frand() * H, r = s * (0.8f + 1.6f * frand());
        draw_drop(bg, (drop){x, y, r});
    }
    free(bg); free(ds);
    bloom(0.82f, 0.45f);
    finish();
    write_ppm(argv[4]);
    return 0;
}
