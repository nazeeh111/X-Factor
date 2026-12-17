// Independent q=4 test for the outstanding diameter-three, girth-six graph.
// Static graph on root edge 24,25 with parents 18..23, leaves 0..17,
// unspecified-edge vertices 26..47 (indexed z=0..21).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
using namespace std;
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
long long countAt[9];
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
struct Check {
    Graph g;
    int n;
    M req[18], stubs[18], types[22], color[22], open[22], need[22], near[22];
    int d[18];
    bool isolate;
    // Given complete choices for exceptional stubs, all remaining C
    // edges have ordinary ends. Every such edge gives each incident leaf
    // at most one new target on each side of the leaf partition.
    bool remaining(int p, int q) {
        countAt[5]++;
        M r[18], f[22]{};
        int t[18];
        for (int i = 0; i < 18; i++) {
            r[i] = req[i];
            t[i] = d[i];
        }
        auto connect = [&](int z, int w) {
            f[z] |= bit(w);
            f[w] |= bit(z);
            EACH (i, types[z]) {
                r[i] &= ~types[w];
                t[i]--;
            }
            EACH (i, types[w]) {
                r[i] &= ~types[z];
                t[i]--;
            }
        };
        if (!isolate) {
            connect(20, p);
            if (p != 21) connect(21, q);
        }
        for (int i = 0; i < 18; i++)
            if (pop(r[i] & sideA) > t[i] || pop(r[i] & sideB) > t[i]) return false;
        countAt[6]++;
        const M ordinary = bit(n) - 1;
        M potential[22]{};
        for (int z = 0; z < n; z++) {
            const int k = 2 - pop(f[z]);
            M missing = need[z];
            EACH (w, f[z]) missing &= ~color[w];
            if (!k) {
                if (missing) return false;
                continue;
            }
            auto enough = [&](M targets) {
                EACH (i, types[z]) {
                    int bound = t[i] - k;
                    M rest = r[i] & ~targets;
                    if (pop(rest & sideA) > bound || pop(rest & sideB) > bound) return false;
                }
                return true;
            };
            M candidates = open[z] & ordinary;
            EACH (u, f[z]) candidates &= ~near[u];
            if (k == 1) {
                EACH (w, candidates) {
                    if (!(missing & ~color[w]) && enough(types[w])) potential[z] |= bit(w);
                }
            } else {
                EACH (w, candidates) {
                    const M left = missing & ~color[w];
                    EACH (x, candidates & ~near[w] & ~(bit(w + 1) - 1)) {
                        if (!(left & ~color[x]) && enough(types[w] | types[x]))
                            potential[z] |= bit(w) | bit(x);
                    }
                }
            }
            if (!potential[z]) return false;
        }
        countAt[7]++;
        M reach[18]{};
        for (int z = 0; z < n; z++)
            EACH (w, potential[z]) {
                if (potential[w] & bit(z)) {
                    EACH (i, types[z]) reach[i] |= types[w];
                }
            }
        for (int i = 0; i < 18; i++)
            if (r[i] & ~reach[i]) return false;
        countAt[8]++;
        printf("p %d q %d\n", p, q);
        return true;
    }
    bool evaluate() {
        // Mandatory endpoint color supply. At most one missing group per
        // side unless P and Q can see one another directly.
        bool joined = false, separate = false;
        for (int z = n; z < 22; z++) {
            need[z] = groups & ~(g.ball3(26 + z) >> 18);
        }
        if (isolate) {
            if (need[21]) return false;
        } else {
            joined =
                !(need[20] & ~color[21]) && !(need[21] & ~color[20]) && !(color[20] & color[21]);
            separate = pop(need[20] & 56) <= 1 && pop(need[21] & 7) <= 1;
            if (!joined && !separate) return false;
        }
        countAt[2]++;
        M forceP = all, forceQ = all;
        for (int i = 0; i < 18; i++) {
            req[i] = leaves & ~g.ball3(i);
            stubs[i] = g.adj[i] >> 26;
            d[i] = 2 * pop(stubs[i] & (bit(n) - 1)) + (isolate ? 0 : pop(stubs[i] >> 20));
            if (isolate) {
                if (pop(req[i] & sideA) > d[i] || pop(req[i] & sideB) > d[i]) return false;
            } else {
                if (pop(req[i] & sideA) > d[i]) {
                    if (pop(req[i] & sideA) > d[i] + 1 || (types[20] & sideA & ~req[i]))
                        return false;
                    forceP &= stubs[i];
                    if (!forceP) return false;
                }
                if (pop(req[i] & sideB) > d[i]) {
                    if (pop(req[i] & sideB) > d[i] + 1 || (types[21] & sideB & ~req[i]))
                        return false;
                    forceQ &= stubs[i];
                    if (!forceQ) return false;
                }
            }
        }
        countAt[3]++;
        for (int z = 0; z < 22; z++) {
            W r = g.ball3(26 + z);
            need[z] = groups & ~(r >> 18);
            near[z] = r >> 26;
            open[z] = all & ~(g.grow(r) >> 26);
        }
        if (isolate) {
            countAt[4]++;
            return remaining(-1, -1);
        }
        if (joined && (open[20] & forceP & bit(21)) && (forceQ & bit(20))) {
            countAt[4]++;
            if (remaining(21, 20)) return true;
        }
        if (separate) {
            M optionsP = forceP & open[20] & (bit(n) - 1),
              optionsQ = forceQ & open[21] & (bit(n) - 1);
            EACH (p, optionsP)
                if (need[20] & ~color[p]) optionsP ^= bit(p);
            EACH (q, optionsQ)
                if (need[21] & ~color[q]) optionsQ ^= bit(q);
            if (optionsP && optionsQ) {
                countAt[4]++;
                EACH (p, optionsP)
                    EACH (q, optionsQ)
                        if (remaining(p, q)) return true;
            }
        }
        return false;
    }
};
void report(int kind, int idx) {
    printf("kind %d idx %d cpu %.3f counts", kind, idx, double(clock()) / CLOCKS_PER_SEC);
    for (int i = 0; i <= 8; i++) printf(" %lld", countAt[i]);
    puts("");
    fflush(stdout);
}
struct Fixture {
    int k = 0;
    int A[25], B[25];

