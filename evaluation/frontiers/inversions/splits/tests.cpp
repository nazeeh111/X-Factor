// Algorithm checks, including bounded exhaustive enumeration of local orders.
#define PROOF_LIBRARY
#include "bound.cpp"
#include <numeric>
#include <random>

using namespace proof;

void brute(Solver& solver, mt19937& gen, int test, int max_cap, int& feasible) {
    int n = 2 + gen()%7, offset = gen()%(J-n+1);
    int cap = test % (max_cap+1), lo = gen()%(cap+1);
    Row p{}, r{}, d{};
    // Dummies occupy exact slots before and after the free consecutive block.
    int end = offset + 16*n;
    for (int j = 0; j < J; ++j) {
        p[j] = 1;
        r[j] = j < offset ? j : end+j-offset-n;
        d[j] = r[j]+1;
    }
    vector<int> perm(n);
    iota(perm.begin(), perm.end(), offset);
    shuffle(perm.begin(), perm.end(), gen);
    int t = offset;
    for (int j : perm) {
        p[j] = 1 + gen()%10;
        t += gen()%5;
        r[j] = max(offset, t-int(gen()%(5*n)));
        t += p[j];
        d[j] = min(end, t+int(gen()%(5*n)));
        if (test%4 == 0) d[j] = end;
        if (test%5 == 0) r[j] = offset;
    }
    if (test%13 == 0) d[offset] = offset;
    sort(perm.begin(), perm.end());
    int best = INF;
    Row minf{}, maxs{};
    minf.fill(INF);
    maxs.fill(-1);
    do {
        int cost = 0;
        for (int i = 0; i < n; ++i)
            for (int j = i+1; j < n; ++j) cost += perm[i] > perm[j];
        if (cost < lo || cost > cap) continue;
        Row f{}, s{};
        int finish = offset;
        bool ok = true;
        for (int j : perm) {
            f[j] = finish = max(finish, r[j]) + p[j];
            if (finish > d[j]) ok = false;
        }
        if (!ok) continue;
        int start = end;
        for (auto it = perm.rbegin(); it != perm.rend(); ++it) {
            int j = *it;
            s[j] = start = min(start, d[j]) - p[j];
        }
        best = min(best, cost);
        for (int j : perm) {
            minf[j] = min(minf[j], f[j]);
            maxs[j] = max(maxs[j], s[j]);
        }
    } while (next_permutation(perm.begin(), perm.end()));
    Row f{}, s{};
    int got = solver.dp[cap].filter(r.data(), d.data(), p.data(), lo, H, f, s);
    require(got == (best == INF ? -1 : best), "Local cost mismatch");
    if (got >= 0) {
        ++feasible;
        for (int j = 0; j < J; ++j) {
            bool inside = offset <= j && j < offset+n;
            require(f[j] == (inside ? minf[j] : d[j]), "Local finish mismatch");
            require(s[j] == (inside ? maxs[j] : r[j]), "Local start mismatch");
        }
    }
}

void budget_tests(mt19937& gen, int max_cap) {
    for (int i = 0; i < 10000; ++i) {
        Profile actual{4,3,3,2,2,2,2,2,1,1,1,1,1,1,0};
        int bound = 26 + gen()%(max_cap-3);
        for (int k = 26; k < bound; ++k) ++actual[gen()%M];
        shuffle(actual.begin(), actual.end(), gen);
        Box b(bound-22, H);
        for (int j = 0; j < M; ++j) {
            b.lo[j] = gen()%(actual[j]+1);
            b.hi[j] = actual[j] + gen()%(b.hi[j]-actual[j]+1);
        }
        for (;;) {
            b.dirty = 0;
            require(b.budget(bound), "Budget dropped known admissible profile");
            for (int j = 0; j < M; ++j)
                require(b.lo[j] <= actual[j] && actual[j] <= b.hi[j],
                        "Budget excluded known admissible component");
            if (!b.dirty) break;
        }
    }
}

void real_tests(Solver& solver) {
    Box fixed(0, H+1);
    require(solver.propagate(fixed, H+1, -1), "Incumbent rejected");
    Box short_fixed(0, H);
    require(!solver.propagate(short_fixed, H, -1), "Fixed order unexpectedly fits");
    // The independently checked equal neighbor swaps ranks 3 and 4 on m0.
    Box one(0, H+1);
    one.lo[0] = one.hi[0] = 1;
    require(solver.propagate(one, H+1, -1), "Cost-one feasible box rejected");
    bool guarded = false;
    try {
        Box bad(0, H+1);
        (void)solver.propagate(bad, H+1, 26);
    } catch (const runtime_error&) {
        guarded = true;
    }
    require(guarded, "Movement premises leaked to H+1");
    // Reversal of time paired with reversal of the incumbent rank sequence.
    // A local schedule of cost c maps to a reversed schedule of cost c.
    for (int a = 0; a < M; ++a) {
        Row r{}, d{}, p{}, rr{}, dd{}, pp{};
        for (int j = 0; j < J; ++j) {
            int u = a*J+j;
            p[j] = pp[J-1-j] = solver.data.p[u];
            r[j] = fixed.r[u];
            d[j] = fixed.d[u];
            rr[J-1-j] = H+1-d[j];
            dd[J-1-j] = H+1-r[j];
        }
        for (int cap = 0; cap <= 6; ++cap) {
            Row f{},s{},ff{},ss{};
            int c = solver.dp[cap].filter(r.data(),d.data(),p.data(),0,H+1,f,s);
            int cc = solver.dp[cap].filter(rr.data(),dd.data(),pp.data(),0,H+1,ff,ss);
            require(c == 0 && cc == 0, "Reversal cost mismatch");
            for (int j = 0; j < J; ++j) {
                require(f[j] == H+1-ss[J-1-j], "Reversal finish mismatch");
                require(s[j] == H+1-ff[J-1-j], "Reversal start mismatch");
            }
        }
    }
}

int main(int argc, char** argv) {
    try {
        require(argc == 2, "Usage: tests input.txt");
        Data input(argv[1]);
        Solver solver(input, CMAX);
        mt19937 gen(7654321);
        int feasible = 0;
        for (int i = 0; i < 600; ++i) brute(solver, gen, i, CMAX, feasible);
        require(feasible > 0 && feasible < 600, "Degenerate local tests");
        cout << "600 local order comparisons passed (" << feasible << " feasible).\n";
        budget_tests(gen, CMAX);
        cout << "10000 admissible profiles preserved.\n";
        real_tests(solver);
        cout << "Fixed-order, equal-neighbor, horizon and reversal checks passed.\n";
        return 0;
    } catch (const exception& error) {
        cerr << error.what() << '\n';
        return 1;
    }
}
