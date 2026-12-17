// Read the independent orbit dump, then compare exact masks after
// applying the parity verifier's canonicalisation to the packet lists.
// Include the pinned source unchanged. Never call its renamed main.
#define COMPARE_ONLY
#include "parity.cpp"
namespace submitted {
#define main old_main
#include "frozen.cpp"
#undef main
}
int main() {
    ifstream in("orbits.txt");
    check(bool(in),"need parity --export first");
    set<H> expected[65];
    int n,v;
    M hi,lo;
    while(in>>n>>v>>hi>>lo) {
        check((n==6 && v>=29 && v<=32 && hi==0) ||
              (n==7 && v>=58 && v<=64),"malformed dimensions");
        H s=(H(hi)<<64)|lo;
        check(card(s)==v && expected[v].insert(s).second,"bad exported mask");
    }
    check(in.eof(),"malformed mask");
    submitted::phase1();
    for(int v=29;v<=32;v++) {
        size_t z=expected[v].size();
        for(M s:submitted::six[v]) {
            check(q6.ok(s)&&card(s)==v,"malformed Q6 mask");
            check(expected[v].erase(q6.canonical(s))==1,"extra/duplicate Q6 orbit");
        }
        check(expected[v].empty(),"missing Q6 orbit");
        cout<<"Exact Q6 v="<<v<<" equal classes="<<z<<endl;
    }
    for(int v=58;v<=64;v++) {
        size_t z=expected[v].size();
        for(H s:submitted::candidates[64-v]) {
            check(q7.ok(s)&&card(s)==v,"malformed Q7 mask");
            check(expected[v].erase(q7.canonical(s))==1,"extra/duplicate Q7 orbit");
        }
        check(expected[v].empty(),"missing Q7 orbit");
        cout<<"Exact Q7 v="<<v<<" equal classes="<<z<<endl;
    }
    check(submitted::candidates[7].empty(),"57 cannot be the denser Q8 layer");
}
