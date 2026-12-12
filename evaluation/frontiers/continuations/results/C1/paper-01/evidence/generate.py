from pathlib import Path
v=Path('support/frontiers/cube/verify.cpp').read_text()
v=v[:v.index('// X is an induced linear forest')]
v=v.replace('target=102','target=101').replace('gap=13','gap=14')
v=v[:v.index('    return gap-d')] + '''    return d==7 ? 48 : min(113-(64-d),114-(64-d)-(t+1)/2);
''' +v[v.index('}',v.index('    return gap-d')):]
v=v.replace('>=target;', '>=target && (d!=7 || (7*t<=2*e && 2*e+t>=target));')
# Balanced case needs effective width upper bound consistent with f<=e
v=v.replace('    return t;\n}', '    return d==7 ? min(t,2*e/7) : t;\n}')
v=v.replace('for (int d=0; d<=7;', 'for (int d=0; d<=7;')
v=v.replace('        cout<<"Q7', '''        for (W X:candidates[d]) out<<d<<" "<<U(X)<<" "<<U(X>>64)<<"\\n";
        out.flush();
        cout<<"Q7''')
v = '#include <fstream>\nstd::ofstream out("build/catalog.txt");\n'+v+'}\nint main() {phase1();}\n'
Path('build/catalog.cpp').write_text(v)
