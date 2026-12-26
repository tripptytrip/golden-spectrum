// Equal masses in the plane, with two columns for velocity perturbations.
// Positions use the inertial centre-of-mass frame.
#include <algorithm>
#include <array>
#include <cmath>

namespace {
constexpr double pi = 3.14159265358979323846, T = 6.32591398;
struct Vec {
    double x = 0, y = 0;
    Vec operator+(Vec b) const { return {x + b.x, y + b.y}; }
    Vec operator-(Vec b) const { return {x - b.x, y - b.y}; }
    Vec operator*(double a) const { return {x * a, y * a}; }
    double dot(Vec b) const { return x * b.x + y * b.y; }
};
using Triple = std::array<Vec, 3>;
struct System {
    Triple q{}, v{};
    void drift(double h) {
        for (int i = 0; i < 3; i++)
            q[i] = q[i] + v[i] * h;
    }
    void kick(int i, int j, Vec a) {
        v[i] = v[i] + a;
        v[j] = v[j] - a;
    }
};

template <int D> void integrate(std::array<System, D> &x, double dt, double &minimum) {
    const double a = 1 / (2 - std::cbrt(2.)), b = 1 / (2 - std::pow(2., .2));
    for (double w : {b, 1 - 2 * b, b})
        for (double u : {a, 1 - 2 * a, a}) {
            const double h = dt * w * u;
            for (auto &sys : x)
                sys.drift(.5 * h);
            for (int i = 0; i < 2; i++)
                for (int j = i + 1; j < 3; j++) {
                    Vec d = x[0].q[j] - x[0].q[i];
                    double r2 = d.dot(d), f = h / (r2 * std::sqrt(r2));
                    minimum = std::min(minimum, r2);
                    x[0].kick(i, j, d * f);
                    for (int k = 1; k < D; k++) {
                        Vec delta = x[k].q[j] - x[k].q[i];
                        x[k].kick(i, j, (delta - d * (3 * d.dot(delta) / r2)) * f);
                    }
                }
            for (auto &sys : x)
                sys.drift(.5 * h);
        }
}

Triple velocities(Vec u) {
    Vec w = u * (1 / std::sqrt(6.));
    return {w * (-1), w * (-1), w * 2};
}
} // namespace

// All steps are commensurate with the 48 phases and quarter-period deadlines per period.
extern "C" double eight(int steps, int n, int jobs, int nr, const double *radii, double shift,
                        double *base, double *deriv, double *cloud) {
    std::array<System, 24> starts;
    std::array<System, 1> orbit{};
    Vec qa{.97000436, -.24308753}, vc{-.93240737, -.86473146};
    orbit[0].q = {qa, qa * (-1), Vec{}};
    orbit[0].v = {vc * (-.5), vc * (-.5), vc};
    double minimum = 10;
    for (int j = 0; j < steps / 2; j++) {
        if (j % (steps / 48) == 0)
            starts[j / (steps / 48)] = orbit[0];
        integrate<1>(orbit, T / steps, minimum);
    }
#pragma omp parallel for reduction(min : minimum) num_threads(jobs) schedule(dynamic, 8)
    for (int index = 0; index < 24 * (n * nr + 1); index++) {
        int row = index / (n * nr + 1), sample = index % (n * nr + 1) - 1;
        System s = starts[row];
        Vec e = s.q[1] - s.q[0];
        e = e * (1 / std::sqrt(e.dot(e)));
        Vec f{-e.y, e.x};
        std::array<System, 3> nominal{s, System{}, System{}};
        nominal[1].v = velocities(e);
        nominal[2].v = velocities(f);
        if (sample >= 0) {
            double a = 2 * pi * (sample % n + shift) / n;
            Triple u = velocities((e * std::cos(a) + f * std::sin(a)) * radii[sample / n]);
            for (int k = 0; k < 3; k++)
                s.v[k] = s.v[k] + u[k];
        }
        std::array<System, 1> state{s};
        int t = 0;
        for (int j = 1; j <= steps; j++) {
            if (sample < 0)
                integrate<3>(nominal, T / steps, minimum);
            else
                integrate<1>(state, T / steps, minimum);
            if (j == steps / 4 || j == steps / 2 || j == steps) {
                for (int k = 0; k < 3; k++) {
                    if (sample < 0) {
                        int loc = (row * 3 + t) * 6 + 2 * k;
                        base[loc] = nominal[0].q[k].x;
                        base[loc + 1] = nominal[0].q[k].y;
                        for (int d = 0; d < 2; d++) {
                            deriv[loc * 2 + d] = nominal[1 + d].q[k].x;
                            deriv[(loc + 1) * 2 + d] = nominal[1 + d].q[k].y;
                        }
                    } else {
                        int loc = (((row * nr + sample / n) * 3 + t) * n + sample % n) * 6 + 2 * k;
                        cloud[loc] = state[0].q[k].x;
                        cloud[loc + 1] = state[0].q[k].y;
                    }
                }
                ++t;
            }
        }
    }
    return std::sqrt(minimum);
}
