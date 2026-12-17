// Exhaustive obstruction, orders 48 through 53. See argument.md.
// GCC or Clang, C++17. Compile with assertions enabled.
#ifdef NDEBUG
#error "The finite check requires assertions"
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

using namespace std;
using M = uint64_t;
constexpr M bit(int i) {
    return M(1) << i;
}
inline int pop(M a) {
    return __builtin_popcountll(a);
}
inline int low(M a) {
    return __builtin_ctzll(a);
}
// Iterate over a copy of a vertex set. low(k) gives the present index.
#define each(k, w) for (M k = (w); k; k &= k - 1)
constexpr M A = bit(9) - 1, B = A << 9, leaves = A | B, Z = (bit(45) - 1) ^ leaves,
            parents = (bit(51) - bit(45));

// Leaves 0..17, final layer 18..44-defect, parents 45..50, roots 51,52.
struct Search {
    const int defect, q, end;
    const bool relax;
    long long shapes = 0, crosses = 0, contacts = 0, profiles = 0, joined = 0, possible = 0;
    long long cores = 0, nodes = 0, capacity = 0, degree = 0, branches = 0;

    M N[53]{};
    // Of the untouched leaves of a group try only the first, index used[i].
    int used[6]{}, m[9]{}, loads[18]{};
    void flip(int a, int b) {
        N[a] ^= bit(b);
        N[b] ^= bit(a);
    }
    M adj(M s) const {
        M r = 0;
        each (t, s) r |= N[low(t)];
        return r;
    }
    M ball2(int u) const { return N[u] | adj(N[u]) | bit(u); }
    M ball3(int u) const {
        M r = ball2(u);
        return r | adj(r);
    }
    M ball4(int u) const {
        M r = ball3(u);
        return r | adj(r);
    }
    void finish();
    // special is the first ordinary vertex. want[x][j] is the number of
    // pending ordinary meetings from leaf x to the opposite group j.
    int want[18][6]{}, special = 0;
    void assign(int p, int z);
    void preset(int e, int z);
    void domains(int z);
    void exceptional(int z, int floor, int a, int b);
    void choose(int z, int t, int a, int b, int more);
    void insert(int cell, int given = 0, int after = 0);
    void census(int s, int have);
    Search(int d, int count, bool weak) : defect(d), q(count), end(45 - d), relax(weak) {
        flip(51, 52);
        for (int i = 0; i < 6; i++) flip(45 + i, 51 + i / 3);
        for (int a = 0; a < 18; a++) flip(a, 45 + a / 3);
    }
};

// Attempt to reach every other leaf by length <= 3. All remaining
// edges join ordinary vertices, each with exactly one A and one B leaf.
void Search::finish() {
    ++nodes;
    int spare[45]{};
    M active = 0, missing[18]{}, allowed[45]{};
    for (int z = 18; z < end; z++) {
        spare[z] = 4 - pop(N[z]);
        if (spare[z]) {
            assert(spare[z] > 0 && pop(N[z] & A) == 1 && pop(N[z] & B) == 1);
            active |= bit(z);
        }
    }
    for (int z = 18; z < end; z++) allowed[z] = active;
    for (int x = 0; x < 18; x++) {
        missing[x] = leaves & ~ball3(x);
        int stubs = 0;
        each (z, N[x] & active) stubs += spare[low(z)];
        for (M side : {A, B}) {
            M need = missing[x] & side;
            if (pop(need) > stubs) return;
            if (pop(need) == stubs && stubs) {
                // Every remaining stub next to x must meet a missing leaf.
                M partners = adj(need);
                each (z, N[x] & active) allowed[low(z)] &= partners;
            }
        }
    }
    ++capacity;
    each (u, active) allowed[low(u)] &= ~ball4(low(u));
    each (u, active) {
        int z = low(u);
        each (v, allowed[z])
            if (!(allowed[low(v)] & bit(z))) allowed[z] &= ~bit(low(v));
        if (pop(allowed[z]) < spare[z]) return;
    }
    ++degree;
    // The control drops the last test. This must leave unresolved cases.
    if (relax) {
        fprintf(stderr, "Unresolved without leaf pairs, n=%d q=%d\n", 53 - defect, q);
        exit(2);
    }
    // A fixed pair has at most 3 x 3 ways to choose the middle edge.
    int best = 10, from = -1, to = -1;
    for (int x = 0; x < 18; x++)
        each (t, missing[x] & (bit(x) - 1)) {
            int y = low(t), count = 0;
            each (z, N[x] & active) count += pop(allowed[low(z)] & N[y]);
            if (!count) return;
            if (count < best) {
                best = count;
                from = x;
                to = y;
            }
        }
    // A surviving partial assignment defeats this test. Never infer a proof from it.
    if (from < 0) {
        fprintf(stderr, "Unresolved leaf cover at q=%d\n", q);
        exit(2);
    }
    ++branches;
    each (u, N[from] & active)
        each (v, allowed[low(u)] & N[to]) {
            flip(low(u), low(v));
            finish();
            flip(low(u), low(v));
        }
}

