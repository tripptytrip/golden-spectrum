// Alternative accelerations for the small third body, binary orbit prescribed.
// Reuse only the time stepping and Kepler schedule of the reference study.
#include "../three-body-directions/sitnikov.cpp"

extern "C" void bodies(int steps, int jobs, int n, double offset, const double *grid, int nc,
                       const double *radii, int nr, const double *params, int np, double *out) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int item = 0; item < nc * np; item++) {
        const double *p = grid + 4 * (item / np);
        const double *d = params + 8 * (item % np);
        const double e = p[0] + d[4] * (1. - p[0]);
        auto kicks = sequence(steps, e, p[1]);
        int nall = n * nr;
        std::vector<double> pos(nall), vel(nall);
        for (int r = 0; r < nr; r++)
            for (int j = 0; j < n; j++) {
                const double angle = (2 * pi * (j + offset)) / n;
                pos[r * n + j] = p[2] + radii[r] * std::cos(angle);
                vel[r * n + j] = p[3] + radii[r] * std::sin(angle);
            }
        std::vector<double> factor;
        double m = p[1];
        for (auto k : kicks) {
            m += k.before;
            factor.push_back(1. + d[0] + d[2] * std::cos(m) + d[3] * std::sin(m) +
                             d[5] * std::cos(2 * m) + d[6] * std::sin(2 * m));
            m += k.before;
        }
        const double b = d[1] - d[0];
        auto z = pos.data(), v = vel.data();
        int h = 0;
        for (int cycle = 1; cycle <= 8; cycle++) {
            size_t idx = 0;
            for (auto k : kicks) {
                const double a = factor[idx++];
#pragma omp simd
                for (int j = 0; j < nall; j++) {
                    double y = z[j] + k.before * v[j];
                    double u = k.r2 + y * y;
                    const double s = y * y / u;
                    v[j] -= k.weight * y * (a + b * s + d[7] * (1. - 8. * s * (1. - s))) /
                            (u * std::sqrt(u));
                    z[j] = y + k.before * v[j];
                }
            }
            if (cycle & (cycle - 1))
                continue;
            for (int j = 0; j < nall; j++) {
                auto ix = (((((item / np) * nr + j / n) * 4 + h) * np + item % np) * n + j % n) * 2;
                out[ix] = z[j];
                out[ix + 1] = v[j];
            }
            h++;
        }
    }
}

// At unit total weight, gap is a concave piecewise linear function on each
// half-axis. Use the slope of any active line to bracket a maximiser.
extern "C" void calibrate(const double *lo, const double *hi, const double *v, int models,
                          int count, double *out) {
    for (int id = 0; id < count; id++) {
        const double *h = v + models * id;
        double best = -INFINITY, gain = 0., cut = 0.;
        for (double sign : {1., -1.}) {
            double l = 0., r = 1.;
            for (int iter = 0; iter < 52; iter++) {
                const double a = iter == 0 ? 0. : (l + r) * .5;
                int j = 0, k = 0;
                double top = INFINITY, bot = -INFINITY;
                for (int i = 0; i < models; i++) {
                    double u = (1. - a) * hi[i] - a * sign * h[i];
                    double w = (1. - a) * lo[i] - a * sign * h[i];
                    if (u < top) {
                        top = u;
                        j = i;
                    }
                    if (w > bot) {
                        bot = w;
                        k = i;
                    }
                }
                double m = (top - bot) * .5;
                if (m > best) {
                    best = m;
                    gain = a * sign;
                    cut = (top + bot) * .5;
                }
                double slope = lo[k] - hi[j] + sign * (h[k] - h[j]);
                if (slope <= 0.) {
                    if (iter == 0)
                        break;
                    r = a;
                } else
                    l = a;
            }
        }
        out[3 * id] = best;
        out[3 * id + 1] = gain;
        out[3 * id + 2] = cut;
    }
}

