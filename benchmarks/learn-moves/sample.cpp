// Synthetic environment for paid, independent fair masks. No grouping is returned.
// Read n, p in quarters, rng seed, checkpoint count, trial counts and a permutation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>

using Word = std::uint64_t;

struct Environment {
    int n, quarters;
    std::vector<int> wiring;
    std::mt19937_64 rng;

    int uniform(Word limit) {
        // Drop the short residue block before reducing an unsigned draw.
        const Word start = (Word(0) - limit) % limit;
        Word x;
        do { x = rng(); } while (x < start);
        return int(x % limit);
    }

    int observe(const std::vector<Word>& action) {
        int i = uniform(n), j = uniform(n-1);
        if (j >= i) ++j;
        const Word coin = rng();
        bool even = int(coin & 3) < quarters;
        int hit = -1;
        for (int panel = 0; panel < 2; ++panel) {
            const bool first = (coin >> (2+panel)) & 1;
            for (int endpoint = 0; endpoint < 2; ++endpoint) {
                if (!(endpoint && !even ? !first : first)) continue;
                const int u = wiring[(endpoint ? j : i)+panel*n];
                if ((action[u/64] >> (u%64)) & 1) {
                    if (hit != -1) return -1;
                    hit = u;
                }
            }
        }
        return hit;
    }
};

// Count the set bits at all 64 positions in parallel, one bit plane per digit.
struct Counter {
    std::array<Word,32> plane{};
    void add(Word v) {
        for (int b=0; v; ++b) {
            Word carry = plane[b] & v;
            plane[b] ^= v;
            v = carry;
        }
    }
    int get(int j) const {
        int total = 0;
        for (int b=0; b<30; ++b) if ((plane[b] >> (j%64)) & 1) total += (1<<b);
        return total;
    }
};

int main() {
    int n, q, count;
    Word seed;
    if (!(std::cin >> n >> q >> seed >> count) || n<3 || n>512 || q<0 || q>4 || count<1 || count>32) return 1;
    std::vector<int> targets(count);
    for (auto& t : targets) if (!(std::cin >> t) || t<1 || t>100000000) return 2;
    if (!std::is_sorted(targets.begin(),targets.end())) return 3;
    int k=2*n, blocks=(k+63)/64;
    std::vector<int> wiring(k), check(k);
    for (auto& i : wiring) if (!(std::cin >> i) || i<0 || i>=k || check[i]++) return 4;
    Environment env{n,q,wiring,std::mt19937_64(seed)};
    std::vector<Word> mask(blocks);
    std::vector<int> sole(k);
    std::vector<Counter> actions(k*blocks);
    Word reads=0;
    int rounds=0;
    for (int t : targets) {
        while (rounds < t) {
            ++rounds;
            for (auto& w : mask) w=env.rng();
            if (k%64) mask.back() &= (Word(1)<<(k%64))-1;
            for (Word w : mask) reads+=__builtin_popcountll(w);
            const int u=env.observe(mask);
            if (u<0) continue;
            ++sole[u];
            for (int b=0; b<blocks; ++b) actions[u*blocks+b].add(mask[b]);
        }
        std::cout << rounds << " " << reads;
        auto presses=[&](int u,int j) { return actions[u*blocks+j/64].get(j); };
        for (int i=0; i<k; ++i) {
            if (sole[i]!=presses(i,i)) return 5;
            std::cout << " " << sole[i];
        }
        for (int i=0; i<k; ++i) for (int j=i+1; j<k; ++j)
            std::cout << " " << sole[i]+sole[j]-2*(presses(i,j)+presses(j,i));
        std::cout << '\n';
    }
}
