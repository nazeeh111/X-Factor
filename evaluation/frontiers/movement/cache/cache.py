"""Prepare two single-threaded solvers with optional, exact local memoization."""
from pathlib import Path
from hashlib import sha256


def edit(source, old, new):
    if source.count(old) != 1:
        raise ValueError(old)
    return source.replace(old, new)


def original(name, key):
    data = Path(name).read_bytes()
    if sha256(data).hexdigest() != key:
        raise ValueError(name)
    return data.decode()


def generate(use_cache):
    source = original("bound.cpp", "22b995a4ed31c33f783627058a1cfc8292363e5aba1fc0a4caa3ac3c6b43c77a")
    source = edit(source, "CMAX = 13", "CMAX = 15")
    source = edit(source, "26 and 35", "26 and 37")
    source = edit(source, "time_splits < 100000", "time_splits < 20000000")
    if use_cache:
        source = edit(source, "struct Solver {", """struct Solver {
    // A Solver never changes its input or operation times.
    struct Record {
        int machine=-1, lo, hi, limit, cost;
        Row begin, end, finish, start;
    };
    vector<Record> memo = vector<Record>(65536);
    long long hits = 0;
    int infer(int a, const Box& b, int horizon, Row& f, Row& s) {
        const int* r = b.r.data()+a*J;
        const int* d = b.d.data()+a*J;
        int lo=b.lo[a], hi=b.hi[a];
        unsigned hash = (a+1)*961 + lo*31 + hi;
        for (int j=0; j<J; ++j)
            hash = (hash*16777619u) ^ (unsigned(r[j]) + 2048u*unsigned(d[j]));
        auto& entry=memo[(hash^(hash>>16)) & 65535u];
        if (entry.machine==a && entry.lo==lo && entry.hi==hi && entry.limit==horizon
            && equal(r, r+J, entry.begin.begin()) && equal(d, d+J, entry.end.begin())) {
            ++hits;
            if (entry.cost>=0) { f=entry.finish; s=entry.start; }
            return entry.cost;
        }
        int cost=dp[hi].filter(r, d, data.p.data()+a*J, lo, horizon, f, s);
        entry.machine=a;
        entry.lo=lo;
        entry.hi=hi;
        entry.limit=horizon;
        entry.cost=cost;
        copy_n(r, J, entry.begin.begin());
        copy_n(d, J, entry.end.begin());
        if (cost>=0) { entry.finish=f; entry.start=s; }
        return cost;
    }
""")
        source = edit(source, """int c = dp[b.hi[a]].filter(b.r.data()+base, b.d.data()+base,
                    data.p.data()+base, b.lo[a], horizon, f, s);""",
                      "int c = infer(a, b, horizon, f, s);")
        source = edit(source, "return solver.open ? 2 : 0;", r"""cout << "Hits " << solver.hits
             << " bytes " << solver.memo.size()*sizeof(Solver::Record) << '\n';
        return solver.open ? 2 : 0;""")
    return source


def verify(use_cache):
    source = original("check.cpp", "1a2fd03a2dd8f4227875dd47c860f856bc892c370991601dd87581023168bb97")
    source = edit(source, "b<=35", "b<=37")
    if use_cache:
        source = edit(source, "struct Checker {", """struct Checker {
    // Reverse-time starts are the arguments here, including upper bounds.
    struct Saved {
        array<int, 3+2*R> key{};
        array<int, R> low{}, high{};
        int value=-2;
    };
    vector<Saved> table=vector<Saved>(65536);
    long long reused=0;
    int apply(Box& b, int m) {
        const int base=m*R;
        auto r=b.r.begin()+base;
        auto z=b.z.begin()+base;
        array<int, 3+2*R> args{m,b.lo[m],b.hi[m]};
        copy_n(r, R, args.begin()+3);
        copy_n(z, R, args.begin()+3+R);
        unsigned tag=0;
        for (int x : args) tag=tag*65599u+unsigned(x);
        Saved& slot=table[((tag>>16)+tag)%table.size()];
        if (slot.value!=-2 && args==slot.key) {
            ++reused;
            if (slot.value>=0) {
                copy_n(slot.low.begin(),R,r);
                copy_n(slot.high.begin(),R,z);
            }
            return slot.value;
        }
        int cost=dp[b.hi[m]].infer(b.lo[m],duration.data()+base,
                                    b.r.data()+base,b.z.data()+base);
        slot.key=args;
        slot.value=cost;
        if (cost>=0) { copy_n(r,R,slot.low.begin()); copy_n(z,R,slot.high.begin()); }
        return cost;
    }
""")
        source = edit(source, """int need=dp[b.hi[m]].infer(b.lo[m],duration.data()+base,
                                          b.r.data()+base,b.z.data()+base);""",
                      "int need=apply(b,m);")
        source = edit(source, "verifier.run();", r"""verifier.run();
        cout << "Hits " << verifier.reused << " bytes " << verifier.table.size()*sizeof(Checker::Saved) << '\n';""")
    return source


if __name__ == "__main__":
    for n in [0, 1]:
        Path(f"gen{n}.cpp").write_text(generate(n))
        Path(f"ver{n}.cpp").write_text(verify(n))
