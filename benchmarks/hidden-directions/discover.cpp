// Balanced linear thresholds in two observed coordinates, followed by a
// learned local response and a generic test for unexplained variation.
// No oscillator, positions on the input ring or target hierarchy here.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <set>
#include <vector>

using Word = uint64_t;
using Bits = std::vector<Word>;
using Bank = std::vector<Bits>;
using Seen = std::set<Bits>;

namespace {
struct Ray {
    double x, y, angle;
    int id;
};
Word mask(int n) { return n % 64 ? (Word(1) << (n % 64)) - 1 : ~Word(0); }
void flip(Bits &b, int j) { b[j / 64] ^= Word(1) << (j % 64); }
void standard(Bits &b, int n) {
    if (b[0] & 1) {
        for (Word &a : b)
            a = ~a;
        b.back() &= mask(n);
    }
}

// Pivot a separating line through each observation. A balanced split changes
// only when the two middle observations trade places. At that crossing the
// line through them has equally many points in the two open half-planes.
bool thresholds(const double *y, int n, Seen &out) {
    std::vector<Ray> rays(n - 1);
    int m = n - 1;
    for (int i = 0; i < n; i++) {
        for (int j = 0, u = 0; j < n; j++)
            if (i != j) {
                double x = y[2 * j] - y[2 * i], z = y[2 * j + 1] - y[2 * i + 1];
                if (x == 0 && z == 0)
                    return false;
                rays[u++] = {x, z, std::atan2(z, x), j};
            }
        std::sort(rays.begin(), rays.end(),
                  [](const Ray &a, const Ray &b) { return a.angle < b.angle; });
        int right = 1;
        for (int left = 0; left < m; left++) {
            auto a = rays[left];
            right = std::max(right, left + 1);
            while (right < left + m) {
                auto b = rays[right % m];
                double c = a.x * b.y - a.y * b.x;
                if (c == 0.)
                    return false; // refuse an unresolved collinearity
                if (c < 0)
                    break;
                right++;
            }
            if (i < a.id && right - left == n / 2) {
                Bits b((n + 63) / 64, 0);
                for (int k = left + 1; k < right; k++)
                    flip(b, rays[k % m].id);
                flip(b, i);
                standard(b, n);
                out.insert(b);
                flip(b, i);
                flip(b, a.id);
                standard(b, n);
                out.insert(b);
            }
        }
    }
    return !out.empty();
}

struct Gate {
    // Compile the four observed responses of an arbitrary binary neural unit.
    std::array<Word, 4> response;
    bool symmetric;
    explicit Gate(int code) {
        for (int j = 0; j < 4; j++)
            response[j] = Word(0) - Word((code >> j) & 1);
        symmetric = response[1] == response[2];
    }
    Word operator()(Word a, Word b) const {
        Word absent = (response[0] & ~b) | (response[1] & b);
        Word present = (response[2] & ~b) | (response[3] & b);
        return (absent & ~a) | (present & a);
    }
};

int weight(const Bits &a) {
    int count = 0;
    for (Word x : a)
        count += __builtin_popcountll(x);
    return count;
}

bool novel(const Bits &candidate, const Bank &bank, int n) {
    if (weight(candidate) * 2 != n)
        return false;
    for (const auto &old : bank) {
        int d = 0;
        for (size_t u = 0; u < old.size(); u++)
            d += __builtin_popcountll(old[u] ^ candidate[u]);
        if (d * 2 != n)
            return false;
    }
    return true;
}

void compose(const Bank &bank, size_t first, int n, const Gate &gate, Seen &next) {
    Bits c((n + 63) / 64);
    for (size_t i = first; i < bank.size(); i++) {
        for (size_t j = 0; j < i; j++) {
            for (int side = 0; side < (gate.symmetric ? 1 : 2); side++) {
                auto &a = bank[side ? j : i];
                auto &b = bank[side ? i : j];
                for (size_t u = 0; u < c.size(); u++)
                    c[u] = gate(a[u], b[u]);
                c.back() &= mask(n);
                if (novel(c, bank, n)) {
                    standard(c, n);
                    next.insert(c);
                }
            }
        }
    }
}
} // namespace

// Return a negative size if more output space is needed. Return zero only
// for a degenerate real-valued view with an unresolved threshold.
extern "C" int discover(int n, const double *points, const Word *seed, int size, int code,
                        int capacity, Word *out, int *level) {
    int width = (n + 63) / 64;
    Bank bank;
    if (!size) {
        Seen seeds;
        if (!thresholds(points, n, seeds))
            return 0;
        bank.assign(seeds.begin(), seeds.end());
    } else {
        for (int j = 0; j < size; j++)
            bank.emplace_back(seed + j * width, seed + (j + 1) * width);
    }
    const Gate gate(code);
    size_t first = 0;
    int stage = 0;
    while (first < bank.size()) {
        if (bank.size() > size_t(capacity))
            return -int(bank.size());
        for (size_t j = first; j < bank.size(); j++) {
            level[j] = stage;
            std::copy(bank[j].begin(), bank[j].end(), out + j * width);
        }
        Seen next;
        // Previously rejected candidates cannot become novel when adding
        // more predictors. All eligible proposals born together are kept.
        compose(bank, first, n, gate, next);
        first = bank.size();
        bank.insert(bank.end(), next.begin(), next.end());
        stage++;
    }
    return int(bank.size());
}
