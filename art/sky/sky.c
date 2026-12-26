/*
 * ReviveAero sky renderer: ray-marched volumetric cumulus over a saturated
 * summer sky. Writes float PFM, either as an equirectangular environment
 * (lights and reflects in Blender) or through a pinhole camera that matches
 * the Blender camera (sharp background plate). GPL-3.0-or-later.
 *
 *   sky env  W H OUT.pfm key=value...
 *   sky cam  W H OUT.pfm key=value...   (hfov, pitch, yaw in degrees; alt in m)
 * Build: gcc -O3 -march=native -ffast-math -fopenmp sky.c -lm -o sky
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 mulv(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 norm(v3 a) { return mul(a, 1.0f / sqrtf(dot(a, a))); }
static inline v3 mixv(v3 a, v3 b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { float t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float remap(float v, float a, float b, float c, float d) { return c + (v - a) * (d - c) / (b - a); }

static float P_cover = 0.50f, P_scale = 1.0f, P_dens = 1.0f, P_sunaz = -35, P_sunel = 42, P_hfov = 60, P_pitch = 10,
             P_yaw = 0, P_alt = 2, P_base = 1500, P_top = 3900, P_seed = 1, P_haze = 1, P_sun = 1, P_steps = 90,
             P_shiftx = 0, P_shifty = 0, P_cirrus = 0.35f, P_sea = 0, P_warm = 0, P_disc = 1;
static struct { const char *k; float *v; } KV[] = {
    {"cover", &P_cover}, {"scale", &P_scale}, {"dens", &P_dens}, {"sunaz", &P_sunaz}, {"sunel", &P_sunel}, {"hfov", &P_hfov},
    {"pitch", &P_pitch}, {"yaw", &P_yaw}, {"alt", &P_alt}, {"base", &P_base}, {"top", &P_top}, {"seed", &P_seed},
    {"haze", &P_haze}, {"sun", &P_sun}, {"steps", &P_steps}, {"sx", &P_shiftx}, {"sy", &P_shifty}, {"cirrus", &P_cirrus},
    {"sea", &P_sea}, {"warm", &P_warm}, {"disc", &P_disc}};

/* tiling 3D noise volumes */
#define N 128
static float *VOL, *DET;
static inline uint32_t hsh(int x, int y, int z, int s) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u + (uint32_t)s * 1274126177u;
    h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; return h ^ (h >> 13);
}
static inline float h1(int x, int y, int z, int s) { return hsh(x, y, z, s) * (1.0f / 4294967296.0f); }
static float grad(int x, int y, int z, int s, float fx, float fy, float fz) {
    float a = h1(x, y, z, s) * 6.2831853f, b = h1(x, y, z, s + 77) * 2 - 1, r = sqrtf(1 - b * b);
    return cosf(a) * r * fx + sinf(a) * r * fy + b * fz;
}
static float perlin(float x, float y, float z, int per, int s) {
    int X = floorf(x), Y = floorf(y), Z = floorf(z); float f = x - X, g = y - Y, h = z - Z;
    float u = f * f * f * (f * (f * 6 - 15) + 10), v = g * g * g * (g * (g * 6 - 15) + 10), w = h * h * h * (h * (h * 6 - 15) + 10), r = 0;
    for (int i = 0; i < 8; i++) {
        int a = i & 1, b = i >> 1 & 1, c = i >> 2;
        r += (a ? u : 1 - u) * (b ? v : 1 - v) * (c ? w : 1 - w) *
             grad((X + a) % per, (Y + b) % per, (Z + c) % per, s, f - a, g - b, h - c);
    }
    return r;
}
static float worley(float x, float y, float z, int per, int s) {
    int X = floorf(x), Y = floorf(y), Z = floorf(z); float m = 9;
    for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int c = -1; c < 2; c++) {
        int i = (X + a + per) % per, j = (Y + b + per) % per, k = (Z + c + per) % per;
        float dx = X + a + h1(i, j, k, s) - x, dy = Y + b + h1(i, j, k, s + 1) - y, dz = Z + c + h1(i, j, k, s + 2) - z;
        float d = dx * dx + dy * dy + dz * dz; if (d < m) m = d;
    }
    return 1 - cl(sqrtf(m), 0, 1);
}
static void build(void) {
    VOL = malloc(sizeof(float) * N * N * N); DET = malloc(sizeof(float) * N * N * N);
#pragma omp parallel for schedule(dynamic)
    for (int k = 0; k < N; k++) for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
        float x = (float)i / N, y = (float)j / N, z = (float)k / N, p = 0, a = 1;
        int s = (int)P_seed * 101;
        for (int o = 0; o < 5; o++) { int f = 4 << o; p += a * perlin(x * f, y * f, z * f, f, s + o * 9); a *= 0.5f; }
        p = cl(p * 0.75f + 0.5f, 0, 1);
        float w = worley(x * 4, y * 4, z * 4, 4, s + 50) * 0.625f + worley(x * 8, y * 8, z * 8, 8, s + 60) * 0.25f + worley(x * 16, y * 16, z * 16, 16, s + 70) * 0.125f;
        VOL[(k * N + j) * N + i] = cl(remap(p, w - 1, 1, 0, 1) * 0.55f + w * 0.55f, 0, 1.2f);
        DET[(k * N + j) * N + i] = worley(x * 8, y * 8, z * 8, 8, s + 80) * 0.55f + worley(x * 16, y * 16, z * 16, 16, s + 90) * 0.30f + worley(x * 32, y * 32, z * 32, 32, s + 95) * 0.15f;
    }
}
static inline float tex(const float *T, float x, float y, float z) {
    x = (x - floorf(x)) * N; y = (y - floorf(y)) * N; z = (z - floorf(z)) * N;
    int X = x, Y = y, Z = z; float f = x - X, g = y - Y, h = z - Z;
    X &= N - 1; Y &= N - 1; Z &= N - 1; int X1 = (X + 1) & (N - 1), Y1 = (Y + 1) & (N - 1), Z1 = (Z + 1) & (N - 1);
#define A(a, b, c) T[((c) * N + (b)) * N + (a)]
    float c00 = A(X, Y, Z) * (1 - f) + A(X1, Y, Z) * f, c10 = A(X, Y1, Z) * (1 - f) + A(X1, Y1, Z) * f;
    float c01 = A(X, Y, Z1) * (1 - f) + A(X1, Y, Z1) * f, c11 = A(X, Y1, Z1) * (1 - f) + A(X1, Y1, Z1) * f;
    return (c00 * (1 - g) + c10 * g) * (1 - h) + (c01 * (1 - g) + c11 * g) * h;
}
#define RE 6371000.0f
static float density(v3 p, int detail) {
    float r = sqrtf(p.x * p.x + p.y * p.y + (p.z + RE) * (p.z + RE)) - RE;
    float h = (r - P_base) / (P_top - P_base);
    if (h <= 0 || h >= 1) return 0;
    float s = 1.0f / (5200 * P_scale), px = p.x + P_shiftx * 1000, py = p.y + P_shifty * 1000;
    /* where clouds stand, and how tall each one grows */
    float c = tex(VOL, px * s * 0.23f, py * s * 0.23f, 0.37f) * 0.62f + tex(VOL, px * s * 0.61f, py * s * 0.61f, 0.71f) * 0.38f;
    float cov = ss(1 - P_cover, 1 - P_cover + 0.22f, c);
    if (cov <= 0.01f) return 0;
    float grow = P_sea > 0 ? 1.0f : 0.30f + 0.70f * cov;
    float hh = h / grow; if (hh >= 1) return 0;
    float prof = ss(0, 0.10f, hh) * (1 - ss(0.25f, 1.0f, hh) * 0.95f);                 /* flat base, domed top */
    float b = tex(VOL, px * s, py * s, p.z * s * 1.15f);
    float d = cl(remap(b * (0.35f + 0.65f * prof), 1 - cov * prof * 0.93f, 1.05f, 0, 1), 0, 1);
    d = cl(b * 1.25f + cov * prof * 0.95f - 1.18f, 0, 1);
    if (d <= 0) return 0;
    if (detail) {
        float e = tex(DET, px * s * 3.1f, py * s * 3.1f, p.z * s * 3.1f) * 0.60f + tex(DET, px * s * 9.3f, py * s * 9.3f, p.z * s * 9.3f) * 0.40f;
        float w = mixv(V(1 - e, 0, 0), V(e, 0, 0), cl(hh * 6, 0, 1)).x;       /* wispy below, billowy above */
        d = cl(d - (1 - w) * 0.52f * (1 - d * 0.70f), 0, 1);
    }
    return ss(0, 0.32f, d) * 0.055f * P_dens;
}
static v3 SUN;
static v3 skycol(v3 d) {
    float z = cl(d.z, 0, 1), mu = cl(dot(d, SUN), 0, 1);
    v3 zen = V(0.012f, 0.105f, 0.52f), mid = V(0.055f, 0.30f, 0.90f), hor = V(0.50f, 0.80f, 1.02f);
    v3 c = mixv(mid, zen, ss(0.12f, 0.85f, z));
    c = mixv(c, hor, powf(1 - z, 5.2f) * cl(P_haze, 0, 1.2f));
    c = mixv(c, V(1.15f, 0.92f, 0.62f), P_warm * powf(1 - z, 9));
    c = add(c, mul(V(1.0f, 0.95f, 0.85f), 0.35f * powf(mu, 8) + 0.9f * powf(mu, 90)));
    return c;
}
static float hg(float mu, float g) { float g2 = g * g; return (1 - g2) / (12.566f * powf(1 + g2 - 2 * g * mu, 1.5f)); }
static float shell(v3 o, v3 d, float h, int far) {
    v3 c = V(o.x, o.y, o.z + RE); float R = RE + h, b = dot(c, d), q = b * b - (dot(c, c) - R * R);
    if (q < 0) return -1; q = sqrtf(q); return far ? -b + q : -b - q;
}
static v3 render(v3 o, v3 d, float jit) {
    v3 bg = skycol(d);
    float mu = dot(d, SUN);
    if (P_disc > 0) bg = add(bg, mul(V(1, 0.96f, 0.88f), 60 * P_disc * ss(cosf(0.0125f), cosf(0.0095f), mu)));
    if (P_cirrus > 0 && d.z > 0.02f) {                                          /* thin high streaks */
        float t = 9000 / (d.z + 0.03f), x = d.x * t, y = d.y * t;
        float q = tex(VOL, x / 60000, y / 21000, 0.2f) * 0.6f + tex(VOL, x / 19000 + 0.3f, y / 5200, 0.6f) * 0.4f;
        float a = ss(0.60f, 0.95f, q) * P_cirrus * ss(0.02f, 0.2f, d.z);
        bg = mixv(bg, V(1.05f, 1.08f, 1.12f), a);
    }
    float t0, t1;
    if (o.z < P_base) { if (d.z < -0.001f) return bg; t0 = shell(o, d, P_base, 1); t1 = shell(o, d, P_top, 1); }
    else {
        float a = shell(o, d, P_top, 0), b = shell(o, d, P_base, 0);
        if (o.z > P_top) { if (a < 0) return bg; t0 = a; t1 = b > 0 ? b : shell(o, d, P_top, 1); }
        else { t0 = 0; t1 = b > 0 ? b : shell(o, d, P_top, 1); }
    }
    if (t0 > 90000 || t1 <= t0) return bg;
    if (t1 > t0 + 26000) t1 = t0 + 26000;
    int n = P_steps; float T = 1, big = (t1 - t0) / n, t = t0 + big * jit, depth = 0, wd = 0;
    v3 L = V(0, 0, 0), sunc = mul(V(1.0f, 0.95f, 0.86f), 16.5f * P_sun);
    float ph[4]; for (int i = 0; i < 4; i++) { float g = powf(0.55f, i); ph[i] = hg(mu, 0.80f * g) * 0.45f + hg(mu, -0.18f * g) * 0.55f; }
    while (t < t1 && T > 0.012f) {
        v3 p = add(o, mul(d, t));
        float ds = density(p, 0);
        if (ds <= 0) { t += big; continue; }
        float st = big * 0.38f; ds = density(p, 1);
        if (ds > 0) {
            float od = 0, ls = 42, lt = 0;
            for (int i = 0; i < 7; i++) { lt += ls * 0.5f; od += density(add(p, mul(SUN, lt)), i < 3) * ls; lt += ls * 0.5f; ls *= 1.75f; }
            float r = sqrtf(p.x * p.x + p.y * p.y + (p.z + RE) * (p.z + RE)) - RE, h = cl((r - P_base) / (P_top - P_base), 0, 1);
            float s = 0, a = 1, b = 1;
            for (int i = 0; i < 4; i++) { s += a * expf(-od * b) * ph[i]; a *= 0.72f; b *= 0.24f; }   /* multiple scattering octaves */
            v3 amb = mixv(V(0.62f, 0.76f, 0.95f), V(0.86f, 1.02f, 1.24f), cl(h * 1.6f, 0, 1));
            v3 S = add(mul(sunc, s), mul(amb, 0.46f));
            float dT = expf(-ds * st);
            L = add(L, mul(S, T * (1 - dT))); depth += t * T * (1 - dT); wd += T * (1 - dT); T *= dT;
        }
        t += st;
    }
    if (wd > 1e-4f) {
        float a = (1 - expf(-(depth / wd) / 42000.0f * P_haze));               /* aerial perspective */
        v3 hz = skycol(norm(V(d.x, d.y, cl(d.z, 0.02f, 1))));
        L = add(mul(L, 1 - a), mul(hz, a * (1 - T)));
    }
    return add(L, mul(bg, T));
}
int main(int c, char **v) {
    if (c < 5) return 1;
    int env = !strcmp(v[1], "env"), W = atoi(v[2]), H = atoi(v[3]);
    for (int i = 5; i < c; i++) { char *e = strchr(v[i], '='); if (!e) continue; *e = 0;
        for (size_t k = 0; k < sizeof KV / sizeof *KV; k++) if (!strcmp(KV[k].k, v[i])) *KV[k].v = atof(e + 1); }
    build();
    float az = P_sunaz * 0.0174533f, el = P_sunel * 0.0174533f;
    SUN = V(sinf(az) * cosf(el), cosf(az) * cosf(el), sinf(el));                /* +y is "north": yaw 0 */
    float yw = P_yaw * 0.0174533f, pt = P_pitch * 0.0174533f, f = 0.5f / tanf(P_hfov * 0.00872665f);
    v3 F = V(sinf(yw) * cosf(pt), cosf(yw) * cosf(pt), sinf(pt)), R = V(cosf(yw), -sinf(yw), 0), U = V(-sinf(yw) * sinf(pt), -cosf(yw) * sinf(pt), cosf(pt));
    float *img = malloc(sizeof(float) * 3 * W * H);
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        v3 d, acc = V(0, 0, 0); int S = env ? 1 : 2;
        for (int s = 0; s < S; s++) {
            float jx = h1(x, y, s, 5), jy = h1(x, y, s, 6);
            if (env) { float th = (x + 0.5f) / W * 6.2831853f, ph = (0.5f - (y + 0.5f) / H) * 3.14159265f;
                /* matches Blender: image centre looks along -Y rotated 180 (we rotate the world by 180 there) */
                d = V(sinf(th - 3.14159265f) * cosf(ph), cosf(th - 3.14159265f) * cosf(ph), sinf(ph)); }
            else d = norm(add(F, add(mul(R, ((x + jx) / W - 0.5f) / f), mul(U, -((y + jy) - H * 0.5f) / W / f))));
            v3 r = render(V(0, 0, P_alt), d, h1(x, y, s, 7));
            if (!env) { r.x = fminf(r.x, 30); r.y = fminf(r.y, 30); r.z = fminf(r.z, 30); }
            acc = add(acc, r);
        }
        float *o = img + 3 * ((H - 1 - y) * (size_t)W + x);
        o[0] = acc.x / S; o[1] = acc.y / S; o[2] = acc.z / S;
    }
    FILE *fo = fopen(v[4], "wb"); fprintf(fo, "PF\n%d %d\n-1.0\n", W, H); fwrite(img, 12, (size_t)W * H, fo); fclose(fo);
    return 0;
}
