// Replay layer for the frozen networks. Public inputs to a chooser end at History.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <vector>

using namespace std;
constexpr int d = 100, width = 51, trials = 29, edges = 4950;
using Row = array<int, d>;
using Mask = array<unsigned char, d>; // 0 unread, 1 inspected and clear, 2 observed reversal
struct Edge {
    int a, b;
};
Edge edge[edges];
uint16_t advanceTable[24310][8];
int32_t jointTable[24310][2], individualTable[1000000];

enum Method { Uniform, Joint, Pair, Individual, Frequency, Compatible };
const char *methods[] = {"uniform", "joint", "pair", "individual", "frequency", "compatible"};
const char *families[] = {"one", "leak", "three", "hub", "matching", "uniform", "four", "all"};

struct Random {
    mt19937_64 engine;
    explicit Random(uint64_t seed) : engine(seed) {}
    int draw(int n) {
        assert(n > 0);
        uint64_t bound = n, minAccept = (-bound) % bound, x;
        do
            x = engine();
        while (x < minAccept);
        return int(x % bound);
    }
    template <class A> void shuffle(A &a) {
        for (int i = int(a.size()); i > 1; --i)
            swap(a[i - 1], a[draw(i)]);
    }
    Row perm() {
        Row a;
        iota(a.begin(), a.end(), 0);
        shuffle(a);
        return a;
    }
};

int hits(const Mask &m) { return count(m.begin(), m.end(), 2); }
string record(const Mask &m) {
    string s;
    for (auto v : m)
        s.push_back('0' + v);
    return s;
}

struct Choice {
    int picked = -1, ties = 0, score = numeric_limits<int>::min();
};

struct History {
    int n = 0, singles = 0;
    Row exposures{}, counts{};
    uint16_t state[edges] = {};
    int8_t compatible[edges] = {};

    void observe(const Mask &m, int method = -1) {
        int one = hits(m);
        assert(one <= 1 && n < 9 && count(m.begin(), m.end(), 0) == d - width);
        ++n;
        singles += one;
        int features[d];
        for (int k = 0; k < d; k++) {
            exposures[k] += m[k] > 0;
            counts[k] += m[k] == 2;
            features[k] = (m[k] > 0) + 2 * (m[k] == 2);
        }
        if (method == Individual || method == Frequency || method == Uniform)
            return;
        for (int e = 0; e < edges; e++) {
            int code = 3 * one + features[edge[e].a] + features[edge[e].b];
            if (method != Compatible)
                state[e] = advanceTable[state[e]][code];
            if (method < 0 || method == Compatible) {
                if (one && code != 6)
                    compatible[e] = -100;
                else if (!one && code > 0)
                    compatible[e]--;
            }
        }
    }

    Choice choose(int method, uint64_t seed) const {
        assert(n >= 1 && n <= 9 && method != Uniform);
        int ties[edges];
        Choice r;
        const int offset = (n * 10 + singles) * 10000;
        int id[d];
        for (int i = 0; i < d; i++)
            id[i] = 10 * counts[i] + exposures[i];
        for (int e = 0; e < edges; e++) {
            int a = edge[e].a, b = edge[e].b;
            int score = 0;
            switch (method) {
            case Joint:
                score = jointTable[state[e]][1];
                break;
            case Pair:
                score = jointTable[state[e]][0];
                break;
            case Individual:
                score = individualTable[offset + 100 * min(id[a], id[b]) + max(id[a], id[b])];
                assert(score != numeric_limits<int>::min());
                break;
            case Frequency:
                score = counts[a] + counts[b];
                break;
            case Compatible:
                score = compatible[e];
                break;
            default:
                abort();
            }
            if (score > r.score) {
                r.ties = 0;
                r.score = score;
            }
            if (score == r.score) {
                ties[r.ties++] = e;
            }
        }
        if (method == Compatible && r.score <= -100)
            return choose(Frequency, seed);
        Random rnd(seed);
        r.picked = ties[rnd.draw(r.ties)];
        return r;
    }
};

Mask inspect(const Row &order, const Mask &flipped, int forced = -1) {
    Mask m{};
    int left = width;
    if (forced != -1) {
        m[edge[forced].a] = m[edge[forced].b] = 1;
        left -= 2;
    }
    for (int v : order)
        if (!m[v]) {
            m[v] = 1;
            if (--left == 0)
                break;
        }
    for (int i = 0; i < d; i++)
        if (m[i] && flipped[i])
            m[i] = 2;
    return m;
}

struct Sample {
    Row order;
    Mask even{}, odd{};
    uint64_t tie;
};

struct World {
    Row labels;
    array<Sample, trials> draws;

    World(int type, uint64_t seed) {
        Random rng(seed);
        labels = rng.perm();
        for (auto &f : draws) {
            f.order = rng.perm();
            f.tie = rng.engine();
            int m = 2, a = 0, b = 1;
            if (type == 2) {
                int j = rng.draw(10);
                a = j < 6 ? 0 : j < 9 ? 2 : 4;
                b = a + 1;
            } else if (type == 3)
                b = 1 + rng.draw(7);
            else if (type == 4) {
                a = 2 * rng.draw(50);
                b = a + 1;
            } else if (type == 5 || (type == 1 && rng.draw(20) == 0)) {
                a = rng.draw(d);
                b = rng.draw(d - 1);
                if (b >= a)
                    b++;
            } else if (type == 6)
                m = 4;
            else if (type == 7)
                m = d;
            int active = rng.draw(m), chosen = rng.draw(m);
            for (int j = 0; j < m; j++) {
                int v = labels[m == 2 ? (j ? b : a) : j];
                f.even[v] = active == 0;
                f.odd[v] = chosen == j;
            }
        }
    }
};

