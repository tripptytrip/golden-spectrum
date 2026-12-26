// For finite A and B, dist(conv A, conv B) is dist(0,conv A + conv(-B)).
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
namespace {
struct P {
    double x, y;
    P operator+(P b) const { return {x + b.x, y + b.y}; }
    P operator-(P b) const { return {x - b.x, y - b.y}; }
    P operator*(double s) const { return {x * s, y * s}; }
    bool operator<(P b) const { return y != b.y ? y < b.y : x < b.x; }
    double dot(P b) const { return x * b.x + y * b.y; }
    double cross(P b) const { return x * b.y - y * b.x; }
};
using Hull = std::vector<P>;
Hull hull(const double *z, const int *idx, int n, double sign) {
    Hull points;
    points.reserve(n);
    const P origin{z[0], z[1]};
    for (int i = 0; i < n; i++) {
        auto p = z + 2 * idx[i];
        points.push_back((P{p[0], p[1]} - origin) * sign);
    }
    std::sort(points.begin(), points.end());
    Hull h;
    h.reserve(n + 1);
    for (int pass = 0; pass < 2; pass++) {
        int floor = int(h.size());
        for (auto p : points) {
            while (int(h.size()) > floor + 1 &&
                   (h.back() - h[h.size() - 2]).cross(p - h.back()) <= 0)
                h.pop_back();
            h.push_back(p);
        }
        h.pop_back();
        std::reverse(points.begin(), points.end());
    }
    return h;
}
int quadrant(P e) { return (e.y > 0 || (e.y == 0 && e.x > 0)) ? 0 : 1; }
} // namespace
extern "C" double distance_half(const double *z, const int *idx, int split, int n, double *out) {
    auto a = hull(z, idx, split, 1), b = hull(z, idx + split, n - split, -1);
    size_t i = 0, j = 0;
    const auto na = a.size(), nb = b.size();
    // If both hulls reduce to parallel segments, the difference is a
    // segment. It has no outward faces when it lies on a line through zero.
    if (na == 2 && nb == 2 && (a[1] - a[0]).cross(b[1] - b[0]) == 0) {
        const P x = a[0] + b[0], e = (a[1] + b[1]) - x;
        double l = e.dot(e);
        const P closest = x + e * (l > 0 ? std::clamp(-x.dot(e) / l, 0., 1.) : 0.);
        double d = std::hypot(closest.x, closest.y);
        out[0] = d > 0 ? closest.x / d : 0;
        out[1] = d > 0 ? closest.y / d : 0;
        return d / 2;
    }
    double best = INFINITY;
    P axis{};
    bool outside = false;
    while (i < na || j < nb) {
        P x = a[i % na] + b[j % nb];
        P ea = a[(i + 1) % na] - a[i % na], eb = b[(j + 1) % nb] - b[j % nb];
        if (j == nb)
            ++i;
        else if (i == na)
            ++j;
        else if (quadrant(ea) != quadrant(eb)) {
            if (quadrant(ea) < quadrant(eb))
                ++i;
            else
                ++j;
        } else {
            double cross = ea.cross(eb);
            if (cross >= 0)
                ++i;
            if (cross <= 0)
                ++j;
        }
        P y = a[i % na] + b[j % nb], e = y - x;
        if (x.cross(y) >= 0)
            continue;
        outside = true;
        const double l = e.dot(e);
        if (l == 0)
            continue;
        const double t = -x.dot(e) / l;
        P u;
        double d;
        if (t > 0 && t < 1) {
            const double v = std::sqrt(l);
            u = P{-e.y / v, e.x / v};
            d = x.dot(u);
        } else {
            u = t <= 0 ? x : y;
            d = std::sqrt(u.dot(u));
            if (d > 0)
                u = u * (1 / d);
        }
        if (d < best) {
            axis = u;
            best = d;
        }
    }
    if (!outside || !(best > 0) || !std::isfinite(best)) {
        out[0] = out[1] = 0;
        return 0;
    }
    out[0] = axis.x;
    out[1] = axis.y;
    return best * .5;
}