// A quarter-period map has a 2 by 2 Jacobian and a 2 by 1 forcing response.
// Composition in reverse time gives one sensitivity per quarter.
extern "C" void linearise(int steps, int jobs, int n, double offset, const double *grid, int nc,
                          const double *radii, int nr, double *out) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int i = 0; i < nc; i++) {
        const double *p = grid + 4 * i;
        auto kicks = sequence(steps, p[0], p[1]);
        const int m = n * nr, block = steps * 9 / 4;
        std::vector<double> vec(8 * m);
        auto z = vec.data(), v = z + m, a = v + m, b = a + m, c = b + m, d = c + m, g = d + m,
             h = g + m;
        for (int j = 0; j < m; j++) {
            const double angle = (2 * pi * (j % n + offset)) / n;
            z[j] = p[2] + radii[j / n] * std::cos(angle);
            v[j] = p[3] + radii[j / n] * std::sin(angle);
        }
        for (int q = 0; q < 32; q++) {
            for (int j = 0; j < m; j++) {
                a[j] = d[j] = 1.;
                b[j] = c[j] = g[j] = h[j] = 0.;
            }
            for (int r = 0; r < block; r++) {
                auto k = kicks[(q % 4) * block + r];
#pragma omp simd
                for (int j = 0; j < m; j++) {
                    double y = z[j] + k.before * v[j];
                    double u = k.r2 + y * y;
                    double f = k.weight / (u * std::sqrt(u)), df = f * (2 * y * y - k.r2) / u;
                    double u1 = a[j] + k.before * c[j], u2 = b[j] + k.before * d[j],
                           u3 = g[j] + k.before * h[j];
                    c[j] += df * u1;
                    d[j] += df * u2;
                    h[j] += df * u3 - f * y;
                    v[j] -= k.weight * y / (u * std::sqrt(u));
                    a[j] = u1 + k.before * c[j];
                    b[j] = u2 + k.before * d[j];
                    g[j] = u3 + k.before * h[j];
                    z[j] = y + k.before * v[j];
                }
            }
            for (int j = 0; j < m; j++) {
                double *dest = out + (((i * nr + j / n) * 32 + q) * n + j % n) * 6;
                dest[0] = a[j];
                dest[1] = b[j];
                dest[2] = g[j];
                dest[3] = c[j];
                dest[4] = d[j];
                dest[5] = h[j];
            }
        }
    }
}

// For each reference, compute the robust lower and upper class projections
// over all shared linearised quarter histories.
extern "C" void offsets(const double *y, const double *dx, int n, int d, int start, double *out) {
    for (int r = 0; r < n; r++) {
        double lo = -INFINITY, hi = INFINITY;
        for (int j = 0; j < n; j++) {
            bool yes = (j - start + n) % n < n / 2;
            const double centre = y[j] - y[r];
            double amount = 0.;
#pragma omp simd reduction(+ : amount)
            for (int k = 0; k < d; k++)
                amount += std::abs(dx[j * d + k] - dx[r * d + k]);
            if (yes)
                hi = std::min(hi, centre - amount);
            else
                lo = std::max(lo, centre + amount);
        }
        out[2 * r] = lo;
        out[2 * r + 1] = hi;
    }
}

// Test one preselected sequence of fractional changes per setting, restarting
// the force coefficient at each quarter, including all extrapolation stages.
extern "C" void histories(int steps, int jobs, int n, double offset, const double *grid, int nc,
                          const double *radii, int nr, const double *err, double *out) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int i = 0; i < nc; i++) {
        const double *p = grid + 4 * i;
        auto kicks = sequence(steps, p[0], p[1]);
        std::vector<double> pos(n), vel(n);
        auto z = pos.data(), v = vel.data();
        const int block = steps * 9 / 4;
        for (int h = 0; h < 4 * nr; h++) {
            int id = i * 4 * nr + h;
            for (int j = 0; j < n; j++) {
                const double angle = (2 * pi * (j + offset)) / n;
                z[j] = p[2] + radii[h / 4] * std::cos(angle);
                v[j] = p[3] + radii[h / 4] * std::sin(angle);
            }
            for (int q = 0; q < (4 << (h % 4)); q++) {
                const double factor = 1. + err[32 * id + q];
                for (int r = 0; r < block; r++) {
                    auto k = kicks[(q % 4) * block + r];
#pragma omp simd
                    for (int j = 0; j < n; j++) {
                        double y = z[j] + k.before * v[j], u = k.r2 + y * y;
                        v[j] -= k.weight * y * factor / (u * std::sqrt(u));
                        z[j] = y + k.before * v[j];
                    }
                }
            }
            for (int j = 0; j < n; j++) {
                out[(id * n + j) * 2] = z[j];
                out[(id * n + j) * 2 + 1] = v[j];
            }
        }
    }
}
