"""Regenerate the screened first-layer catalogue from the supplied verifier."""
from pathlib import Path
s=Path("support/frontiers/cube/verify.cpp").read_text().split("// X is an induced linear forest in Q8.")[0]
s=s.replace("target=102","target=101").replace("gap=13","gap=14")
s=s.replace(">=115 vertices","exactly 114 vertices").replace("128-115","128-114")
s=s[:s.index("// Consider A in Q7")] + """
// b=50+d exactly. Use the higher edge count as A in the equal-size case.
int edge_limit(int d, int t) {
    return d==7 ? 48 : 50+d-max(1,(t+1)/2);
}
""" + s[s.index("int upper_width"):]
s=s.replace("return t<= (e+edge_limit", "return (d!=7 || (2*e+t>=target && 7*t<=2*e)) && t<= (e+edge_limit")
s=s.replace("void phase1()","void phase1(int start,int stop)").replace("d=0; d<=7","d=start; d<=stop")
s=s.replace("for (int d=start;", "for (int d=start;")
s=s.replace('        cout<<"Q7', '''        std::ofstream out("build/c"+std::to_string(64-d)+".txt");
        for (W x:candidates[d]) out<<U(x)<<" "<<U(x>>64)<<"\\n";
        out.close(); require(bool(out),"write");
        cout<<"Q7''')
s='#include <fstream>\n#include <string>\n'+s+'''
}
int main(int argc,char** argv) {
    require(argc==3,"first and last deficit");
    phase1(std::stoi(argv[1]),std::stoi(argv[2]));
}
'''
Path("build/gen.cpp").write_text(s)
