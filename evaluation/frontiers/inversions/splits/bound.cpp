// Conditional exclusion of a ball of machine orders around the supplied witness.
// C++17, one thread. No external solver.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace proof {
using namespace std;
constexpr int M = 15, J = 30, N = M * J;
constexpr int H = 1782, CMAX = 13, INF = 20000;
constexpr unsigned ALL = (1u << M) - 1;
using Profile = array<int, M>;
using Row = array<int, J>;

void require(bool ok, const string& message) {
    if (!ok) throw runtime_error(message);
}

struct Data {
    array<int, N> p{}, pred{}, succ{};
    explicit Data(const string& path) {
        ifstream in(path);
        require(bool(in), "Cannot read input");
        array<int, N> m{}, duration{}, start{}, id{};
        array<vector<pair<int,int>>, M> chains;
        unsigned seen = 0;
        int objective = 0;
        for (int i = 0; i < N; ++i) {
            string line, trailing;
            require(bool(getline(in, line)), "Missing operation");
            istringstream fields(line);
            require(bool(fields >> m[i] >> duration[i] >> start[i]) && !(fields >> trailing),
                    "Expected machine, duration, start");
            require(0 <= m[i] && m[i] < M && 0 < duration[i] && duration[i] <= H+1 &&
                    0 <= start[i] && start[i] <= H+1, "Out of range");
            if (i % M == 0) seen = 0;
            require(!(seen & (1u << m[i])), "Repeated machine in job");
            seen |= 1u << m[i];
            if (i % M != 0)
                require(start[i-1] + duration[i-1] <= start[i], "Job overlap");
            chains[m[i]].emplace_back(start[i], i);
            objective = max(objective, start[i] + duration[i]);
        }
        string extra;
        require(!(in >> extra), "Unexpected extra input");
        require(objective == H+1, "Incorrect witness makespan");
        for (int a = 0; a < M; ++a) {
            auto& chain = chains[a];
            require(chain.size() == J, "Incomplete machine");
            sort(chain.begin(), chain.end());
            int end = 0;
            for (int j = 0; j < J; ++j) {
                int i = chain[j].second;
                require(start[i] >= end, "Machine overlap");
                end = start[i] + duration[i];
                int u = a * J + j;
                id[i] = u;
                p[u] = duration[i];
            }
        }
        for (int i = 0; i < N; ++i) {
            pred[id[i]] = (i % M == 0 ? -1 : id[i-1]);
            succ[id[i]] = (i % M == M-1 ? -1 : id[i+1]);
        }
    }
};

// The cost charged when appending j is the number of still unplaced
// operations with original rank less than j.
struct Machine {
    struct Edge { int rank, to; };
    struct Vertex { int first, stop; };
    vector<Vertex> vertices;
    vector<Edge> edges;
    vector<int> early, late, terminal;
    void build(int cap) {
        require(0 <= cap && cap <= CMAX && early.empty(), "Invalid DP initialization");
        using Key = pair<unsigned,int>;
        vector<Key> keys;
        map<Key,int> ids;
        auto insert = [&](unsigned mask, int cost) {
            Key key{mask, cost};
            auto item = ids.emplace(key, int(keys.size()));
            if (item.second) keys.push_back(key);
            return item.first->second;
        };
        constexpr unsigned FULL = (1u << J) - 1;
        insert(0, 0);
        terminal.assign(cap+1, -1);
        for (int i = 0; i < int(keys.size()); ++i) {
            auto [mask, c] = keys[i];
            if (mask == FULL) {
                terminal[c] = i;
                continue;
            }
            require(i == int(vertices.size()), "Unexpected topological order");
            int first = int(edges.size());
            for (int j = 0; j < J && c <= cap; ++j) {
                unsigned bit = 1u << j;
                if (mask & bit) continue;
                int v = insert(mask | bit, c++);
                require(v > i, "Invalid DP edge");
                edges.push_back({j, v});
            }
            vertices.push_back({first, int(edges.size())});
        }
        for (int v : terminal) require(v >= int(vertices.size()), "Missing terminal");
        early.resize(keys.size());
        late.resize(keys.size());
    }

