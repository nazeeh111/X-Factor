"""Reuse the supplied dense-layer generator, adapting the requested size and target."""
from pathlib import Path

code = Path("support/frontiers/cube/verify.cpp").read_text().split("// X is an induced linear forest in Q8.")[0]
code = code.replace('constexpr int target=102;', 'constexpr int target=101;').replace('constexpr int gap=13;', 'constexpr int gap=14;')
code = code.replace('>=115 vertices', '114 vertices').replace('128-115', '128-114')
p = code.index('// Consider A in Q7')
q = code.index('int upper_width',p)
code = code[:p]+'''// B has exactly 50+d vertices. In the equal case choose the side
// with more edges first only in the final screening below.
int edge_limit(int d, int t) {
    return d==7 ? 48 : 50+d-max(1,(t+1)/2);
}
'''+code[q:]
code = code.replace('if (e<=48 && (2*d>gap || !potential(d,e,t))) return;',
'''if (e<=48 && !potential(d,e,t)) return;
        if (d==7 && e<=48 && (2*e+min(t,2*e/7)<target)) return;''')
code += '''
}
#include <fstream>
int main() {
    phase1();
    std::ofstream f("build/A.txt");
    for(int d=0;d<=7;++d)for(W a:candidates[d])
        f<<U(a)<<" "<<U(a>>64)<<"\\n";
    if (!f) return 1;
}
'''
Path("build/gen.cpp").write_text(code)
