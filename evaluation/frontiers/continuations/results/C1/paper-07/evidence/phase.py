from pathlib import Path
s=Path("support/frontiers/cube/verify.cpp").read_text().split('// X is an induced')[0]
s=s.replace("target=102; // edges sought in Q8 with >=115","target=101; // edges sought in Q8 with exactly 114").replace("gap=13;     // at most 128-115","gap=14;     // exactly 128-114")
s=s.replace("return gap-d<=7 ? 48 : max(48,min(55,56-(t+1)/2));","return d==7 ? 48 : 50+d-max(1,(t+1)/2);")
s=s.replace("return t<= (e+edge_limit(d,t))/7 && e+t+edge_limit(d,t)>=target;", """int b=edge_limit(d,t);
    if(d==7) b=min(b,e);
    return t<=(e+b)/7 && e+t+b>=target;""")
# if balanced and high t feasible for B<=48 but not B<=e, must reduce high.
s=s.replace("while (7*t>e+edge_limit(d,t)) --t;", "while (7*t>e+edge_limit(d,t) || (d==7 && 7*t>2*e)) --t;")
s=s.replace("candidates[d].insert(normal<W,7>(S));", """candidates[d].insert(normal<W,7>(S));""")
s=s.replace('for (int d=0; d<=7; ++d) {','for (int d=0; d<=7; ++d) {')
Path("build/header.hpp").write_text(s)
