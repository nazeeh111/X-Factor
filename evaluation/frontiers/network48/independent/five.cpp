// Independent q=5 obstruction with no quotient by lift automorphisms.
// Choose two marks in the same row. Only three relative positions remain.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
using M = uint32_t;
using W = uint64_t;
constexpr M bit(int i) {
    return M(1) << i;
}
constexpr W big(int i) {
    return W(1) << i;
}
constexpr int pop(M a) {
    return __builtin_popcount(a);
}
constexpr int first(M a) {
    return __builtin_ctz(a);
}
constexpr M sideA = bit(9) - 1, leaves = bit(18) - 1, sideB = leaves ^ sideA, groups = bit(6) - 1,
            all = bit(22) - 1;
#define EACH(i, m) for (M _##i = (m), i; _##i && ((i = first(_##i)), true); _##i &= _##i - 1)
const int perms[6][3] = {{0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}};
long long visited = 0, capacity = 0, local = 0, unionCheck = 0;
struct Graph {
    W adj[48]{};
    void add(int i, int j) {
        adj[i] |= big(j);
        adj[j] |= big(i);
    }
    W grow(W s) const {
        W answer = s;
        while (s) {
            answer |= adj[__builtin_ctzll(s)];
            s &= s - 1;
        }
        return answer;
    }
    W ball3(int i) const { return grow(grow(adj[i] | big(i))); }
};
Graph root() {
    Graph g;
    g.add(24, 25);
    for (int i = 0; i < 18; i++) g.add(i, 18 + i / 3);
    for (int i = 0; i < 6; i++) g.add(18 + i, 24 + i / 3);
    return g;
}
const Graph initial = root();
bool survives(const int B[27], M marked) {
    visited++;
    Graph g = initial;
    M label[22], color[22];
    int z = 0;
    for (int e = 0; e < 27; e++) {
        int a = e / 3, b = B[e];
        if (marked & bit(e)) {
            g.add(a, b);

        } else {
            label[z] = bit(a) | bit(b);
            color[z] = bit(a / 3) | bit(b / 3);
            g.add(26 + z, a);
            g.add(26 + z, b);
            z++;
        }
    }
    assert(z == 22);

    M req[18];
    int slots[18];
    for (int i = 0; i < 18; i++) {
        req[i] = leaves & ~g.ball3(i);
        slots[i] = 2 * pop(g.adj[i] >> 26);
        if (pop(req[i] & sideA) > slots[i] || pop(req[i] & sideB) > slots[i]) return false;
    }
    capacity++;
    M near3[22], need[22], open[22];
    for (int u = 0; u < 22; u++) {
        W r = g.ball3(26 + u);
        near3[u] = r >> 26;
        need[u] = groups & ~(r >> 18);
        open[u] = all & ~(g.grow(r) >> 26);
    }
    M potential[22]{};
    for (int u = 0; u < 22; u++) {
        EACH (w, open[u])
            EACH (x, open[u] & ~near3[w] & ~(bit(w + 1) - 1)) {
                if (need[u] & ~(color[w] | color[x])) continue;
                M supply = label[w] | label[x];
                bool bad = false;
                EACH (i, label[u]) {
                    M rest = req[i] & ~supply;
                    if (pop(rest & sideA) > slots[i] - 2 || pop(rest & sideB) > slots[i] - 2)
                        bad = true;
                }
                if (!bad) potential[u] |= bit(w) | bit(x);
            }
        if (!potential[u]) return false;
    }
    local++;
    M reach[18]{};
    for (int u = 0; u < 22; u++)
        EACH (w, potential[u]) {
            if (potential[w] & bit(u))
                EACH (i, label[u]) reach[i] |= label[w];
        }
    for (int i = 0; i < 18; i++)
        if (req[i] & ~reach[i]) return false;
    unionCheck++;
    return true;
}
int main() {
    for (int code = 0; code < 1296; code++) {
        int B[27], digits = code;
        for (int r = 0; r < 3; r++)
            for (int c = 0; c < 3; c++) {
                int p = 0;
                if (r && c) {
                    p = digits % 6;
                    digits /= 6;
                }
                for (int a = 0; a < 3; a++) B[9 * r + 3 * a + c] = 9 + 3 * c + perms[p][a];
            }
        int choices[] = {1, 3, 4};
        for (int second : choices) {
            int free[25], n = 0;
            for (int e = 1; e < 27; e++)
                if (e != second) free[n++] = e;
            assert(n == 25);
            for (int a = 0; a < 23; a++)
                for (int b = a + 1; b < 24; b++)
                    for (int c = b + 1; c < 25; c++) {
                        M marked =
                            bit(0) | bit(second) | bit(free[a]) | bit(free[b]) | bit(free[c]);
                        if (survives(B, marked)) {
                            printf("SURVIVOR %d %u\n", code, marked);
                            return 1;
                        }
                    }
        }
    }
    printf("five cpu %.3f visited %lld capacity %lld local %lld survivors %lld\n",
           double(clock()) / CLOCKS_PER_SEC, visited, capacity, local, unionCheck);
    assert(visited == 1296LL * 3 * 2300);
    assert(local > 0 && unionCheck == 0);
}
