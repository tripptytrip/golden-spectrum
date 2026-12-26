// Independent binary128 Taylor check on the four most step-sensitive centres.
// Exact decimal initial speeds and eccentricities. Start at binary apoapsis.
// Build with g++ -std=gnu++17 -O3 -fopenmp extended.cpp -lquadmath -o /tmp/check64
#include <array>
#include <iomanip>
#include <iostream>
#include <quadmath.h>
#include <vector>

using F = __float128;
constexpr int order = 42;
using Series = std::array<F, order + 1>;

F mul(const Series &a, const Series &b, int n) {
    F x = 0;
    for (int j = 0; j <= n; j++)
        x += a[j] * b[n - j];
    return x;
}

struct Step {
    Series w, r2;
};

Step coefficients(int i, F ecc, F h) {
    Series w{}, s{}, r2{};
    // E starts at pi. w=dt/dE=1-e cos E, r=w/2. Work in units of one step.
    w[0] = ecc * cosq(i * h);
    s[0] = ecc * sinq(i * h);
    for (int k = 1; k <= order; k++) {
        w[k] = -s[k - 1] * h / k;
        s[k] = w[k - 1] * h / k;
    }
    w[0] += 1;
    for (int k = 0; k <= order; k++)
        r2[k] = mul(w, w, k) / 4;
    return {w, r2};
}

using State = std::array<F, 6>;
void advance(State &q, const Step &step, const Series &factor) {
    Series z, v, b, c, d, f, u, p, s, force, deriv;
    z[0] = q[0];
    v[0] = q[1];
    b[0] = q[2];
    c[0] = q[3];
    d[0] = q[4];
    f[0] = q[5];
    const Series &w = step.w;
    for (int k = 0; k < order; k++) {
        u[k] = mul(z, z, k) + step.r2[k];
        // p=u^(-5/2), 2u p' + 5u'p=0.
        if (!k)
            p[0] = 1 / (u[0] * u[0] * sqrtq(u[0]));
        else {
            F acc = 0;
            for (int a = 1; a <= k; a++)
                acc += (2 * k + 3 * a) * u[a] * p[k - a];
            p[k] = -acc / (2 * k * u[0]);
        }
        s[k] = mul(w, p, k);
        force[k] = -mul(s, u, k);
        deriv[k] = -2 * force[k] - 3 * mul(s, step.r2, k);
        F r = factor[k];
        z[k + 1] = r * mul(w, v, k);
        v[k + 1] = r * mul(force, z, k);
        b[k + 1] = r * mul(w, d, k);
        c[k + 1] = r * mul(w, f, k);
        d[k + 1] = r * mul(deriv, b, k);
        f[k + 1] = r * mul(deriv, c, k);
    }
    q = {};
    for (int k = order; k >= 0; k--) {
        q[0] += z[k];
        q[1] += v[k];
        q[2] += b[k];
        q[3] += c[k];
        q[4] += d[k];
        q[5] += f[k];
    }
}

void check(int id, int steps) {
    F e = F(id < 144 ? 20 : 35) / 100, v = F(45 + 5 * (id % 24)) / 100;
    F h = 2 * acosq(-1) / steps;
    std::vector<Step> table;
    for (int j = 0; j < steps; j++)
        table.push_back(coefficients(j, e, h));
    Series factor{};
    for (int i = 0; i < order; i++)
        factor[i] = h / (i + 1);
    State q = {0, v, 1, 0, 0, 1};
    for (int orbit = 1; orbit <= 64; orbit++) {
        for (const Step &t : table)
            advance(q, t, factor);
        if (orbit < 8 || (orbit & (orbit - 1)))
            continue;
        F norm = (hypotq(q[2] + q[5], q[3] - q[4]) + hypotq(q[2] - q[5], q[3] + q[4])) / 2;
#pragma omp critical
        std::cout << id << " " << steps << " " << orbit << " " << double(q[0]) << " "
                  << double(logq(norm) / orbit) << std::endl;
    }
}

int main() {
    int id[] = {139, 143, 185, 190};
    std::cout << std::setprecision(16);
#pragma omp parallel for num_threads(8)
    for (int i = 0; i < 8; i++)
        check(id[i % 4], i < 4 ? 192 : 288);
}