    M P, Q;
    bool isolate;
    void append(int a, int b) {
        M both = bit(a) | bit(b);
        if ((P & both) == both || (Q & both) == both) return;
        assert(k < 25);

        A[k] = a;
        B[k++] = b;
    }
    // kind 0 single isolate. Kinds 1..5 central incidence,
    // kinds 6..8 no central incidence.
    bool create(int kind, int code) {
        isolate = !kind;
        const int L[9] = {-1, 0, 0, 0, 1, 1, 0, 0, 1}, R[9] = {-1, 0, 1, 2, 1, 2, 0, 1, 1};
        const M sets[3] = {bit(3) | bit(6), bit(1) | bit(3), bit(0) | bit(3)};
        if (isolate) {
            P = 0;
            Q = bit(0) | bit(3) | bit(9) | bit(12);
        } else {
            P = sets[L[kind]] | bit(9);
            Q = bit(0) | (sets[R[kind]] << 9);
            if (kind < 6) {
                append(0, 9);
                append(0, 10);
                append(1, 9);
                append(2, 11);
            } else {
                append(0, 10);
                append(0, 11);
                append(1, 9);
                append(2, 9);
            }
        }
        for (int r = 0; r < 3; r++)
            for (int c = 0; c < 3; c++) {
                int p = 0;
                if (r && c) {
                    p = code % 6;
                    code /= 6;
                    if (isolate && r == 1 && c == 1 && perms[p][0] == 0) return false;
                }
                if (!r && !c) {
                    if (!isolate) continue;
                    p = 2;
                }
                for (int a = 0; a < 3; a++) append(3 * r + a, 9 + 3 * c + perms[p][a]);
            }
        assert(k == (isolate ? 25 : 24));
        return true;
    }
    bool test(int kind, int idx) {
        Check S;
        S.isolate = isolate;
        S.n = isolate ? 21 : 20;
        Graph start = initial;
        auto attach = [&](int z, M type) {
            S.types[z] = type;
            S.color[z] = 0;
            EACH (i, type) {
                start.add(26 + z, i);
                S.color[z] |= bit(i / 3);
            }
        };
        if (!isolate) attach(20, P);
        attach(21, Q);
        for (M m = 15; m < bit(k);) {
            M mark = m, low = m & -m, inc = m + low;
            m = inc | (((m ^ inc) >> 2) / low);
            countAt[1]++;
            S.g = start;
            EACH (j, mark) S.g.add(A[j], B[j]);
            int z = 0;
            EACH (j, (bit(k) - 1) & ~mark) {
                S.types[z] = bit(A[j]) | bit(B[j]);
                S.color[z] = bit(A[j] / 3) | bit(B[j] / 3);
                S.g.add(26 + z, A[j]);
                S.g.add(26 + z, B[j]);
                z++;
            }
            if (!S.evaluate()) continue;
            printf("SURVIVOR %d %d %u\n", kind, idx, mark);
            return true;
        }
        return false;
    }
};
int main() {
    for (int kind = 0; kind < 9; kind++) {
        for (int idx = 0; idx < 1296; idx++) {
            Fixture F;
            if (!F.create(kind, idx)) continue;
            ++countAt[0];
            if (F.test(kind, idx)) {
                report(kind, idx);
                return 1;
            }
        }
        report(kind, 1296);
    }
    assert(countAt[0] == 11232 && countAt[1] == 121099968);
    assert(countAt[6] > 0 && countAt[8] == 0);
}