// Complete all meetings of the leaf layers through ordinary last vertices.
void Search::assign(int p, int z) {
    if (p == 9) {
        assert(z == end);
        for (int x = 0; x < 18; x++) assert(pop(N[x]) == 4);
        ++cores;
        finish();
        return;
    }
    int i = p / 3, j = p % 3 + 3;
    int a = 0, b = 0;
    while (a < 3 && !want[3 * i + a][j]) ++a;
    if (a == 3) {
        for (b = 0; b < 3; b++) assert(!want[3 * j + b][i]);
        assign(p + 1, z);
        return;
    }
    int x = 3 * i + a, a0 = used[i], b0 = used[j];
    M blocked = ball3(x);
    used[i] = max(a0, a + 1);
    --want[x][j];
    for (b = 0; b <= min(b0, 2); ++b) {
        int y = 3 * j + b;
        if (!want[y][i] || (bit(y) & blocked)) continue;
        used[j] = max(b0, b + 1);
        --want[y][i];
        flip(x, z);
        flip(y, z);
        assign(p, z + 1);
        flip(x, z);
        flip(y, z);
        ++want[y][i];
    }
    ++want[x][j];
    used[i] = a0;
    used[j] = b0;
}

// Complete stubs on special vertices before enumerating ordinary contacts.
// All last vertices at or beyond special are ordinary.
void Search::preset(int e, int z) {
    while (e < special && pop(N[e]) == 4) {
        if (parents & ~ball3(e)) return;
        ++e;
    }
    if (e == special) {
        ++joined;
        // Any new route of length <=3 from a special to a missing leaf
        // either uses a new ordinary meeting at one of its leaf contacts,
        // or the remaining stub at its ordinary neighbor.
        for (int h = 18; h < special; h++) {
            M miss = leaves & ~ball3(h);
            M w = N[h] & Z;
            int allowance = w ? 4 - pop(N[low(w)]) : 0;
            int cap[6]{};
            each (x, N[h] & leaves)
                for (int i = 0; i < 6; i++) cap[i] += want[low(x)][i];
            int deficit[2]{};
            for (int i = 0; i < 6; i++) {
                int need = pop(miss & (7ULL << (3 * i))) - cap[i];
                if (need > 0) {
                    if (!allowance || (N[low(w)] & (7ULL << (3 * i)))) return;
                    deficit[i / 3] += need;
                }
            }
            if (deficit[0] > allowance || deficit[1] > allowance) return;
        }
        ++possible;
        assign(0, z);
        return;
    }
    assert(pop(N[e]) == 3);
    M miss = parents & ~ball3(e);
    // Already created vertex (special or ordinary).
    each (k, ((bit(z) - bit(18)) & ~ball4(e))) {
        int w = low(k);
        if (pop(N[w]) == 4 || (miss & ~adj(N[w] & leaves))) continue;
        flip(e, w);
        preset(e + 1, z);
        flip(e, w);
    }
    // Fresh ordinary meeting. It supplies at most one parent color each side.
    if (pop(miss & (7ULL << 45)) > 1 || pop(miss & (7ULL << 48)) > 1) return;
    M avail = leaves & ~ball3(e);
    each (k, avail & A) {
        int x = low(k), i = x / 3, old = used[i];
        if (x % 3 > old) continue;
        each (h, avail & B & ~ball3(x)) {
            int y = low(h), j = y / 3, prev = used[j];
            if (y % 3 > prev || !want[x][j] || !want[y][i] || (miss & ~(N[x] | N[y]))) continue;
            --want[x][j];
            --want[y][i];
            used[i] = max(old, x % 3 + 1);
            used[j] = max(prev, y % 3 + 1);
            flip(z, x);
            flip(z, y);
            flip(z, e);
            preset(e + 1, z + 1);
            flip(z, x);
            flip(z, y);
            flip(z, e);
            ++want[x][j];
            ++want[y][i];
            used[i] = old;
            used[j] = prev;
        }
    }
}

