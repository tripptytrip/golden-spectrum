// Derivative check by one complex step in the non-linear equation. No
// Jacobians, quarter response maps or backward accumulation.
#include "../three-body-directions/sitnikov.cpp"
#include <complex>
extern "C" void imaginary(int steps, int n, double offset, const double *grid, int nc,
                          const double *radii, int nr, const double *u, double *out) {
    using C = std::complex<double>;
    constexpr double h = 1.e-24;
#pragma omp parallel for schedule(dynamic, 1) num_threads(12)
    for (int i = 0; i < nc * nr * 4; i++) {
        const auto p = grid + 4 * (i / (4 * nr));
        const auto kicks = sequence(steps, p[0], p[1]);
        const double r = radii[(i / 4) % nr];
        for (int j = 0; j < n; j++) {
            const double th = 2 * pi * (j + offset) / n;
            C z = p[2] + r * std::cos(th), v = p[3] + r * std::sin(th);
            for (int q = 0; q < (4 << (i % 4)); q++) {
                const C strength(1., h * u[32 * i + q]);
                for (int k = 0; k < steps * 9 / 4; k++) {
                    const auto a = kicks[(q % 4) * (steps * 9 / 4) + k];
                    z += a.before * v;
                    C square = z * z + a.r2;
                    v -= a.weight * z * strength / (square * std::sqrt(square));
                    z += a.before * v;
                }
            }
            out[(i * n + j) * 2] = z.imag() / h;
            out[(i * n + j) * 2 + 1] = v.imag() / h;
        }
    }
}
