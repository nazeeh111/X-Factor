"""Materialize both alternatives from the same pinned uncached programs."""
from hashlib import sha256
from pathlib import Path


def read(name, pin):
    b=Path(name).read_bytes()
    if sha256(b).hexdigest()!=pin:
        raise ValueError(name)
    return b.decode()


def edit(src, old, new):
    if src.count(old)!=1:
        raise ValueError(old)
    return src.replace(old,new)


def generate(width):
    text=read("gen0.cpp","d176449abef2e3330a1fe4f1f52e80327a26a97c086cf891d21c3c50b18fba20")
    text=edit(text,"struct Box {",'#include "hits.hpp"\nstruct Box {\n    Profile width{};')
    text=edit(text,"hi.fill(cap);","hi.fill(cap);\n        width.fill(4);")
    text=edit(text,"Data input(argv[1]);","prior();\n        Data input(argv[1]);")
    i=text.index("    bool budget(")
    j=text.index("\n};",i)
    text=text[:i]+Path("budget.inc").read_text().rstrip()+text[j:]
    if width:
        text=edit(text,"int rank, to;","int rank, to, gap;")
        text=edit(text,"edges.push_back({j, v});","edges.push_back({j, v, j-__builtin_ctz(~mask)});")
        text=edit(text,"    vector<Vertex> vertices;","    int width=0;\n    vector<Vertex> vertices;")
        text=text.replace("auto [j, v] = edges[a];","auto [j, v, gap] = edges[a];")
        text=edit(text,"        f.fill(INF);","        width=0;\n        f.fill(INF);")
        text=edit(text,"if (finish <= limit) {","if (finish <= limit) {\n                        width=max(width,gap);")
        text=edit(text,"if (c > b.lo[a]) {","""int w=dp[b.hi[a]].width;
            if (c>b.lo[a] || w<b.width[a]) {
                b.width[a]=min(b.width[a],w);""")
    return text


def verify(width):
    text=read("ver0.cpp","2b55d685e603bfc8f8becaf42c3f95f3e4247ca6d884360140417d379fc40dd7")
    text=edit(text,"struct Box {",'#include "premises.hpp"\nstruct Box {\n    Counts span{};')
    text=edit(text,"b.hi.fill(budget-22);","b.hi.fill(budget-22);\n        b.span.fill(4);")
    text=edit(text,"Checker verifier(","exclusions.load();\n        Checker verifier(")
    i=text.index("    // Necessary tests")
    j=text.index("    bool restrict_cost",i)
    text=text[:i]+text[j:]
    text=edit(text,"possible(b.lo,high)","exclusions.feasible(b.lo,high,b.span,budget)")
    text=edit(text,"possible(low,b.hi)","exclusions.feasible(low,b.hi,b.span,budget)")
    if width:
        text=edit(text,"int job, next;","int job, next, distance;")
        text=edit(text,"    int root=0, cap=0;","    int greatest=0, root=0, cap=0;")
        text=edit(text,"{j,make(done|bit,paid,cross)}","{j,make(done|bit,paid,cross), higher==0?0:31-__builtin_clz(done)-j}")
        text=text.replace("auto [j,to]=links[k];","auto [j,to,dist]=links[k];")
        text=edit(text,"        int cheapest=cap+1;","        greatest=0;\n        int cheapest=cap+1;")
        text=edit(text,"if (a>b) continue;","if (a>b) continue;\n                greatest=max(greatest,dist);")
        text=edit(text,"if (need>b.lo[m]) {","""int width=dp[b.hi[m]].greatest;
                if (need>b.lo[m] || width<b.span[m]) {
                    b.span[m]=min(width,b.span[m]);""")
    return text


def controls():
    src=read("tests.cpp","695c19b8ffdfd766c3f22dbfa8ad024493e2031665ca5a034a0e227e5db6bf8b")
    src=edit(src, '#include "bound.cpp"', '''#include "gen2.cpp"
#include <numeric>
namespace rev {
#define main other_main
#include "ver2.cpp"
#undef main
}
rev::Network networks[proof::CMAX+1];''')
    src=edit(src,"int best = INF;", "int widest=0, best = INF;")
    src=edit(src,"best = min(best, cost);","""best = min(best, cost);
        for (int i=0;i<n;++i) for (int j=i+1;j<n;++j)
            widest=max(widest,perm[i]-perm[j]);""")
    src=edit(src,"    if (got >= 0) {","""    Row u{}, v{}, durations{};
    for (int j=0;j<J;++j) {
        u[J-j-1]=H-d[j];
        v[J-j-1]=H-r[j]-p[j];
        durations[J-j-1]=p[j];
    }
    auto& mirror=networks[cap];
    auto answer=mirror.infer(lo,durations.data(),u.data(),v.data());
    require(answer==got,"Reverse feasible cost");
    if (got >= 0) {
        require(widest==solver.dp[cap].width && widest==mirror.greatest, "Incorrect width");
        for (int j=0;j<J;++j)
            require(f[j]==H-v[J-j-1] && s[j]==H-u[J-j-1]-p[j],"Reverse time bounds");""")
    src=src[:src.index("void budget_tests")]+Path("cases.inc").read_text()+"\n"+src[src.index("void real_tests"):]
    src=edit(src, "Data input(argv[1]);", """prior();
        rev::exclusions.load();
        for (int c=0;c<=CMAX;++c) networks[c].build(c);
        Data input(argv[1]);""")
    return src
