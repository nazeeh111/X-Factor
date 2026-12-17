// Independent numerical semigroup check. C++17, one CPU, no external library.
// Multiply Boolean geometric series in place. Count occupied interval starts
// wordwise, querying strict prefixes only at 0-to-1 transitions.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

using Word = std::uint64_t;
using Count = std::int64_t;

struct Monoid {
    std::vector<Word> mask;
    std::vector<int> sums;

    void reset(int size) {
        mask.assign((size + 63) / 64, 0);
        mask.front() = 1;
    }

    // Descending destinations keep all source words at their old values.
    void include(int g, int limit) {
        for (int x = g; x < limit; x *= 2) {
            int move = x / 64, bits = x % 64;
            for (int i = int(mask.size()) - 1; i >= move; --i) {
                Word delta = mask[i - move] << bits;
                if (bits && i > move)
                    delta |= mask[i - move - 1] >> (64 - bits);
                mask[i] |= delta;
            }
        }
    }

    bool has(int n) const { return mask[n / 64] & (Word(1) << (n % 64)); }

    void count() {
        sums.assign(mask.size() + 1, 0);
        for (unsigned i = 0; i < mask.size(); ++i)
            sums[i + 1] = sums[i] + __builtin_popcountll(mask[i]);
    }

    int below(int x) const {
        int i = x / 64;
        int bits = x % 64;
        return sums[i] + (bits ? __builtin_popcountll(mask[i] & ((Word(1) << bits) - 1)) : 0);
    }

    template<class F> void starts(int left, int right, F visit) const {
        for (int i = left / 64; i <= right / 64; ++i) {
            Word current = mask[i];
            Word prior = (current << 1) | (i ? mask[i - 1] >> 63 : 0);
            Word entries = current & ~prior;
            if (i == left / 64) entries &= ~Word(0) << (left % 64);
            while (entries) {
                int x = 64 * i + __builtin_ctzll(entries);
                if (x > right) return;
                visit(x);
                entries &= entries - 1;
            }
        }
    }
};

int score(const Monoid &s, int c, int m) {
    int q = 1 + (c - 1) / m, left = s.below(c);
    return (q + 4) * left - q * s.below(c + m) + q * m - c;
}

void check(int m, int u, int a, int b, int c, int result) {
    Monoid s;
    s.reset(c + m);
    for (int g : {b, a, u, m}) s.include(g, c + m);
    s.count();
    if (s.has(c - 1) || score(s, c, m) != result)
        throw std::logic_error("wrong control");
    std::vector<int> actual, expected;
    s.starts(0, c, [&](int x) { actual.push_back(x); });
    for (int x = 0; x <= c; ++x)
        if (s.has(x) && (!x || !s.has(x - 1))) expected.push_back(x);
    if (actual != expected) throw std::logic_error("wrong starts");
}

void test(int h, int k) {
    Monoid s;
    Count rows = 0, extent = 0, top = 0, starts = 0;
    int high = 0, best = std::numeric_limits<int>::max();
    // Pick j,p,t before r. Test the other generator for integrality first.
    for (int j = 1; j < k; ++j)
    for (int p = j + 1; p < k; ++p)
    for (int t = 1; h * t + p + 1 < k; ++t)
    for (int r = h * t + p + 1; r < k; ++r) {
        const int qmax = 2 * (r + 1);
        const int bound = qmax * ((j + t) * k - r) + j;
        for (int m = bound + j; m > k; --m) {
            const int num = p * m + r - t * k;
            if (num % j) continue;
            const int g = num / j;
            if (h == 1 ? g <= m + k || g >= 3 * m : g <= m + 1 || g >= 2 * m)
                continue;
            const int v = h * m + k;
            const int a = std::min(g, v), b = std::max(g, v);
            const int lo = std::max(b, t * v + j * g - m) + 1, hi = qmax * m;
            if (lo > hi) continue;
            // a is below twice the multiplicity. Exclude decomposable b before
            // computing the full series, using only the three lesser generators.
            const int end = hi + m;
            s.reset(end);
            s.include(a, end);
            s.include(m + 1, end);
            s.include(m, end);
            if (s.has(b)) continue;
            s.include(b, end);
            s.count();
            ++rows;
            top += m > bound;
            high = std::max(m, high);
            extent += end;
            s.starts(lo, hi, [&](int c) {
                ++starts;
                int e = score(s, c, m);
                if (e < 0) {
                    std::cerr << m << " " << a << " " << b << " " << c << " " << e << "\n";
                    throw std::logic_error("negative instance");
                }
                best = std::min(best, e);
            });
        }
    }
    if (!rows || !starts || !top) throw std::logic_error("empty search");
    std::cout << h << ' ' << k << ' ' << rows << ' ' << top << ' ' << starts << ' '
              << high << ' ' << extent << ' ' << best << std::endl;
}

int main() {
    check(200, 306, 307, 310, 800, -4);
    check(13, 14, 17, 19, 26, 0);
    check(16, 17, 22, 30, 59, 29);
    for (int h : {1, 2})
        for (int k = h + 4; k <= 12; ++k) test(h, k);
}
