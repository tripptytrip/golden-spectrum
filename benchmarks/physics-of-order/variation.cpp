// Follow one centre, two tangent directions and four independent cubic coefficients.
#include "../three-body-directions/sitnikov.cpp"

extern "C" void trace_cubic(int steps, int jobs, const double *grid, int count, double *out) {
#pragma omp parallel for num_threads(jobs) schedule(dynamic, 1)
    for (int i = 0; i < count; i++) {
        const auto p = grid + 4 * i;
        const auto kicks = sequence(steps, p[0], p[1]);
        Path x{p[2], p[3]};
        double t0 = 0, t1 = 0, t2 = 0, t3 = 0;
        int frame = 0;
        for (int t = 1; t <= 8; t++) {
            for (const auto &k : kicks) {
                const double z = x.z + k.before * x.v;
                const double a = x.a + k.before * x.c;
                const double b = x.b + k.before * x.d;
                const double u = k.r2 + z * z;
                const double w =
                    k.weight * 3 * z * (3 * k.r2 - 2 * z * z) / (u * u * u * std::sqrt(u));
                t0 += w * a * a * a;
                t1 += w * a * a * b;
                t2 += w * a * b * b;
                t3 += w * b * b * b;
                centre(x, k);
            }
            if ((t & (t - 1)) == 0) {
                double *dest = out + ((i * 4 + frame++) * 10);
                for (double q : {x.z, x.v, x.a, x.b, x.c, x.d, t0, t1, t2, t3})
                    *dest++ = q;
            }
        }
    }
}
