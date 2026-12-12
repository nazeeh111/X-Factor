"""Adapt the supplied catalogue generator to 114 vertices. No input tables."""
from pathlib import Path
src=Path("support/frontiers/cube/verify.cpp").read_text()
src=src[:src.index("// X is an induced")]
def rep(a,b):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,b)
rep("constexpr int target=102;", "constexpr int target=101;")
rep("constexpr int gap=13;", "constexpr int gap=14;")
rep("return gap-d<=7 ? 48 : max(48,min(55,56-(t+1)/2));","return min(d==7?48:49+d, 50+d-(t+1)/2);")
rep("if (e<=48 && (2*d>gap || !potential(d,e,t))) return;","if (e<=48 && (!potential(d,e,t) || (d==7 && (2*e+t<target || 2*e<7*t)))) return;")
rep("if (potential(d,e,t)) eMin=min(eMin,e);","if (potential(d,e,t) && (d!=7 || (2*e+t>=target && 2*e>=7*t))) eMin=min(eMin,e);")
# For equal layer sizes, the tie test must allow widths below t.
rep("int t=upper_width(counts,e,d);","int t=upper_width(counts,e,d); if(d==7) t=min(t,2*e/7);")
rep("void phase1()", "void phase1(int lower,int upper)")
rep("for (int d=0; d<=7; ++d)","for (int d=lower; d<=upper; ++d)")
rep("<<\"  orbits=\"<<candidates[d].size()<<std::endl;",'''<<"  orbits="<<candidates[d].size()<<std::endl;
        std::ofstream log("build/a"+std::to_string(64-d)+".txt");
        for (auto s:candidates[d]) log<<U(s)<<" "<<U(s>>64)<<"\\n";
        require(bool(log),"write failed");''')
src="#include <fstream>\n#include <string>\n"+src+'''
}
int main(int argc,char** argv) {
    int lo=argc>1?std::stoi(argv[1]):0, hi=argc>2?std::stoi(argv[2]):7;
    phase1(lo,hi);
}
'''
Path("build/catalog.cpp").write_text(src)
