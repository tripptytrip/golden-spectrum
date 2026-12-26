// Reuse the previous physical integrator only in data preparation.
#include "../three-body-directions/sitnikov.cpp"
extern "C" void short_run(int steps, int n, int jobs, const double *input, int count,
                          const double *radii, int nr, double *frames) {
#pragma omp parallel for schedule(dynamic, 1) num_threads(jobs)
    for (int i = 0; i < count; i++) {
        auto p = input + 4 * i;
        auto list = sequence(steps, p[0], p[1]);
        for (int r = 0; r < nr; r++)
            for (int j = 0; j < n; j++) {
                double th = (2 * pi * j) / n;
                double z = p[2] + radii[r] * std::cos(th);
                double v = p[3] + radii[r] * std::sin(th);
                for (int k = 0; k < 9 * (steps / 8); k++) {
                    const auto &kick = list[k];
                    z += kick.before * v;
                    double w = kick.r2 + z * z;
                    v -= kick.weight * z / (w * std::sqrt(w));
                    z += kick.before * v;
                }
                const int q = ((i * nr + r) * n + j) * 2;
                frames[q] = z;
                frames[q + 1] = v;
            }
    }
}
