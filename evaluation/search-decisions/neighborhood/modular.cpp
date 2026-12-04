#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <stdexcept>
#include <vector>

using Word = uint32_t;
using Wide = uint64_t;
constexpr Wide prime = 4294967291ULL;
constexpr int order = 23;
constexpr int dim = order - 1;
constexpr int width = 2 * order - 1;
constexpr int64_t bound = 1089457290LL;

Word product(Word a, Word b) { return Wide(a) * b % prime; }

Word inverse(Word a) {
    Word r = 1;
    for (Wide k = prime - 2; k != 0; k >>= 1) {
        if (k & 1) r = product(r, a);
        a = product(a, a);
    }
    return r;
}

using Matrix = std::array<std::array<Word, dim>, dim>;
Word field_det(Matrix &m) {
    Word det = 1;
    for (int j = 0; j < dim; ++j) {
        int pivot = j;
        while (pivot < dim && m[pivot][j] == 0) ++pivot;
        if (pivot == dim) return 0;
        if (pivot != j) {
            std::swap(m[pivot],m[j]);
            det = prime - det;
        }
        Word a = m[j][j];
        det = product(det, a);
        if (j + 1 == dim) break;
        Word ai = inverse(a);
        for (int i = j + 1; i < dim; ++i) {
            Word f = product(m[i][j], ai);
            if (!f) continue;
            for (int t = j + 1; t < dim; ++t) {
                Word subtract = product(f, m[j][t]);
                if (m[i][t] < subtract)
                    m[i][t] = Wide(m[i][t]) + prime - subtract;
                else
                    m[i][t] -= subtract;
            }
        }
    }
    return det;
}

// Normalize the first row and column to +1, tracking the determinant sign.
int64_t exact_det(const std::array<int, width> &v) {
    Matrix b{};
    int sign = 1;
    for (int k = 0; k < order; ++k)
        sign *= v[dim - k] * v[dim] * v[dim + k];
    for (int i = 1; i < order; ++i)
        for (int j = 1; j < order; ++j)
            b[i-1][j-1] = (1 - v[dim-i] * v[dim] * v[dim+j] * v[dim+j-i]) / 2;
    Word det = field_det(b);
    int64_t balanced = det <= prime / 2 ? int64_t(det) : int64_t(det) - int64_t(prime);
    if (std::abs(balanced) > bound) throw std::logic_error("Hadamard bound");
    return sign * balanced * (1LL << dim);
}

// Advance to the immediate successor in fixed-cardinality lexicographic order.
bool next_subset(std::vector<int>& subset) {
    int count = static_cast<int>(subset.size());
    int i = count - 1;
    while (i >= 0 && subset[i] == width - count + i) --i;
    if (i < 0) return false;
    ++subset[i];
    for (++i; i < count; ++i) subset[i] = subset[i - 1] + 1;
    return true;
}

int main(int argc, char** argv) {
    if (argc != 2 || std::string(argv[1]).size() != 1) return 2;
    int radius = argv[1][0] - '0';
    if (radius < 0 || radius > 7) return 2;
    std::array<int, width> center;
    for (int& sign : center)
        if (!(std::cin >> sign) || (sign != -1 && sign != 1)) return 2;

    auto baseline = std::abs(exact_det(center));
    for (int k = 0; k <= radius; ++k) {
        std::vector<int> subset(k);
        for (int i = 0; i < k; ++i) subset[i] = i;
        Wide total = 0, maxima = 0, better = 0, equal = 0, first_mask = 0;
        int64_t maximum = -1;
        do {
            auto signs = center;
            for (int index : subset) signs[index] = -signs[index];
            auto magnitude = std::abs(exact_det(signs));
            ++total;
            better += magnitude > baseline;
            equal += magnitude == baseline;
            if (magnitude > maximum) {
                maximum = magnitude;
                maxima = 0;
                first_mask = 0;
                for (int index : subset) first_mask |= Wide{1} << index;
            }
            maxima += magnitude == maximum;
        } while (next_subset(subset));
        std::cout << k << ' ' << total << ' ' << maximum << ' ' << maxima
                  << ' ' << better << ' ' << equal << ' ' << first_mask << std::endl;
    }
}
