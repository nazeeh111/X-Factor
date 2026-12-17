// Loaded from either reviewed crossing implementation, without modifying the packet.
namespace boundary {
void verify(const char* path){
    ifstream stream(path);
    uint64_t w[4];
    int cap,cases=0,largest=-1;
    ind::Partner search;
    search.exact=true; // Restrict to the supplied B, preserving the solver's other filters.
    while(stream>>w[0]>>w[1]>>w[2]>>w[3]>>cap){
        H a=H(w[0])|(H(w[1])<<64), b=H(w[2])|(H(w[3])<<64);
        int e=q7.count(a);
        assert(card(a)==56 && e+q7.count(b)==97 && card(a&b)==1);
        assert(basis::active(a,56,e,true)&2);
        search.witness=b;
        search.answer=0;
        assert(search.run(a,111,98,2,2) && search.answer==b);
        filter::Profile original;
        original.labels(a,b);
        assert(original.isolated==2 && original.groups==13);
        int upper=original.bound(110);
        assert(upper<=cap && cap<110);
        assert(check219::dismiss(ind::decompose(a),ind::decompose(b)));
        assert(check219::cap==upper);
        largest=max(largest,upper);
        cases++;
    }
    assert(stream.eof() && cases==72);
    cout<<"Tied width-one boundary masks reached before attachment "<<cases
        <<", safely rejected by attachment "<<cases<<", peak C++ cap "<<largest<<endl;
}
}
