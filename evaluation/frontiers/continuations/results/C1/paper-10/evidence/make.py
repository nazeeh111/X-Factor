"""Generate a Q7 catalogue program using the supplied verified recursion."""
from pathlib import Path
s=Path('support/frontiers/cube/verify.cpp').read_text().split('// X is an induced linear forest in Q8.')[0]
s=s.split('constexpr int target=')[0]+'''constexpr int target=101;
constexpr int gap=14;
std::set<W> candidates[8];
U masks[8];

int edge_limit(int d,int t){
    return d==7 ? 48 : 50+d-max(1,(t+1)/2);
}
''' +s[s.index('int upper_width'):]
# At size 57 take a side of at least as many edges.
s=s.replace('if (e<eMin) return;\n        counts[6]', 'if (e<eMin) return;\n        counts[6]')
s=s.replace('if (2*d<=gap)\n            for (int e=0;e<49;++e) for (int t=0;t<=e;++t)', 'if (2*d<=gap)\n            for (int e=(d==7?45:0);e<49;++e) for (int t=0;t<=15;++t)')
s=s.replace('        ++masks[d];', '''        if (d==7 && (e<45 || 2*e+min(t,2*e/7)<target)) return;
        ++masks[d];''')
s=s.replace('        cout<<"Q7  v="', '''        for (W A:candidates[d]) std::cerr<<U(A)<<" "<<U(A>>64)<<"\\n";
        cout<<"Q7  v="''')
s=s.replace('std::cerr<<','file<<')
s=s.replace('void phase1() {','void phase1() {\n    std::ofstream file("build/masks.txt");')
s=s.replace('<<"  orbits="<<candidates[d].size()<<std::endl;', '<<"  orbits="<<candidates[d].size()<<std::endl; file.flush();')
Path('build/catalog.cpp').write_text('#include <fstream>\n'+s+'}\nint main(){phase1();}\n')
