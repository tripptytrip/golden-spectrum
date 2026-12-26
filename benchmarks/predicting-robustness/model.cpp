// Propagate a nominal orbit with directional coefficients, or a chosen set
// of initial directions. No catalogue rendering in the variation calculation.
#include "../three-body-directions/sitnikov.cpp"

namespace {
constexpr int degree = 5;
using Series = std::array<double, degree + 1>;

void advance(Series &z, Series &v, const Kick &k) {
    for (int j = 0; j <= degree; ++j)
        z[j] += k.before * v[j];
    Series u{}, q{};
    for (int j = 0; j <= degree; ++j)
        for (int i = 0; i <= j; ++i)
            u[j] += z[i] * z[j - i];
    u[0] += k.r2;
    q[0] = k.weight / (u[0] * std::sqrt(u[0]));
    // For q proportional to u^(-3/2), compare coefficients in 2u q' = -3q u'.
    for (int j = 1; j <= degree; ++j) {
        for (int i = 1; i <= j; ++i)
            q[j] -= (1. + .5 * i / j) * u[i] * q[j - i];
        q[j] /= u[0];
    }
    for (int j = 0; j <= degree; ++j) {
        double p = 0;
        for (int i = 0; i <= j; ++i)
            p += z[i] * q[j - i];
        v[j] -= p;
    }
    for (int j = 0; j <= degree; ++j)
        z[j] += k.before * v[j];
}
} // namespace

extern "C" void variations(int steps, int jobs, const double *grid, int count, const double *angle,
                           int nd, double *out) {
#pragma omp parallel for num_threads(jobs) schedule(dynamic, 1)
    for (int i = 0; i < count; i++) {
        const auto *p = grid + 4 * i;
        auto kicks = sequence(steps, p[0], p[1]);
        for (int h = 0; h < 4; h++)
            for (int j = 0; j < nd; j++) {
                int b = (4 * i + h) * nd + j;
                double th = angle[b];
                Series z{p[2], std::cos(th)}, v{p[3], std::sin(th)};
                for (int t = 0; t < (1 << h); t++)
                    for (const auto &k : kicks)
                        advance(z, v, k);
                for (int r = 0; r <= degree; r++) {
                    out[(b * (degree + 1) + r) * 2] = z[r];
                    out[(b * (degree + 1) + r) * 2 + 1] = v[r];
                }
            }
    }
}

extern "C" void rays(int steps, int jobs, const double *grid, int count, const double *angles,
                     int size, const double *radii, int nr, double *out) {
#pragma omp parallel for num_threads(jobs) schedule(dynamic, 1)
    for (int i = 0; i < count; i++) {
        auto p = grid + 4 * i;
        auto kicks = sequence(steps, p[0], p[1]);
        int width = size * nr;
        std::vector<double> pos(width), vel(width);
        for (int h = 0; h < 4; h++) {
            for (int r = 0; r < nr; r++)
                for (int j = 0; j < size; j++) {
                    const double th = angles[(i * 4 + h) * size + j];
                    pos[r * size + j] = p[2] + radii[r] * std::cos(th);
                    vel[r * size + j] = p[3] + radii[r] * std::sin(th);
                }
            double *z = pos.data(), *v = vel.data();
            for (int t = 0; t < (1 << h); t++)
                for (const auto &k : kicks) {
#pragma omp simd
                    for (int j = 0; j < width; j++) {
                        double w = z[j] + k.before * v[j], u = k.r2 + w * w;
                        v[j] -= k.weight * w / (u * std::sqrt(u));
                        z[j] = w + k.before * v[j];
                    }
                }
            for (int j = 0; j < width; j++) {
                auto loc = 2 * ((i * 4 + h) * width + j);
                out[loc] = z[j];
                out[loc + 1] = v[j];
            }
        }
    }
}
