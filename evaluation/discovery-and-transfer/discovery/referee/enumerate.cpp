// Independently count maximal ordered continuations after a fixed labelled prefix.
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>

constexpr int max_dim = 9;
constexpr int vertices = 1 << max_dim;
int dim, used;
std::array<std::array<int, max_dim>, vertices> neighbors;
std::array<int, vertices> forbidden{};
std::array<std::uint64_t, vertices> histogram{};

void cover(int vertex, int delta) {
    forbidden[vertex] += delta;
    for (int bit = 0; bit < dim; ++bit) {
        forbidden[neighbors[vertex][bit]] += delta;
    }
}

void enumerate(int head, int depth) {
    std::array<int, max_dim> children{};
    int count = 0;
    for (int bit = 0; bit < dim; ++bit) {
        int next = neighbors[head][bit];
        if (forbidden[next] == 0) children[count++] = next;
    }
    if (count == 0) {
        if (histogram[depth] == std::numeric_limits<std::uint64_t>::max())
            throw std::overflow_error("terminal count exceeds uint64");
        ++histogram[depth];
        return;
    }
    cover(head, 1);
    for (int i = 0; i < count; ++i) enumerate(children[i], depth + 1);
    cover(head, -1);
}

int main() {
    if (!(std::cin >> dim >> used) || dim < 1 || dim > max_dim || used < 0 || used >= (1 << dim)) return 2;
    for (int v = 0; v < (1 << dim); ++v)
        for (int b = 0; b < dim; ++b) neighbors[v][b] = v ^ (1 << b);
    int head = 0;
    for (int i = 0; i < used; ++i) {
        int bit;
        if (!(std::cin >> bit) || bit < 0 || bit >= dim) return 2;
        int next = neighbors[head][bit];
        if (forbidden[next] != 0) return 2;
        cover(head, 1);
        head = next;
    }
    enumerate(head, used);
    for (int i = 0; i < (1 << dim); ++i) if (histogram[i]) std::cout << i << ' ' << histogram[i] << '\n';
}
