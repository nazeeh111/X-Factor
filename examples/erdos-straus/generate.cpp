// Generate compact exact witness rows with an SPF sieve and recursive divisor search.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>

using I = std::int64_t;
using Wide = __int128_t;

struct Witness {
    int shift = 0;
    I divisor = 0;
    int p_power = 0;
};

struct Search {
    int p;
    int x;
    int d;
    I x_square;
    std::vector<std::pair<int, int>> exponents;
    Witness unrestricted;
    Witness two_factors;

    void visit(std::size_t i, I divisor, int support) {
        if (unrestricted.shift && (two_factors.shift || support > 2)) {
            return;
        }
        if (i < exponents.size()) {
            const auto [q, e] = exponents[i];
            for (int f = 0; f <= 2 * e; ++f) {
                visit(i + 1, divisor, support + (f != e));
                if (f < 2 * e) divisor *= q;
            }
            return;
        }
        const I base = static_cast<I>(p) * x;
        for (int k : {0, 1}) {
            // The pair is unordered. A side has p-exponent at most one.
            const Wide left = base + static_cast<Wide>(divisor) * (k == 0 ? 1 : p);
            const Wide right = base + static_cast<Wide>(x_square / divisor) * p * (k == 0 ? p : 1);
            if (left % d || right % d || left / d < x || right / d < x) continue;
            if (!unrestricted.shift) unrestricted = {d, divisor, k};
            if (support <= 2 && !two_factors.shift) two_factors = {d, divisor, k};
        }
    }
};

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    const int limit = std::atoi(argv[1]);
    if (limit < 1000 || limit > 100000000) return 2;
    std::vector<bool> composite(limit);
    for (int q = 2; static_cast<I>(q) * q < limit; ++q) {
        if (composite[q]) continue;
        for (int multiple = q * q; multiple < limit; multiple += q) composite[multiple] = true;
    }
    constexpr int cap = 2047;
    std::vector<int> smallest_factor((limit + cap) / 4 + 1);
    const int size = static_cast<int>(smallest_factor.size());
    for (int q = 2; static_cast<I>(q) * q < size; ++q) {
        if (smallest_factor[q]) continue;
        for (int multiple = q * q; multiple < size; multiple += q) {
            if (!smallest_factor[multiple]) smallest_factor[multiple] = q;
        }
    }
    const std::array<int, 6> classes{1, 121, 169, 289, 361, 529};
    int count = 0;
    std::pair<int, int> max_any{}, max_two{};
    std::cout << "p,d_any,u_any,k_any,d_two,u_two,k_two\n";
    for (int p = 5; p < limit; p += 4) {
        if (composite[p] || !std::binary_search(classes.begin(), classes.end(), p % 840)) continue;
        Witness first_any, first_two;
        for (int d = 3; d <= cap && d <= 2 * p && !first_two.shift; d += 4) {
            const int x = (p + d) / 4;
            Search candidate{p, x, d, static_cast<I>(x) * x, {}, {}, {}};
            int remaining = x;
            while (remaining > 1) {
                const int q = smallest_factor[remaining] ? smallest_factor[remaining] : remaining;
                int e = 0;
                do {
                    remaining /= q;
                    ++e;
                } while (remaining % q == 0);
                candidate.exponents.emplace_back(q, e);
            }
            candidate.visit(0, 1, 0);
            if (!first_any.shift) first_any = candidate.unrestricted;
            first_two = candidate.two_factors;
        }
        if (!first_two.shift) {
            std::cerr << "Unclassified within cap at p=" << p << '\n';
            return 1;
        }
        ++count;
        if (max_any.first < first_any.shift) max_any = {first_any.shift, p};
        if (max_two.first < first_two.shift) max_two = {first_two.shift, p};
        std::cout << p << ',' << first_any.shift << ',' << first_any.divisor << ',' << first_any.p_power
                  << ',' << first_two.shift << ',' << first_two.divisor << ',' << first_two.p_power << '\n';
    }
    std::cerr << "Count " << count << ", any maximum " << max_any.first << " at " << max_any.second
              << ", two-factor maximum " << max_two.first << " at " << max_two.second << '\n';
}
