// Independent search over a necessary configuration, not a graph construction.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace std;
// Vertex sets are 48-bit masks. 0,1 form the chosen edge, 2..7 are
// parents, 8..25 leaves. C consists of x=26, D=27..32 and E=33..47.
// P contains the leaves of x and F the other ends of their two arrows.
// Y contains the twelve remaining leaves.
using U = uint64_t;
constexpr U b(int v) {
    return U(1) << v;
}
constexpr int n = 48;
inline int pc(U m) {
    return __builtin_popcountll(m);
}
inline int lo(U m) {
    return __builtin_ctzll(m);
}
#define FOR(v, mask) for (U m_##v = (mask), v; m_##v && (v = lo(m_##v), true); m_##v &= m_##v - 1)
constexpr U A = b(17) - b(8), B = b(26) - b(17), L = A | B;
constexpr U C = b(48) - b(26), D = b(33) - b(27), E = b(48) - b(33);
constexpr U P = b(8) | b(11) | b(17) | b(20), F = b(14) | b(23), Y = L & ~(P | F);
constexpr int arm[] = {8, 11, 17, 20}, base[] = {8, 11, 11, 17, 20, 20};
U adj[n];
inline void edge(int i, int j) {
    adj[i] |= b(j);
    adj[j] |= b(i);
}
inline void cut(int i, int j) {
    adj[i] ^= b(j);
    adj[j] ^= b(i);
}
inline U N(U mask) {
    U r = 0;
    FOR (v, mask) r |= adj[v];
    return r;
}
inline U ball(int x, int d = 3) {
    U m = b(x);
    while (d--) m |= N(m);
    return m;
}
inline int col(int l) {
    return (l - 8) / 3;
}
inline int cols(U mask) {
    int r = 0;
    FOR (l, mask & L) r |= 1 << col(l);
    return r;
}
inline bool valid(int x) {
    // A nonbacktracking search to depth three. Third-level endpoints
    // avoid depths zero to two and can occur twice in different branches.
    U near = b(x) | adj[x], twice = 0, seen = 0;
    FOR (a, adj[x]) {
        U two = adj[a] ^ b(x);
        if (two & near) return false;
        near |= two;
    }
    FOR (a, adj[x]) {
        U group = 0;
        FOR (t, adj[a] ^ b(x)) {
            U three = adj[t] ^ b(a);
            if (three & (near | group | twice)) return false;
            group |= three;
        }
        twice |= group & seen;
        seen |= group;
    }
    return pc(twice) <= 5;
}
bool check() {
    for (int i = 0; i < n; i++)
        if (pc(adj[i]) > 4 || !valid(i)) return false;
    return true;
}
int q, extra, spare[2];
bool relax = false, labelled = false;
long long layouts_tried, layouts_kept, four_groups, joins[4], survivors;
void solve();
void layout(int mergeU, int mergeV) {
    // In the control, replay a fixed layout and search its assignments.
    if (relax) {
        if (mergeU != 30 || mergeV != 31) return;
        int contact[] = {18, 24, 25, 12, 15, 16};
        for (int i = 0; i < 6; i++)
            if (!(adj[27 + i] & b(contact[i]))) return;
    }
    // Six D vertices have 11 or 12 edges to E. The marked targets have 4.
    // One forced overlap if none of D has an extra contact.
    int k = 33, first = -1;
    for (int u : {27, 28, 29, 30, 31, 32, 14, 23}) {
        int slots = u < 26 ? 2 : 4 - pc(adj[u]);
        for (int h = 0; h < slots; h++) {
            if (!h && u == mergeU) first = k;
            edge(u, !h && u == mergeV ? first : k++);
        }
    }
    assert(k == 48);
    ++layouts_tried;
    if (check()) {
        ++layouts_kept;
        solve();
    }
    FOR (v, E)
        FOR (u, adj[v]) cut(v, u);
}
int inds[] = {27, 28, 29, 30, 31, 32, 14, 23};
void layouts() {
    if ((ball(26) & L) != L || !check()) return;
    for (int u : arm)
        if ((cols(N(adj[u] & C) | adj[u]) | (u < 17 ? 7 : 56)) != 63) return;
    spare[0] = spare[1] = 4 - q;
    FOR (v, D) {
        spare[0] -= pc(adj[v] & A) - 1;
        spare[1] -= pc(adj[v] & B) - 1;
    }
    if (spare[0] < 0 || spare[1] < 0) return;
    if (extra)
        layout(-1, -1);
    else
        for (int i = 0; i < 8; i++)
            for (int j = i + 1; j < 8; j++) layout(inds[i], inds[j]);
}
void attachD(int v, U touched) {
    if (v == 33) {
        layouts();
        return;
    }
    int p = base[v - 27], side = p < 17 ? 0 : 1;
    U opposite = Y & (side ? A : B);
    FOR (l, opposite) {
        if (col(l) % 3 == 2 && (p == 8 || p == 17)) continue;
        // Interchanging two unused, unmarked leaves of one color changes nothing.
        if (!labelled && l % 3 == 1 && !(touched & b(l - 1))) continue;
        edge(v, l);
        if (!extra)
            FOR (z, Y) {
                if (col(z) == col(l) || col(z) == col(p)) continue;
                if ((opposite & b(z)) && z < l) continue;
                if (!labelled && z % 3 == 1 && !(touched & b(z - 1))) continue;
                if (pc(adj[z]) >= 4) continue;
                extra = 1;
                edge(v, z);
                attachD(v + 1, touched | b(l) | b(z));
                cut(v, z);
                extra = 0;
            }
        if (pc(adj[l]) <= 4) attachD(v + 1, touched | b(l));
        cut(v, l);
    }
}
void run(int i, int j, int r = -1, int s = -1) {
    q = i < 0 ? 2 : (r < 0 ? 3 : 4);
    fill(adj, adj + n, 0);
    edge(0, 1);
    for (int t = 0; t < 6; t++) {
        edge(t / 3, 2 + t);
        for (int k = 0; k < 3; k++) edge(2 + t, 8 + 3 * t + k);
    }
    for (int a : arm) edge(26, a);
    edge(8, 23);
    edge(17, 14);
    if (q >= 3) edge(9 + 3 * i, 18 + 3 * j);
    if (q == 4) edge(9 + 3 * r + (r == i), 18 + 3 * s + (s == j));
    for (int t = 0; t < 6; t++) edge(27 + t, base[t]);
    U marked = 0;
    FOR (l, Y)
        if (adj[l] & L) marked |= b(l);
    attachD(27, marked);
}
// 1, 7 or 21 subsets of the remaining arrow positions.
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--labelled"))
            labelled = true;
        else if (!strcmp(argv[i], "--relax"))
            relax = true;
        else
            return 2;
    }
    puts("arrows layouts kept four_groups joins_1 joins_2 joins_3 joins_4 survivors");
    for (int k = 2; k <= (relax ? 2 : 4); k++) {
        layouts_tried = layouts_kept = four_groups = survivors = 0;
        fill(joins, joins + 4, 0);
        if (k == 2) run(-1, -1);
        for (int a = 0; a < 9; a++)
            if (a != 2 && a != 6) {
                if (k == 3) run(a / 3, a % 3);
                if (k == 4)
                    for (int r = a + 1; r < 9; r++)
                        if (r != 2 && r != 6) run(a / 3, a % 3, r / 3, r % 3);
            }
        printf("%d %lld %lld %lld", k, layouts_tried, layouts_kept, four_groups);
        for (long long j : joins) printf(" %lld", j);
        printf(" %lld\n", survivors);
        fflush(stdout);
    }
    return relax ? 2 : 0;
}