void probes() {
    int index[d][d] = {};
    for (int i = 0; i < edges; i++)
        index[edge[i].a][edge[i].b] = index[edge[i].b][edge[i].a] = i;
    ofstream paired("paired.csv");
    paired << "partner,method,score,ties,truth_in_tie,pick_i,pick_j\n";
    for (int goal = 2; goal < d; goal++) {
        vector<int> others;
        for (int i = 2; i < d; i++)
            if (i != goal)
                others.push_back(i);
        History h;
        for (int t = 0; t < 4; t++) {
            Mask m{};
            m[0] = t < 2 ? 2 : 1;
            m[1] = 1;
            m[t < 2 ? others.back() : goal] = 1;
            for (int j = 0; j < 48; j++)
                m[others[j + 48 * (t % 2)]] = 1;
            h.observe(m);
        }
        for (int method = 1; method <= 5; method++) {
            auto ans = h.choose(method, 261226404 + goal);
            int e = index[0][goal];
            int correct = 0;
            if (method == Joint || method == Pair)
                correct = jointTable[h.state[e]][method == Joint];
            if (method == Individual)
                correct = individualTable[(42 * 100 + 2) * 100 + 24];
            if (method == Frequency)
                correct = 2;
            if (method == Compatible)
                correct = h.compatible[e];
            paired << goal << ',' << methods[method] << ',' << ans.score << ',' << ans.ties << ','
                   << (ans.score == correct) << ',' << edge[ans.picked].a << ','
                   << edge[ans.picked].b << '\n';
        }
    }
    ofstream common("common.csv"), sample("histories.csv");
    common << "id,shuffled,method,i,j,ties,pinned_true_links,score\n";
    sample << "id,a,b,observations,shuffled\n";
    for (int i = 0; i < 8192; i++) {
        World w(0, 261226501000ULL + i);
        array<Mask, 6> history;
        bool ok = true;
        for (int t = 0; t < 6; t++) {
            history[t] = inspect(w.draws[t].order, w.draws[t].even);
            if (hits(history[t]) > 1) {
                ok = false;
                break;
            }
        }
        if (!ok)
            continue;
        int a = w.labels[0], b = w.labels[1];
        sample << i << ',' << a << ',' << b;
        auto permuted = history;
        Random rng(261226601000ULL + i);
        array<vector<int>, 7> groups;
        for (int v = 0; v < d; v++) {
            bool hit = false;
            int times = 0;
            for (auto &m : history) {
                hit |= m[v] == 2;
                times += m[v] != 0;
            }
            if (!hit)
                groups[times].push_back(v);
        }
        for (auto &group : groups) {
            auto mix = group;
            rng.shuffle(mix);
            for (int j = 0; j < int(mix.size()); j++)
                for (int t = 0; t < 6; t++)
                    permuted[t][group[j]] = history[t][mix[j]];
        }
        for (int noisy = 0; noisy <= 1; noisy++) {
            History h;
            sample << ',';
            for (auto &m : (noisy ? permuted : history)) {
                h.observe(m);
                sample << record(m);
            }
            for (int method = 1; method <= 5; method++) {
                auto ans = h.choose(method, w.draws[6].tie);
                auto [v, u] = edge[ans.picked];
                int count = (v == a || v == b) + (u == a || u == b);
                common << i << ',' << noisy << ',' << methods[method] << ',' << v << ',' << u << ','
                       << ans.ties << ',' << count << ',' << ans.score << '\n';
            }
        }
        sample << '\n';
    }
}

void closed() {
    ofstream out("closed.csv");
    out << "family,id,parity,method,panels,verdict,witness,singles,picks\n";
    for (int kind = 0; kind < 8; kind++) {
        for (int i = 0; i < 2048; i++) {
            World w(kind, 261226701000ULL + 10000 * kind + i);
            for (int odd = 0; odd <= 1; odd++) {
                for (int method = 0; method <= 5; method++) {
                    History h;
                    int singles = 0, witness = 0, used = 0;
                    string choices;
                    for (int t = 0; t < trials; t++) {
                        auto &f = w.draws[t];
                        int pick = -1;
                        if (method && t > 0 && t <= 9) {
                            pick = h.choose(method, f.tie).picked;
                            if (!choices.empty())
                                choices += ' ';
                            choices += to_string(pick);
                        }
                        auto m = inspect(f.order, odd ? f.odd : f.even, pick);
                        used = t + 1;
                        int hit = hits(m);
                        if (hit >= 2) {
                            witness = 1;
                            break;
                        }
                        singles += hit;
                        if (singles + trials - used < 9)
                            break;
                        if (method && t < 9)
                            h.observe(m, method);
                    }
                    int verdict = (!witness && singles >= 9);
                    out << families[kind] << ',' << i << ',' << odd << ',' << methods[method] << ','
                        << used << ',' << verdict << ',' << witness << ',' << singles << ','
                        << choices << '\n';
                }
            }
        }
        cout << "Closed trials on " << families[kind] << endl;
    }
}

int main(int argc, char **argv) {
    assert(argc == 2);
    ifstream file(argv[1], ios::binary);
    file.read(reinterpret_cast<char *>(advanceTable), sizeof(advanceTable));
    file.read(reinterpret_cast<char *>(jointTable), sizeof(jointTable));
    file.read(reinterpret_cast<char *>(individualTable), sizeof(individualTable));
    assert(file && file.peek() == EOF);
    int n = 0;
    for (int a = 0; a < d; a++)
        for (int b = a + 1; b < d; b++)
            edge[n++] = {a, b};
    probes();
    closed();
}
