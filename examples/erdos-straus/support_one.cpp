// Search the published S1 window using only single-prime adjustments.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

using I = std::int64_t;

int main() {
    constexpr int limit = 100000000;
    constexpr int spf_limit = (limit + 4 * 27 * 27) / 4 + 1;
    std::vector<bool> composite(limit);
    std::vector<int> smallest(spf_limit);
    for (int p = 2; p * static_cast<I>(p) < limit; ++p) {
        if (!composite[p]) {
            for (int m = p * p; m < limit; m += p) composite[m] = true;
        }
        if (p * static_cast<I>(p) < spf_limit && smallest[p] == 0) {
            for (int m = p * p; m < spf_limit; m += p) {
                if (!smallest[m]) smallest[m] = p;
            }
        }
    }
    const std::array<int, 6> residues{1, 121, 169, 289, 361, 529};
    std::cout << "p,d,u,k\n";
    for (int p = 5; p < limit; p += 4) {
        if (composite[p] || !std::binary_search(residues.begin(), residues.end(), p % 840)) continue;
        int bits = 0;
        for (int remaining = p; remaining; remaining >>= 1) ++bits;
        // If x exceeds 3p/4 then x cannot be the smallest denominator.
        const int cap = std::min(2 * p, 4 * std::min((p - 1) / 2, bits * bits) - 1);
        bool found = false;
        for (int d = 3; d <= cap && !found; d += 4) {
            const int x = (p + d) / 4;
            const auto record_if_admissible = [&](I ratio_numerator, I ratio_denominator) {
                const I u = x / ratio_denominator * ratio_numerator;
                const I v = x / ratio_numerator * ratio_denominator;
                const I base = static_cast<I>(p) * x;
                for (int k : {0, 1}) {
                    const __int128 left = base + static_cast<__int128>(u) * (k ? p : 1);
                    const __int128 right = base + static_cast<__int128>(v) * p * (k ? 1 : p);
                    if (left % d == 0 && right % d == 0 && left / d >= x && right / d >= x) {
                        std::cout << p << ',' << d << ',' << u << ',' << k << '\n';
                        return true;
                    }
                }
                return false;
            };
            found = record_if_admissible(1, 1);
            int remaining = x;
            while (remaining > 1 && !found) {
                const int q = smallest[remaining] ? smallest[remaining] : remaining;
                I power = 1;
                do {
                    remaining /= q;
                    power *= q;
                    found = record_if_admissible(power, 1) || record_if_admissible(1, power);
                } while (!found && remaining % q == 0);
            }
        }
        if (!found) std::cout << p << ",0,0,0\n";
    }
}