void Search::domains(int z) {
    // Every path of length three from a root to the opposite layer B
    // uses its central edge or a cross edge. To Z, use the A contacts.
    // Lower bound on cycles through the edge from each parent to its root.
    int cycle[6]{};
    for (int x = 0; x < 18; x++)
        each (h, N[x] & leaves) cycle[low(h) / 3] += loads[x];
    for (int u = 18; u < z; u++)
        each (h, N[u] & leaves) cycle[low(h) / 3] += pop(N[u] & (low(h) < 9 ? A : B)) - 1;
    for (int c : cycle)
        if (c > q) return;

    ++contacts;
    special = z;
    int surplus[2][4]{}, mult[2]{};
    for (int x = 0; x < 18; x++) {
        int side = x / 9, first = side ? 0 : 3;
        for (int j = first; j < first + 3; j++) want[x][j] = 1;
        each (h, N[x] & leaves) --want[x][low(h) / 3];
        each (h, N[x] & Z) {
            M opposite = N[low(h)] & (side ? A : B);
            each (k, opposite) --want[x][low(k) / 3];
            for (int j = 1; j < pop(opposite); j++) {
                assert(mult[side] < 4);
                surplus[side][mult[side]++] = x;
            }
        }
    }
    assert(mult[0] == mult[1] && mult[0] <= 4);
    int t = mult[0];
    // Leaf order gives a sorted list. Each permutation distributes extras
    // to blocks, without requiring the two listed leaves to touch.
    auto *l = surplus[0], *r = surplus[1];
    do {
        for (int j = 0; j < t; j++) {
            ++want[l[j]][r[j] / 3];
            ++want[r[j]][l[j] / 3];
        }
        bool ok = true;
        for (int x = 0; x < 18; x++) {
            int offset = x < 9 ? 3 : 0;
            int n = 0;
            for (int c = offset; c < offset + 3; c++) {
                if (want[x][c] < 0) ok = false;
                n += want[x][c];
            }
            assert(n == 4 - pop(N[x]));
        }
        if (ok) {
            ++profiles;
            preset(18, z);
        }
        for (int j = 0; j < t; j++) {
            --want[l[j]][r[j] / 3];
            --want[r[j]][l[j] / 3];
        }
    } while (next_permutation(r, r + t));
}

// A special vertex is described by nonempty masks of its A and B parent
// colors, in nondecreasing mask order. Contacts must come from different groups.
void Search::choose(int z, int t, int a, int b, int more) {
    if (!more) {
        exceptional(z + 1, t, a, b);
        return;
    }
    int i = __builtin_ctz(unsigned(more)), old = used[i];
    for (int j = 0; j <= min(2, old); j++) {
        int x = 3 * i + j;
        if (pop(N[x]) == 4 || ball4(z) & bit(x)) continue;
        used[i] = max(old, j + 1);
        flip(x, z);
        choose(z, t, a, b, more & (more - 1));
        flip(x, z);
    }
    used[i] = old;
}
void Search::exceptional(int z, int floor, int a, int b) {
    if (a == 0 && b == 0) {
        domains(z);
        return;
    }
    for (int mask = floor; mask < 64; mask++) {
        int i = pop(mask & 7), j = pop(mask >> 3);
        if (i * j == 0 || i + j < 3 || i + j > 4 || i > a + 1 || j > b + 1) continue;
        choose(z, mask, a - i + 1, b - j + 1, mask);
    }
}

// Emit each block matching in increasing order of its left leaf.
void Search::insert(int p, int given, int after) {
    if (p == 9) {
        ++crosses;
        exceptional(18, 0, defect - q, defect - q);
        return;
    }
    if (given == m[p]) {
        insert(p + 1);
        return;
    }
    int i = p / 3, j = p % 3 + 3;
    int a0 = used[i], b0 = used[j];
    for (int a = after; a <= min(2, a0); a++)
        for (int b = 0; b <= min(2, b0); b++) {
            int x = i * 3 + a, y = j * 3 + b;
            if (loads[x] >= 3 || loads[y] >= 3 || ball4(x) & bit(y)) continue;
            used[i] = max(a0, a + 1);
            used[j] = max(b0, b + 1);
            ++loads[x];
            ++loads[y];
            flip(x, y);
            insert(p, given + 1, a + 1);
            flip(x, y);
            --loads[x];
            --loads[y];
            used[i] = a0;
            used[j] = b0;
        }
}

// Keep a minimum under row and column permutations and matrix transposition.
void Search::census(int s, int have) {
    if (s < 9) {
        for (int n = 0; n <= min(3, q - have); n++) {
            m[s] = n;
            census(s + 1, have + n);
        }
        return;
    }
    if (have != q) return;
    array<int, 3> a = {0, 1, 2}, b = a;
    do {
        do {
            for (int t = 0; t < 2; t++) {
                for (int i = 0; i < 9; i++) {
                    int v = t ? m[3 * b[i % 3] + a[i / 3]] : m[3 * a[i / 3] + b[i % 3]];
                    if (v < m[i]) return;
                    if (v > m[i]) break;
                }
            }
        } while (next_permutation(b.begin(), b.end()));
    } while (next_permutation(a.begin(), a.end()));
    ++shapes;
    insert(0);
}

int main(int argc, char **argv) {
    const bool relax = argc == 2 && strcmp(argv[1], "--omit-leaf-pairs") == 0;
    if (argc != 1 && !relax) return 64;
    for (int d = 0; d <= 5; d++)
        for (int q = d; q >= (d + 1) / 2; q--) {
            Search s(d, q, relax);
            s.census(0, 0);
            printf("%d %d %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld\n", 53 - d, q,
                   s.shapes, s.crosses, s.contacts, s.profiles, s.joined, s.possible, s.cores,
                   s.nodes, s.capacity, s.degree, s.branches);
            fflush(stdout);
        }
}