struct Group {
    U add[4];
    int ex[2];
};
struct Arm {
    int k;
    int v[4];
    U need;
    vector<Group> choices;
};
Arm arms[4];
vector<U> options[n];
inline bool necessary(int v) {
    U m = adj[v] & L;
    // A vertex of C needs all six parent colors among its own and neighboring leaves.
    return cols(m | N(adj[v])) == 63;
}
inline bool legal(int v) {
    U m = adj[v] & L;
    // Cannot use two leaves in one color, or a neighbor's color.
    if (pc(m) != pc(cols(m)) || (cols(m) & cols(N(adj[v] & C)))) return false;
    return true;
}
void makeOptions(int v) {
    // In advance of the E assignments, forbid short cycles on a new edge.
    auto &opt = options[v];
    opt.clear();
    U start = adj[v] & F, forbid = ball(v, 4);
    U avail = Y & ~forbid;
    // List all possible complete contacts of v with the leaves.
    U part[2][24];
    int k[2] = {0, 0};
    for (int t = 0; t < 2; t++) {
        U mask = t ? B : A;
        if (start & mask) {
            part[t][k[t]++] = 0;
            if (spare[t])
                FOR (l, avail & mask) part[t][k[t]++] = b(l);
        } else {
            FOR (l, avail & mask) {
                part[t][k[t]++] = b(l);
                if (spare[t])
                    FOR (h, (avail & mask) & (b(l) - 1))
                        if (col(h) != col(l)) part[t][k[t]++] = b(l) | b(h);
            }
        }
    }
    for (int i = 0; i < k[0]; i++)
        for (int j = 0; j < k[1]; j++) {
            U s = part[0][i] | part[1][j];
            if (pc(adj[v]) + pc(s) > 4) continue;
            FOR (l, s) edge(v, l);
            if (legal(v) && valid(v) && (pc(adj[v]) < 4 || necessary(v))) opt.push_back(s);
            FOR (l, s) cut(v, l);
        }
}
void group(int a, int k, U need, Group &g) {
    Arm &ar = arms[a];
    if (k == ar.k) {
        if (need) return;

        FOR (d, adj[arm[a]] & D)
            if (!necessary(d)) return;
        for (int i = 0; i < k; i++)
            if (!valid(ar.v[i])) return;
        if (!valid(arm[a])) return;
        ar.choices.push_back(g);
        return;
    }
    int v = ar.v[k];
    U required[2] = {need & A, need & B};
    for (int t = 0; t < 2; t++)
        if (pc(required[t]) > ar.k - k + spare[t] - g.ex[t]) return;
    // Adjacent entries with the same fixed neighbors may be exchanged.
    bool same = k && ((adj[v] & ~Y) == (adj[ar.v[k - 1]] & ~Y));
    for (U m : options[v]) {
        if (!labelled && same && m < g.add[k - 1]) continue;
        int ea = pc((m | adj[v]) & A) - 1, eb = pc((m | adj[v]) & B) - 1;
        if (ea + g.ex[0] > spare[0] || eb + g.ex[1] > spare[1]) continue;
        U left = need & ~m;
        if (pc(left & A) > ar.k - k - 1 + spare[0] - g.ex[0] - ea) continue;
        if (pc(left & B) > ar.k - k - 1 + spare[1] - g.ex[1] - eb) continue;
        bool ok = true;
        FOR (l, m)
            if (pc(adj[l]) >= 4) ok = false;
        if (!ok) continue;
        FOR (l, m) edge(v, l);
        if (valid(v)) {
            g.add[k] = m;
            g.ex[0] += ea;
            g.ex[1] += eb;
            group(a, k + 1, left, g);
            g.ex[0] -= ea;
            g.ex[1] -= eb;
        }
        FOR (l, m) cut(v, l);
    }
}
void combine();
void solve() {
    FOR (v, E) {
        makeOptions(v);
        if (options[v].empty()) return;
    }

    for (int a = 0; a < 4; a++) {
        Arm &ar = arms[a];
        ar.k = 0;
        ar.need = relax ? 0 : Y & ~ball(arm[a]);
        FOR (v, ball(arm[a], 2) & E) {
            assert(ar.k < 4);
            ar.v[ar.k++] = v;
        }
        assert(ar.k <= 4);
        ar.choices.clear();
        Group g = {};
        group(a, 0, ar.need, g);
        if (ar.choices.empty()) return;
    }

    ++four_groups;
    combine();
}

