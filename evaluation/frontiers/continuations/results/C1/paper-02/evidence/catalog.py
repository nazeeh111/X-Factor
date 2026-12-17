"""Build the first-phase verifier from the supplied source with the new screens."""
from pathlib import Path
src = Path('support/frontiers/cube/verify.cpp').read_text().split('// X is an induced')[0]
def change(a,b):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,b)
change('constexpr int target=102; // edges sought in Q8 with >=115 vertices, <=2 isolates','constexpr int target=101; // exactly 114 vertices')
change('constexpr int gap=13;     // at most 128-115','constexpr int gap=14;')
src=src[:src.index('// Consider A in Q7')] + '''
// B has exactly 50+d vertices. A is always >=57, B reaches 57 at d=7.
int edge_limit(int d, int t) {
    int b=50+d;
    return min(d==7?48:b-1,b-(t+1)/2);
}
''' + src[src.index('int upper_width'):]
change('return t<= (e+edge_limit(d,t))/7 && e+t+edge_limit(d,t)>=target;', '''int f=edge_limit(d,t);
    if (d==7) f=min(f,e);  // in size tie take the side with more edges first
    return 7*t<=e+f && e+t+f>=target;''')
change('if (e<=48 && (2*d>gap || !potential(d,e,t))) return;', '''if (e<=48) {
            while (t>=0 && !potential(d,e,t)) --t;
            if(t<0) return;
        }''')
change('void phase1() {','void phase1(int last) {')
change('for (int d=0; d<=7; ++d) {','for (int d=0; d<=last; ++d) {')
change('<<"  orbits="<<candidates[d].size()<<std::endl;', '''<<"  orbits="<<candidates[d].size()<<std::endl;
        std::ofstream out("build/q"+std::to_string(64-d));
        for (W s:candidates[d]) out << U(s) << ' ' << U(s>>64) << '\\n';
        out.close();
        require(bool(out),"write failure");''')
Path('build/common.hpp').write_text('#include <fstream>\n#include <string>\n'+src+'}\n')
