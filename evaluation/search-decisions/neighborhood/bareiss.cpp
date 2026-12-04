#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <stdexcept>

constexpr int order = 23, size = order - 1, width = 2 * order - 1;
constexpr std::int64_t scale = std::int64_t{1} << size;
using Signs = std::array<int, width>;
using Row = std::array<std::int64_t, size>;

std::int64_t determinant_magnitude(const Signs& sign) {
    // Multiply each row and column by signs so the first row and column are ones.
    // Subtract row zero from every other row and extract -2 from each.
    std::array<Row, size> a{};
    for (int r = 1; r < order; ++r) {
        int row_factor = sign[size-r] * sign[size];
        for (int c = 1; c < order; ++c) {
            int h = sign[size+c-r] * row_factor * sign[size+c];
            a[r-1][c-1] = (1-h)/2;
        }
    }
    // Pivoted fraction-free elimination. We need only the final magnitude.
    std::int64_t previous = 1;
    for (int k = 0; k < size-1; ++k) {
        int p = k;
        while (p < size && a[p][k] == 0) ++p;
        if (p == size) return 0;
        if (p != k) std::swap(a[p], a[k]);
        auto pivot = a[k][k];
        for (int i = k+1; i < size; ++i) {
            auto factor = a[i][k];
            for (int j = k+1; j < size; ++j) {
                auto numerator = pivot*a[i][j] - factor*a[k][j];
                if (numerator % previous != 0) throw std::logic_error("inexact Bareiss division");
                a[i][j] = numerator / previous;
            }
        }
        previous = pivot;
    }
    return std::abs(a.back().back()) * scale;
}

struct Shell {
    std::uint64_t count = 0, better = 0, equal = 0, maxima = 0, first = 0;
    std::int64_t maximum = -1;
};

void enumerate(Signs& signs, int remaining, int start, std::uint64_t mask,
               std::int64_t baseline, Shell& shell) {
    if (remaining > 0) {
        for (int j = start; j <= width - remaining; ++j) {
            signs[j] = -signs[j];
            enumerate(signs, remaining - 1, j + 1, mask | (std::uint64_t{1} << j),
                      baseline, shell);
            signs[j] = -signs[j];
        }
        return;
    }
    auto score = determinant_magnitude(signs);
    ++shell.count;
    shell.better += score > baseline;
    shell.equal += score == baseline;
    if (score > shell.maximum) {
        shell.maximum = score;
        shell.maxima = 0;
        shell.first = mask;
    }
    shell.maxima += score == shell.maximum;
}

int main(int argc, char** argv) {
    if (argc != 2 || std::string(argv[1]).size() != 1) return 2;
    int radius = argv[1][0] - '0';
    if (radius < 0 || radius > 7) return 2;
    Signs signs;
    for (int& sign : signs)
        if (!(std::cin >> sign) || (sign != -1 && sign != 1)) return 2;

    auto baseline = determinant_magnitude(signs);
    for (int k = 0; k <= radius; ++k) {
        Shell shell;
        enumerate(signs, k, 0, 0, baseline, shell);
        std::cout << k << ' ' << shell.count << ' ' << shell.maximum << ' ' << shell.maxima
                  << ' ' << shell.better << ' ' << shell.equal << ' ' << shell.first << std::endl;
    }
}