    // r and d are release dates and completion deadlines. f and s are
    // supported earliest finishes and latest starts. Return minimum feasible
    // cost within [lo, cap], or -1 if the domain is empty.
    int filter(const int* r, const int* d, const int* p, int lo, int horizon,
               Row& f, Row& s) {
        fill(early.begin(), early.end(), INF);
        early[0] = 0;
        const int n = int(vertices.size());
        for (int i = 0; i < n; ++i) {
            int t = early[i];
            if (t == INF) continue;
            auto [first, stop] = vertices[i];
            for (int a = first; a < stop; ++a) {
                auto [j, v] = edges[a];
                int finish = max(t, r[j]) + p[j];
                early[v] = min(early[v], finish <= d[j] ? finish : INF);
            }
        }
        int best = -1;
        for (int c = 0; c < int(terminal.size()); ++c) {
            int v = terminal[c];
            late[v] = c >= lo ? horizon : -1;
            if (c >= lo && best < 0 && early[v] <= horizon) best = c;
        }
        if (best < 0) return -1;
        f.fill(INF);
        s.fill(-1);
        for (int i = n-1; i >= 0; --i) {
            int t = early[i], latest = -1;
            if (t != INF) {
                auto [first, stop] = vertices[i];
                for (int a = first; a < stop; ++a) {
                    auto [j, v] = edges[a];
                    int finish = max(t, r[j]) + p[j];
                    int limit = min(late[v], d[j]);
                    if (finish <= limit) {
                        f[j] = min(f[j], finish);
                        s[j] = max(s[j], limit - p[j]);
                        latest = max(latest, limit - p[j]);
                    }
                }
            }
            late[i] = latest;
        }
        return best;
    }
};

struct Box {
    array<int, N> r{}, d{};
    Profile lo{}, hi{};
    unsigned dirty = ALL;
    Box(int cap, int horizon) {
        hi.fill(cap);
        d.fill(horizon);
    }

    // Supplied counts are used ONLY at the improvement horizon.
    bool budget(int bound) {
        const array<int, CMAX+1> need{0,14,8,3,1};
        array<int, CMAX+1> must{}, can{};
        for (int a = 0; a < M; ++a) {
            if (lo[a] > hi[a]) return false;
            for (int k = 1; k <= lo[a]; ++k) ++must[k];
            for (int k = 1; k <= hi[a]; ++k) ++can[k];
        }
        int lower = 0;
        for (int k = 1; k <= CMAX; ++k) {
            if (can[k] < need[k]) return false;
            lower += max(must[k], need[k]);
        }
        if (lower > bound) return false;
        for (int a = 0; a < M; ++a) {
            int l = lo[a], h = hi[a], amount = lower;
            for (int k = lo[a]+1; k <= hi[a]; ++k) {
                if (must[k] >= need[k]) ++amount;
                if (amount > bound) {
                    h = k-1;
                    break;
                }
                if (can[k] == need[k]) l = k;
            }
            if (l != lo[a] || h != hi[a]) {
                lo[a] = l;
                hi[a] = h;
                dirty |= 1u << a;
            }
        }
        return true;
    }
};

struct Solver {
    const Data& data;
    array<Machine, CMAX+1> dp;
    long long calls = 0, nodes = 0, closed = 0, open = 0;
    array<long long, CMAX+1> splits{};
    int max_depth = 0;
    long long time_splits=0;
    string trace;
    explicit Solver(const Data& data, int max_cap) : data(data) {
        for (int c = 0; c <= max_cap; ++c) dp[c].build(c);
    }

    // A negative bound disables ALL aggregate movement assumptions for tests.
    bool propagate(Box& b, int horizon, int bound) {
        if (bound >= 0) {
            if (horizon != H) throw runtime_error("Wrong horizon for movement premises");
            if (!b.budget(bound)) return false;
        }
        unsigned todo = b.dirty;
        while (b.dirty) {
            if (!todo) todo = b.dirty;
            int a = -1;
            for (int i = 0; i < M; ++i)
                if ((todo & (1u << i)) && (a < 0 || b.hi[i] < b.hi[a])) a = i;
            todo &= ~(1u << a);
            b.dirty &= ~(1u << a);
            const int base = a*J;
            Row f, s;
            ++calls;
            int c = dp[b.hi[a]].filter(b.r.data()+base, b.d.data()+base,
                    data.p.data()+base, b.lo[a], horizon, f, s);
            if (c < 0) return false;
            if (c > b.lo[a]) {
                b.lo[a] = c;
                if (bound >= 0 && !b.budget(bound)) return false;
            }
            for (int j = 0; j < J; ++j) {
                int u = base+j;
                b.r[u] = f[j] - data.p[u];
                b.d[u] = s[j] + data.p[u];
                int t = f[j];
                for (int v = data.succ[u]; v >= 0 && b.r[v] < t; v = data.succ[v]) {
                    b.r[v] = t;
                    b.dirty |= 1u << (v/J);
                    t += data.p[v];
                    if (t > b.d[v]) return false;
                }
                t = s[j];
                for (int v = data.pred[u]; v >= 0 && b.d[v] > t; v = data.pred[v]) {
                    b.d[v] = t;
                    b.dirty |= 1u << (v/J);
                    t -= data.p[v];
                    if (t < b.r[v]) return false;
                }
            }
        }
        return true;
    }

