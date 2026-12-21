// Batanghari at night. Python passes a timeline, then requests RGB frames.
#include <algorithm>
#include <cmath>
#include <sstream>
#include <vector>

#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif

using namespace std;
constexpr int W = 1080, H = 1112, R = 960;
constexpr float pi = 3.14159265359f;
inline float sq(float x) { return x * x; }
inline float sat(float a) { return max(0.f, min(1.f, a)); }
inline float smooth(float x) {
    x = sat(x);
    return x * x * (3 - 2 * x);
}
inline float mix(float x, float y, float t) { return x + (y - x) * t; }
inline float rnd(unsigned x) {
    x ^= x >> 16;
    x *= 0x7feb352d;
    x ^= x >> 15;
    x *= 0x846ca68b;
    x ^= x >> 16;
    return (x >> 8) * (1.f / 16777216);
}
struct Rand {
    unsigned k = 53;
    float operator()() { return rnd(++k); }
    float operator()(float a, float b) { return mix(a, b, (*this)()); }
    int i(int a, int b) { return a + int((*this)() * (b - a)); }
};
float noise(float x, float y) {
    int ix = floor(x), iy = floor(y);
    float a = smooth(x - ix), b = smooth(y - iy);
    unsigned n = ix + iy * 1783;
    return mix(mix(rnd(n), rnd(n + 1), a), mix(rnd(n + 1783), rnd(n + 1784), a), b);
}
struct C {
    float r = 0, g = 0, b = 0;
    C operator+(C v) const { return {r + v.r, g + v.g, b + v.b}; }
    C operator*(float s) const { return {r * s, g * s, b * s}; }
    void operator+=(C v) {
        r += v.r;
        g += v.g;
        b += v.b;
    }
};
C blend(C a, C b, float t) { return a * (1 - t) + b * t; }
C white{1, .91, .73}, gold{1, .49, .095}, amber{1, .25, .027}, ice{.34, .73, 1}, teal{.065, .64, 1},
    red{1, .038, .011};
