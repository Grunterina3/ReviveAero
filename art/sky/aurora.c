/* Volumetric aurora over a starry night: "aurora env|cam W H OUT.pfm hfov pitch".
 * Curtains are thin sheets following noise ridges, lit from green at the foot
 * to violet at the top. GPL-3.0-or-later. gcc -O3 -march=native -ffast-math -fopenmp */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float h2(int x, int y, int s) { uint32_t h = x * 374761393u + y * 668265263u + s * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffffff) / 16777215.0f; }
static float vn(float x, float y, int s) { int X = floorf(x), Y = floorf(y); float f = x - X, g = y - Y; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g);
    return (h2(X, Y, s) * (1 - f) + h2(X + 1, Y, s) * f) * (1 - g) + (h2(X, Y + 1, s) * (1 - f) + h2(X + 1, Y + 1, s) * f) * g; }
static float ss(float a, float b, float x) { float t = (x - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
int main(int c, char **v) {
    int env = !strcmp(v[1], "env"), W = atoi(v[2]), H = atoi(v[3]); float hf = c > 5 ? atof(v[5]) : 65, pi = (c > 6 ? atof(v[6]) : 14) * 0.0174533f, f = .5f / tanf(hf * .00872665f);
    float *o = malloc(12u * W * H);
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float dx, dy, dz;
        if (env) { float th = (x + .5f) / W * 6.2831853f - 3.14159265f, ph = (.5f - (y + .5f) / H) * 3.14159265f; dx = sinf(th) * cosf(ph); dy = cosf(th) * cosf(ph); dz = sinf(ph); }
        else { float a = ((x + .5f) / W - .5f) / f, b = -((y + .5f) - H * .5f) / W / f; dx = a; dy = cosf(pi) - b * sinf(pi); dz = sinf(pi) + b * cosf(pi); float l = 1 / sqrtf(dx * dx + dy * dy + dz * dz); dx *= l; dy *= l; dz *= l; }
        float up = dz < 0 ? 0 : dz, r = .004f + .010f * powf(1 - up, 3), g = .016f + .085f * powf(1 - up, 4), b = .060f + .17f * powf(1 - up, 3);
        if (!env && dz > 0) { /* stars */
            float sc = 210; float ax = atan2f(dx, dy) * sc, ay = asinf(dz) * sc; int X = floorf(ax), Y = floorf(ay); float q = h2(X, Y, 3);
            if (q > .93f) { float px = X + .2f + .6f * h2(X, Y, 4), py = Y + .2f + .6f * h2(X, Y, 5), d = hypotf(ax - px, ay - py), m = powf((q - .93f) / .07f, 7) * 2.6f + .10f; float s = m * expf(-d * d * 95) ; r += s * .9f; g += s * .95f; b += s * 1.1f; } }
        if (dz > .015f) {
            float ar = 0, ag = 0, ab = 0; int N = 150; float z0 = 95, z1 = 270, jit = h2(x, y, 9);
            for (int i = 0; i < N; i++) {
                float t = (i + jit) / N, z = z0 + (z1 - z0) * t * t, dzz = 2 * t * (z1 - z0) / N, l = z / dz, px = dx * l, py = dy * l;
                if (l > 1500) continue;
                float wx = px * .0032f + 1.7f * vn(px * .0021f, py * .0021f, 1), wy = py * .0050f + 1.9f * vn(px * .0026f + 7, py * .0026f, 2);
                float n = vn(wx, wy * 1.35f, 11) * .68f + vn(wx * 2.3f, wy * 2.7f, 12) * .32f, e = fabsf(n - .52f);
                float sheet = expf(-e * e * 5200), glow = expf(-e * e * 210) * .10f;
                float rays = .30f + 1.15f * powf(vn(px * .085f + py * .022f, py * .010f, 21), 2.0f) + .35f * vn(px * .30f, py * .03f, 22);
                float env_ = ss(.30f, .62f, vn(px * .0016f + 3, py * .0016f, 31)), hh = (z - z0) / (z1 - z0), foot = ss(0, .035f, hh) * expf(-hh * 4.6f), top = ss(.10f, .40f, hh) * expf(-hh * 3.0f);
                float a = (sheet * rays + glow) * env_ * dzz * .085f / (dz + .16f) * (1 - ss(700, 1500, l));
                ag += a * foot * 1.55f; ar += a * (foot * .10f + top * .62f); ab += a * (foot * .55f + top * 1.05f);
            }
            r += ar; g += ag; b += ab;
        }
        float *p = o + 3 * ((size_t)(H - 1 - y) * W + x); p[0] = r; p[1] = g; p[2] = b;
    }
    FILE *q = fopen(v[4], "wb"); fprintf(q, "PF\n%d %d\n-1.0\n", W, H); fwrite(o, 12, (size_t)W * H, q); fclose(q); return 0;
}