    // At a singleton cost profile, individual earliest starts can overlap.
    // A time cut at the end of a conflicting operation can separate supports.
    // The choice of cut is only a heuristic. Both sides are always included.
    bool time_split(const Box& b, int& op, int& cut) {
        int score=-1;
        for (int a=0; a<M; ++a) {
            for (int i=a*J; i<(a+1)*J; ++i) {
                for (int j=a*J; j<(a+1)*J; ++j) {
                    if (i==j || b.r[i]>b.r[j]) continue;
                    int finish=b.r[i]+data.p[i], last=b.d[j]-data.p[j];
                    if (b.r[j]>=finish || last<finish) continue;
                    int weight=finish-b.r[j]+data.p[j];
                    if (weight>score) {
                        op=j;
                        cut=finish-1;
                        score=weight;
                    }
                }
            }
        }
        return score>=0;
    }

    // If a surviving box has a common feasible earliest-start assignment,
    // verify and report it. A failed check gives no exclusion.
    bool witness(const Box& b, int bound) const {
        int cost = 0, end = 0;
        for (int u = 0; u < N; ++u) {
            int finish = b.r[u] + data.p[u];
            if (b.r[u] < 0 || finish > H) return false;
            end = max(end, finish);
            if (data.succ[u] >= 0 && finish > b.r[data.succ[u]]) return false;
            for (int v = (u/J)*J; v < u; ++v) {
                if (finish <= b.r[v]) ++cost;
                else if (b.r[v] + data.p[v] > b.r[u]) return false;
            }
        }
        if (cost > bound) return false;
        cout << "Verified candidate makespan " << end << " cost " << cost << '\n';
        for (int a = 0; a < M; ++a) {
            cout << "Starts in incumbent rank order for machine " << a;
            for (int j = 0; j < J; ++j) cout << ' ' << b.r[a*J+j];
            cout << '\n';
        }
        return true;
    }

    void search(Box b, int bound, int depth = 0, int timed = 0) {
        ++nodes;
        if (nodes % 25000 == 0)
            cerr << nodes << " nodes " << double(clock())/CLOCKS_PER_SEC << " seconds" << endl;
        max_depth = max(max_depth, depth);
        if (!propagate(b, H, bound)) {
            ++closed;
            trace += '.';
            return;
        }
        // Heuristic order only. The two children partition the surviving box.
        constexpr Profile order{6,4,5,1,11,9,0,2,3,14,10,7,8,12,13};
        for (int i = 0; i < CMAX; ++i) {
            int k = i < 2 ? 1-i : i;
            for (int a : order) if (b.lo[a] <= k && k < b.hi[a]) {
                trace += char('A'+a);
                trace += char('a'+k);
                ++splits[k];
                int h = b.hi[a];
                b.dirty = 1u << a;
                b.hi[a] = k;
                search(b, bound, depth+1);
                b.hi[a] = h;
                b.lo[a] = k+1;
                search(b, bound, depth+1);
                return;
            }
        }
        int op=-1, cut=-1;
        // Crossing a guard leads to an unresolved marker and a nonzero exit.
        if (timed < 100 && time_splits < 100000 && time_split(b, op, cut)) {
            ++time_splits;
            if (time_splits<=10) {
                cout << "Time cut " << op << ' ' << cut << " profile";
                for (int x : b.hi) cout << ' ' << x;
                cout << endl;
            }
            trace += "@" + to_string(op) + "," + to_string(cut) + ",";
            b.dirty=1u<<(op/J);
            int d=b.d[op];
            b.d[op]=cut+data.p[op];
            search(b,bound,depth+1,timed+1);
            b.d[op]=d;
            b.r[op]=cut+1;
            search(b,bound,depth+1,timed+1);
            return;
        }
        (void)witness(b, bound);
        ++open;
        trace += '!';
        if (open <= 10) {
            cout << "Unresolved profile";
            for (int x : b.hi) cout << ' ' << x;
            cout << '\n';
        }
    }
};
} // namespace proof

#ifndef PROOF_LIBRARY
int main(int argc, char** argv) {
    using namespace proof;
    try {
        require(argc == 3 || argc == 4, "Usage: bound input.txt budget [tree-file]");
        size_t end = 0;
        int bound = stoi(argv[2], &end);
        require(end == string(argv[2]).size() && 26 <= bound && bound <= 22+CMAX,
                "Budget must be between 26 and 35");
        Data input(argv[1]);
        int cap = bound - 22;
        Solver solver(input, cap);
        solver.search(Box(cap, H), bound);
        require(solver.nodes == 2*(solver.closed+solver.open)-1, "Incomplete recursion");
        if (argc == 4) {
            ofstream out(argv[3]);
            out << solver.trace << '\n';
            out.close();
            require(bool(out), "Cannot write tree");
        }
        cout << "H " << H << " budget " << bound << " cap " << cap
             << " nodes " << solver.nodes << " calls " << solver.calls
             << " closed " << solver.closed << " open " << solver.open
             << " timing " << solver.time_splits << " depth " << solver.max_depth << '\n';
        cout << "Split counts by threshold";
        for (int j = 0; j < cap; ++j) cout << ' ' << solver.splits[j];
        cout << "\nCPU seconds " << double(clock())/CLOCKS_PER_SEC << '\n';
        return solver.open ? 2 : 0;
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 1;
    }
}
#endif