struct Img {
    int w, h;
    vector<C> p;
    Img(int a = W, int b = H) : w(a), h(b), p(w * h) {}
    C &at(int x, int y) { return p[x + y * w]; }
    void rect(int x, int y, int ww, int hh, C c) {
        for (int j = max(0, y); j < min(h, y + hh); ++j)
            for (int i = max(x, 0); i < min(w, x + ww); ++i)
                at(i, j) = c;
    }
    void dot(float x, float y, C c) {
        if (x < 0 || y < 0 || x >= w - 1 || y >= h - 1)
            return;
        int i = x, j = y;
        float a = x - i, b = y - j;
        at(i, j) += c * ((1 - a) * (1 - b));
        at(i + 1, j) += c * (a * (1 - b));
        at(i, j + 1) += c * ((1 - a) * b);
        at(i + 1, j + 1) += c * (a * b);
    }
    void line(float x, float y, float a, float b, C c) {
        int n = 1 + int(max(abs(x - a), abs(y - b)) * 1.3f);
        for (int i = 0; i < n; i++) {
            float t = float(i) / n;
            dot(mix(x, a, t), mix(y, b, t), c * .7f);
        }
    }
    void glow(float x, float y, float s, C c) {
        int r = ceil(s * 2.7f);
        float inv = .5f / (s * s);
        for (int j = max(0, int(y) - r); j <= min(h - 1, int(y) + r); j++) {
            float dy = sq(j - y);
            for (int i = max(0, int(x) - r); i <= min(w - 1, int(x) + r); i++) {
                float a = 1 - (dy + sq(i - x)) * inv / 8.f;
                if (a > 0)
                    at(i, j) += c * sq(sq(sq(a)));
            }
        }
    }
    void glint(float x, float y, float z, C c) {
        glow(x, y, 1.12 * z, c * 3);
        glow(x, y, 4 * z, c * .18);
        for (int d = -1; d <= 1; d += 2)
            for (int k = 1; k < 13 * z; k++) {
                float f = k / (13 * z);
                C q = c * (1.07f * sq(1 - f) / (1 + 3 * f));
                dot(x + d * k, y, q);
                dot(x, y + d * k, q);
                if (f < .42) {
                    dot(x + d * k, y + d * k, q * .34);
                    dot(x - d * k, y + d * k, q * .34);
                }
            }
    }
};
struct Star {
    float x, y, s, phase;
};
struct Shell {
    int kind;
    float start, x, y;
    int rays;
    C color;
    float duration;
};
vector<Shell> show;
vector<Star> stars;
Img base;
void init(const char *timeline) {
    show.clear();
    stars.clear();
    istringstream in(timeline);
    Shell e;
    float a, b, c;
    while (in >> e.kind >> e.start >> e.x >> e.y >> e.rays >> a >> b >> c >> e.duration) {
        e.color = {sq(a / 255), sq(b / 255), sq(c / 255)};
        show.push_back(e);
    }
    Rand r;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float v = float(y) / R, u = float(x) / W, edge = sq(2 * u - 1);
            float cloud = noise(x * .003, y * .004) * .53 + noise(x * .007, y * .012) * .26 +
                          noise(x * .02, y * .022) * .14 + noise(x * .044, y * .073) * .07;
            float neb = sq(sat(1 - abs(v + .43f * u - .61f) * 2.f));
            C sky = C{.00016, .00045, .00195} +
                    C{.00055, .0021, .0057} * (.18 + .61 * v + cloud * neb * 1.35);
            sky += C{.0014, .0046, .012} * (sq(sq(v)) * (.5 + cloud));
            sky += C{.046, .017, .009} * (powf(v, 12) * (.36 + .8 * cloud));
            base.at(x, y) = sky * (1 - .52 * edge);
        }
    for (int i = 0; i < 730; i++)
        stars.push_back({r(2, W - 2), r(4, 889), .014f + .69f * powf(r(), 6), r(0, 6.28)});
    // Atmospheric perspective, illuminated windows and roof markers
    for (int layer = 0; layer < 3; layer++) {
        int x = -10;
        while (x < W) {
            int ww = r.i(9, 31), hh = r.i(18, 75) - layer * 9;
            if (r() < .17)
                hh += r.i(16, 48);
            int y = R - hh;
            C col = C{.001, .0027, .006} * ((2.4 - layer) * r(.36, .96));
            base.rect(x, y, ww, hh, col);
            base.rect(x, y, ww / 4, hh, col * .65);
            if (r() < .65)
                base.rect(x + 3, y - 5, ww - 6, 5, col);
            if (hh > 72) {
                base.line(x + ww / 2, y - 13, x + ww / 2, y, ice * .035);
                base.glow(x + ww / 2, y - 14, .74, red * 1.9);
                base.glow(x + ww / 2, y - 14, 3, red * .04);
                if (r() < .4)
                    base.line(x, y, x + ww, y, teal * .33);
            }
            C hue = r() < .5 ? ice : gold;
            for (int j = y + 4; j < 954; j += 5)
                for (int i = x + 3; i < x + ww - 1; i += 4)
                    if (r() < .41) {
                        C l = blend(hue, white, r() * .5) * (.018 + powf(r(), 4) * .97);
                        base.rect(i, j, 2, r() < .4 ? 2 : 1, l);
                    }
            x += ww + r.i(0, 5);
        }
    }
    // Gold-lit tower and clock
    int q = 540;
    for (int y = 843; y < 956; y++) {
        int w = 6 + (y - 843) / 17;
        base.rect(q - w, y, w * 2 + 1, 1, {.012, .006, .003});
        for (int d : {-1, 1})
            base.dot(q + d * w, y, gold * .75);
    }
    for (int y : {845, 849, 869, 873, 892, 911}) {
        int w = y < 875 ? 11 : 9;
        base.rect(q - w, y, w * 2, 2, gold * .45);
        base.line(q - w, y, q + w, y, white * .53);
    }
    for (int k = -2; k <= 2; k++)
        base.line(q + k * 3, 877, q + k * 3, 929, gold * .28);
    for (int j = 0; j < 17; j++) {
        float w = 9 * sqrtf(j / 17.f);
        base.line(q - w, 828 + j, q + w, 828 + j, gold * .39);
        base.dot(q - w, 828 + j, white * 1.6);
    }
    base.line(q, 818, q, 831, gold);
    base.glint(q, 818, .88, white);
    base.glow(q, 859, 3.2, white * 4);
    base.line(q, 859, q + 2, 857, {.02, .01, .02});
    for (int i = 0; i < 350; i++)
        base.glow(r(0, W), r(941, 957), r(.45, 1.35), (r() < .6 ? gold : ice) * r(.05, 1.85));
    // Cable-stayed bridge
    for (int p : {175, 905}) {
        for (int d : {-1, 1}) {
            for (int i = 1; i <= 17; i++) {
                float x1 = p + d * 4, y1 = 792 + i * 3.4, x2 = p + d * (22 + i * 15), y2 = 933;
                base.line(x1, y1, x2, y2, ice * .068);
                int num = 11 + i / 2;
                for (int k = 1; k < num; k++) {
                    float f = float(k) / num;
                    base.dot(mix(x1, x2, f), mix(y1, y2, f), ice * r(.34, 1.34));
                }
            }
            for (int j = 0; j < 10; j++)
                base.line(p + d * (j - 3), 789, p + d * (j + 17), 954,
                          (j == 0   ? white
                           : j == 9 ? teal
                                    : ice * .062) *
                              .84);
            base.line(p + d * 4, 794, p + d * 25, 954, teal * .65);
        }
        base.rect(p - 7, 786, 15, 5, white * .72);
        base.line(p, 770, p, 786, ice * .56);
        base.glint(p, 770, 1.03, red * 2);
        base.glow(p, 790, 7, teal * .067);
        base.line(p - 17, 894, p + 17, 894, ice * .97);
        base.line(p - 17, 897, p + 17, 897, teal * .42);
    }
    base.rect(0, 932, W, 7, {.001, .002, .004});
    for (int x = 0; x < W; x++) {
        base.at(x, 932) = ice * .94;
        base.at(x, 933) = teal * .51;
        base.at(x, 937) = gold * .72;
        if (x % 5 == 0)
            base.dot(x, 935, ice * .74);
        if (x % 112 == 8) {
            base.rect(x, 939, 8, 21, {.001, .004, .01});
            base.line(x, 939, x, 959, teal * .55);
        }
        if (x % 26 == 3) {
            base.line(x, 922, x, 932, ice * .1);
            base.glow(x, 922, .92, white * 3.1);
            base.glow(x, 922, 4, gold * .085);
        }
    }
    for (int i = 0; i < 120; i++)
        base.dot(r(0, W), r(954, 959), r() < .5 ? gold : ice);
}
struct P {
    float x, y;
};
P ascent(Shell s, float dt) {
    float u = dt / s.duration;
    return {mix(540 + (s.x - 540) * .61 - (s.x == 540 ? 44 : 0), s.x, u) +
                sinf(u * pi) * (s.x > 540 ? 18.f : -14.f) + 1.2f * sinf(15 * u),
            mix(948, s.y, u * (1.69 - .69 * u))};
}
void rocket(Img &m, Shell s, float dt, int seed) {
    Rand g{42000u + seed * 367u};
    if (dt > s.duration + 1.4)
        return;
    P p = ascent(s, dt);
    m.glow(ascent(s, 0).x, 950, 24, gold * (.25 * expf(-dt * 6)));
    for (int i = 0; i < 1650; i++) {
        float k = s.duration * g(), age = dt - k, life = g(.12, 1.27);
        if (age < 0 || age > life)
            continue;
        P a = ascent(s, k);
        float x = a.x + g(-1.4, 1.4) + age * g(-19, 19) + age * age * 5;
        float y = a.y + age * g(5, 76) + age * age * 45;
        float f = age / life;
        C c = blend(white, amber, sqrtf(f)) * ((.32 + 3 * sq(g())) * sq(1 - f));
        m.dot(x, y, c);
        m.dot(x, y + 1, c * .55);
    }
    if (dt > s.duration)
        return;
    P b = ascent(s, dt - .052);
    m.glow(p.x, p.y, 13, amber * .083);
    m.glow(p.x, p.y, 4, gold * .76);
    m.glint(p.x, p.y, 1.13, white * 3.8);
    m.line(p.x, p.y, b.x, b.y, white * 8);
    m.line(p.x - 1, p.y, b.x - 1, b.y, gold * 4);
    m.line(p.x + 1, p.y, b.x + 1, b.y, gold * 4);
}
// Project each shell in 3D, with drag, gravity and a trail of embers.
void explode(Img &m, Shell s, float t, int seed) {
    bool willow = s.kind == 1, peony = s.kind == 2, ring = s.kind == 3, small = s.kind == 4,
         finale = s.start >= 12.29;
    float dur = willow ? (finale ? 5.12f : 6.80f) : small ? 2.07f : 2.74f;
    if (t > dur + 1.35f)
        return;
    float radius = willow       ? (finale ? 495 : 473)
                   : small      ? 107
                   : ring       ? (finale ? 294 : 140)
                   : s.x == 540 ? 212
                                : 253;
    float drag = willow ? (finale ? 1.07f : .86f) : small ? 1.96f : 1.5f;
    float gravity = willow ? (finale ? 54 : 34) : small ? 36 : 28;
    float flash = expf(-t * (small ? 15 : 10));
    if (t < .77) {
        float z = small ? .45f : 1.f;
        m.glow(s.x, s.y, 145 * z, blend(s.color, white, .32) * (.25 * flash));
        m.glow(s.x, s.y, 57 * z, blend(s.color, white, .52) * (2 * flash));
        m.glow(s.x, s.y, 17 * z, white * (17 * flash));
        m.glint(s.x, s.y, 7 * z, white * flash * 14);
    }
    for (int i = 0; i < s.rays; i++) {
        Rand g{unsigned(785653 * seed + i * 237 + 4200)};
        float ang = i * 2.3999632f + g(-.05, .05);
        float z = 1 - 2 * (i + .5f) / s.rays;
        if (ring) {
            ang = 2 * pi * i / s.rays + g(-.013, .013);
            z = .25 * sinf(ang + .55);
        }
        float v = radius * sqrtf(max(0.f, 1 - z * z)) *
                  (ring     ? g(.965, 1.03)
                   : willow ? g(.88, 1.075)
                            : g(.76, 1.06));
        float vx = cosf(ang) * v, vy = sinf(ang) * v;
        float life = dur * (willow ? g(.66, 1.04) : g(.56, 1.07)), speed = drag * g(.87, 1.16);
        float grav = gravity * g(.83, 1.17), p = g(0, 6.28), w = g(-.68, 1.2),
              bright = g(.6, 1.42) * (1 + z * .33);
        if (t > life + 1.32f)
            continue;
        auto pos = [&](float k) -> P {
            float span = 1 - expf(-speed * k), dist = span / (1 - .052f * z * span),
                  fall = k - (1 - expf(-.41f * k)) / .41f;
            float sway = (willow ? 1.2f : .55f) * k * sinf(k * 2 + p);
            return {s.x + dist * vx + sway + w * sq(k) * .65f + fall * 4,
                    s.y + dist * vy + grav * fall * 2.1f + sway * .61f};
        };
        P a = pos(t);
        float age = t / life;
        C color = s.color;
        if (willow || small) {
            color = blend(amber, s.color, g(.42, 1));
            if (small)
                color = blend(color, white, g(.16, .79));
        } else if (peony && i % 6 == 0)
            color = white;
        if (ring && i % 2 == 0)
            color = blend(color, white, .34);
        float twinkle = .48 + .52 * sq(sinf(p * 15 + t * (7 + g() * 8)));
        float fade = smooth((1.03f - age) * 4.6f) * smooth((a.y < 900 ? 100.f : 955 - a.y) / 54);
        float power = bright * fade * mix(1, twinkle, sat(age * 1.6f));
        float hot = willow ? (.05 + .48f * sq(1 - sat(age * 2))) : small ? .46 : .04;
        C head = blend(color, white, hot);
        if (willow && age > .48) {
            head = blend(head, white, .52 * smooth((age - .48) * 3));
            power *= 1 + 1.27f * smooth((age - .48) * 3);
        }
        float size = willow ? 1.14 : small ? .8 : 1.37;
        if (power > .006 && a.y < 957) {
            P b = pos(max(0.f, t - .026f));
            m.line(a.x, a.y, b.x, b.y, head * power * (peony || ring ? 1.82 : 2.53));
            m.glow(a.x, a.y, size, head * (power * (willow ? 3.15f : 3.98f)));
            float gl = powf(max(0.f, sinf(t * (4 + g() * 5) + p * 107)), 18);
            if (gl > .15 && g() < (willow ? .89 : .47))
                m.glint(a.x, a.y, (.72 + gl * 1.05) * size,
                        blend(head, white, .58) * power * gl * 3);
        }
        // Spark shedding along individual trajectories, each with its own lifetime
        float rate = willow ? 58 : small ? 30 : 38;
        float tail = willow ? (.37f + 1.96f * smooth((t - .39f) * .36f)) : small ? .34f : .51f;
        int lo = max(0, int((t - tail) * rate)), hi = min(int(life * rate), int(t * rate));
        for (int j = lo; j <= hi; j++) {
            Rand h{unsigned(i * 8893 + 3509 * j + 85337 * seed)};
            float k = (j + h()) / rate, dt = t - k;
            float u = dt / (tail * h(.49, 1.05));
            if (u > 1 || u < 0)
                continue;
            P b = pos(k);
            float tx = b.x + h(-1, 1) * (.85 + dt * 2.32), ty = b.y + dt * h(1, 14) + sq(dt) * 3;
            float sparkle = h();
            float light = bright * sq(1 - u) * (.16 + 2.36 * sq(sparkle)) *
                          smooth((life - k) * 1.6f) * smooth((life + 1.32f - t) * 1.3f) *
                          smooth((956 - ty) * .023f);
            if (finale)
                light *= smooth((18 - s.start - t) * 1.65f);
            if (light < .005)
                continue;
            C co = blend(color, (willow || small) ? amber : color, u) * light;
            m.dot(tx, ty, co);
            m.dot(tx, ty + 1, co * .65);
            if (willow && sparkle > .963) {
                float bl = powf(sat(sinf(14 * t + 73 * sparkle + tx * .2)), 9);
                if (bl > .2)
                    m.glow(tx, ty, 1.1, white * bl * light * 1.3);
            }
            if (sparkle > .88) {
                m.dot(tx + 1, ty, co * .59);
                m.dot(tx - 1, ty, co * .59);
                m.dot(tx, ty - 1, co * .64);
            }
        }
    }
}
// Blur at six scales to give every spark a soft halo.
void bloom(Img &im) {
    vector<Img> q;
    q.reserve(6);
    for (int k = 0; k < 6; k++) {
        Img &b = k ? q.back() : im;
        q.emplace_back(b.w / 2, b.h / 2);
        Img &a = q.back();
        for (int y = 0; y < a.h; y++)
            for (int x = 0; x < a.w; x++) {
                int i = x * 2, j = y * 2;
                a.at(x, y) =
                    (b.at(i, j) + b.at(i + 1, j) + b.at(i, j + 1) + b.at(i + 1, j + 1)) * .25;
            }
        Img tmp(a.w, a.h);
        for (int y = 0; y < a.h; y++)
            for (int x = 0; x < a.w; x++) {
                tmp.at(x, y) = a.at(x, y) * .375 +
                               (a.at(max(x - 1, 0), y) + a.at(min(x + 1, a.w - 1), y)) * .25 +
                               (a.at(max(x - 2, 0), y) + a.at(min(x + 2, a.w - 1), y)) * .0625;
            }
        for (int y = 0; y < a.h; y++)
            for (int x = 0; x < a.w; x++) {
                a.at(x, y) = tmp.at(x, y) * .375 +
                             (tmp.at(x, max(y - 1, 0)) + tmp.at(x, min(y + 1, a.h - 1))) * .25 +
                             (tmp.at(x, max(y - 2, 0)) + tmp.at(x, min(y + 2, a.h - 1))) * .0625;
            }
    }
    for (int k = 5; k >= 0; k--) {
        Img &b = k ? q[k - 1] : im;
        Img &a = q[k];
        float weight = k == 0 ? .239f : .966f;
        for (int y = 0; y < b.h; y++) {
            int j = max(0, min(a.h - 2, (y - 1) / 2));
            float fy = sat(y * .5f - .25f - j);
            for (int x = 0; x < b.w; x++) {
                int i = max(0, min(a.w - 2, (x - 1) / 2));
                float fx = sat(x * .5f - .25f - i);
                b.at(x, y) += blend(blend(a.at(i, j), a.at(i + 1, j), fx),
                                    blend(a.at(i, j + 1), a.at(i + 1, j + 1), fx), fy) *
                              weight;
            }
        }
    }
}
// Sample the skyline through three overlapping fields of ripples.
void water(Img &m, float t) {
    C col[W] = {}, fog[W] = {};
    for (int y = 0; y < 891; y++)
        for (int x = 0; x < W; x++)
            col[x] += m.at(x, y) * (.0034f);
    for (int x = 0; x < W; x++)
        for (int i = -48; i <= 48; i++)
            fog[x] += col[clamp(x + i, 0, W - 1)] * ((49 - abs(i)) * (1.f / 2401));
    for (int y = R; y < H; y++) {
        float d = y - R, f = d / (H - R);
        for (int x = 0; x < W; x++) {
            float a = noise(x / (8 + 24 * f) + .76 * t, y * .61f + 1.56 * t);
            float b = noise(x / (4 + 12 * f) - .73 * t, y * 1.35f - t * .92f);
            float c = noise(x / (15 + 44 * f) - .47 * t, y * .31f + t * .85f);
            float n = (.51 * a + .32 * b + .17 * c);
            int u = clamp(int(x + (a - .5f) * (11 + 59 * f) + (c - .5f) * d * .38f), 0, W - 1);
            int v = clamp(
                int(R - 1 - abs(d * (.94f + (c - .5f) * 1.36f) + (n - .5f) * (45 + d * 3.9f))), 0,
                R - 1);
            float glitter = .012 + sq(sat((n - .46f) * 3.6f)) * 2.7f;
            float bright = (1 - .71 * f) * (.058 + 1.47 * sq(b));
            C l = m.at(u, v) * bright + (col[u] * .21 + fog[x] * .79) * glitter * (.25 + .64 * f);
            l += C{.00036, .00173, .0044} * (.5f + a);
            m.at(x, y) = l;
        }
    }
}
unsigned char tone(float a) { return (unsigned char)(255.0f * sqrtf(a / (.92f + a)) + .5f); }
API void setup(const char *timeline) { init(timeline); }
API void frame(float t, unsigned char *dst) {
    Img m = base;
    for (Star a : stars) {
        float k = (.66 + .34 * sinf(a.phase * 12 + t * (1.1 + a.phase * .39)));
        C c = blend(ice, white, a.phase / 9) * a.s * k;
        if (a.s > .594)
            m.glint(a.x, a.y, .5, c * .74);
        else
            m.dot(a.x, a.y, c * 1.32);
    }
    for (int i = 0; i < 27; i++) {
        float x = fmodf(458 * i + 35 * t + 52, 1080);
        if (i % 2 == 0)
            x = W - x;
        m.glow(x, 930, .89, i % 2 ? white * 1.7 : red * 1.6);
    }
    for (int j = 0; j < (int)show.size(); j++) {
        auto s = show[j];
        float dt = t - s.start;
        if (dt < -.00001)
            continue;
        if (!s.kind)
            rocket(m, s, max(0.f, dt), j + 1);
        else
            explode(m, s, max(0.f, dt), j + 1);
    }
    water(m, t);
    bloom(m);
    for (int y = 0; y < H; y++) {
        float f = sq(smooth((H - y) * .018f));
        for (int x = 0; x < W; x++) {
            C c = m.at(x, y) * f;
            *dst++ = max(5, int(tone(c.r)));
            *dst++ = max(8, int(tone(c.g)));
            *dst++ = max(15, int(tone(c.b)));
        }
    }
}