int order[] = {0, 1, 2, 3};
void linkGroups(int k, U assigned) {
    if (k == 4) {
        if (!check()) return;
        ++survivors;
        puts(relax ? "relaxed partial neighborhood" : "UNRESOLVED partial neighborhood");
        for (U m : adj) printf("%llu ", (unsigned long long)m);
        puts("");
        exit(relax ? 0 : 1);
    }
    auto &ar = arms[order[k]];
    for (const Group &g : ar.choices) {

        int count = 0, vtx[4];
        U leaves = 0;
        bool ok = true;
        for (int i = 0; i < ar.k; i++) {
            int v = ar.v[i];
            U m = g.add[i];
            if (assigned & b(v)) {
                if ((adj[v] & Y) != m) ok = false;
                continue;
            }
            count++;
            vtx[count - 1] = v;
            leaves |= m;
            FOR (l, m) {
                edge(v, l);
                if (pc(adj[l]) > 4) ok = false;
            }
            spare[0] -= pc(adj[v] & A) - 1;
            spare[1] -= pc(adj[v] & B) - 1;
            if (spare[0] < 0 || spare[1] < 0) {
                ok = false;
                break;
            }
        }
        if (ok) {
            FOR (l, leaves) {
                if (pc(adj[l]) == 4) {
                    // Every leaf must reach all three opposite parents.
                    int mask = l < 17 ? 56 : 7;
                    if ((cols(adj[l] | N(adj[l] & C)) & mask) != mask) {
                        ok = false;
                        break;
                    }
                }
                if (!valid(l)) {
                    ok = false;
                    break;
                }
            }
        }
        if (ok) {
            for (int j = 0; j < count; j++)
                if (!valid(vtx[j])) ok = false;
        }
        if (ok) {
            ++joins[k];
            U newset = assigned;
            for (int j = 0; j < count; j++) newset |= b(vtx[j]);
            linkGroups(k + 1, newset);
        }
        for (int j = 0; j < count; j++) {
            int v = vtx[j];
            spare[0] += pc(adj[v] & A) - 1;
            spare[1] += pc(adj[v] & B) - 1;
            FOR (l, adj[v] & Y) cut(v, l);
        }
    }
}
void combine() {
    sort(order, order + 4, [](int i, int j) {
        auto a = arms[i].choices.size(), b = arms[j].choices.size();
        return a == b ? i < j : a < b;
    });
    linkGroups(0, 0);
}
