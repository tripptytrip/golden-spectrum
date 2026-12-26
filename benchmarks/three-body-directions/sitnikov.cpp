// 6th order symmetric composition for the force from two orbiting stars.
// Drift advances (z,t). During a kick only v and its derivatives change.
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

namespace {
constexpr double pi = 3.14159265358979323846;
struct Kick {
    double before, weight, r2;
};

std::vector<Kick> sequence(int steps, double e, double phase) {
    const auto a = 1 / (2 - std::cbrt(2.)), b = 1 / (2 - std::pow(2., .2));
    const double dt = 2 * pi / steps;
    std::vector<Kick> all;
    // The two triple jumps cancel the cubic and quintic terms in turn.
    for (int j = 0; j < steps; j++) {
        double t = phase + dt * j;
        for (double w : {b, 1 - 2 * b, b})
            for (double u : {a, 1 - 2 * a, a}) {
                const double h = dt * w * u;
                double m = t + h * .5, E = m;
                for (int k = 0; k < 7; k++)
                    E -= (E - e * std::sin(E) - m) / (1 - e * std::cos(E));
                double r = .5 * (1 - e * std::cos(E));
                all.push_back({h * .5, h, r * r});
                t += h;
            }
    }
    return all;
}

struct Path {
    double z, v, a = 1, b = 0, c = 0, d = 1, bound = 0;
};

void centre(Path &x, Kick k) {
    x.z += k.before * x.v;
    x.a += k.before * x.c;
    x.b += k.before * x.d;
    double u = k.r2 + x.z * x.z, f = k.weight / (u * std::sqrt(u));
    double df = f * (2 * x.z * x.z - k.r2) / u;
    x.v -= f * x.z;
    x.c += df * x.a;
    x.d += df * x.b;
    x.z += k.before * x.v;
    x.a += k.before * x.c;
    x.b += k.before * x.d;
}
} // namespace

// No coupling between simulations. Directions stored in adjacent slots.
extern "C" void integrate(int steps, int n, int jobs, double shift, int until, const double *inputs,
                          int count, const double *radii, int nr, double *nominal, double *cloud) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int i = 0; i < count; i++) {
        const double *p = inputs + 4 * i;
        const auto kicks = sequence(steps, p[0], p[1]);
        Path x{p[2], p[3]};
        std::vector<double> pos(n * nr), vel(n * nr);
        for (int r = 0; r < nr; r++)
            for (int j = 0; j < n; j++) {
                double th = (2 * pi * (j + shift)) / n;
                pos[r * n + j] = p[2] + radii[r] * std::cos(th);
                vel[r * n + j] = p[3] + radii[r] * std::sin(th);
            }
        double *z = pos.data(), *v = vel.data();
        int frame = 0;
        for (int cycle = 1; cycle <= until; cycle++) {
            int sub = 0;
            for (auto k : kicks) {
                centre(x, k);
                if (++sub % 9 == 0)
                    x.bound = std::max(x.bound, std::abs(x.z));
#pragma omp simd
                for (int j = 0; j < n * nr; j++) {
                    double y = z[j] + k.before * v[j];
                    double t = k.r2 + y * y;
                    double u = v[j] - k.weight * y / (t * std::sqrt(t));
                    z[j] = y + k.before * u;
                    v[j] = u;
                }
            }
            if ((cycle & (cycle - 1)) != 0)
                continue;
            double *out = nominal + (i * 4 + frame) * 7;
            int j = 0;
            for (double value : {x.z, x.v, x.a, x.b, x.c, x.d, x.bound})
                out[j++] = value;
            for (int r = 0; r < nr; r++)
                for (int q = 0; q < n; q++) {
                    auto loc = (((i * nr + r) * 4 + frame) * n + q) * 2;
                    cloud[loc] = z[r * n + q];
                    cloud[loc + 1] = v[r * n + q];
                }
            frame++;
        }
    }
}

// Track the centres only. The common rescaling preserves the matrix direction.
extern "C" void rates(int steps, int jobs, const double *inputs, int count, double *result) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int i = 0; i < count; i++) {
        const double *p = inputs + 4 * i;
        const auto kicks = sequence(steps, p[0], p[1]);
        Path x{p[2], p[3]};
        double log_scale = 0;
        int frame = 0;
        for (int cycle = 1; cycle <= 64; cycle++) {
            int sub = 0;
            for (auto k : kicks) {
                centre(x, k);
                if (++sub % 9 == 0)
                    x.bound = std::max(x.bound, std::abs(x.z));
            }
            double norm = std::sqrt(x.a * x.a + x.b * x.b + x.c * x.c + x.d * x.d);
            x.a /= norm;
            x.b /= norm;
            x.c /= norm;
            x.d /= norm;
            log_scale += std::log(norm);
            if (cycle < 8 || (cycle & (cycle - 1)))
                continue;
            double *out = result + (i * 4 + frame) * 7;
            int j = 0;
            for (double value : {x.a, x.b, x.c, x.d, log_scale, x.bound, x.z})
                out[j++] = value;
            frame++;
        }
    }
}
