// Compare the exact relaxation optimized by Opposite with every Q3 layer pair.
// This tool is separate so a test oracle is never part of the actual exclusion.
#define main independent_exclusion
#include "independent.cpp"
#undef main

int main() {
    rerun::adjacency();
    rerun::Opposite solver;
    int pairs=0, admitted=0, questions=0, positive=0;
    for(M a=0;a<256;a++) if(q3.ok(a)) {
        int best[9][4];
        for(auto& row:best) fill(row,row+4,-1);
        for(M b=0;b<256;b++) if(q3.ok(b)) {
            ++pairs;
            M j=a&b;
            int t=card(j);
            if(q3.count(j)) continue;
            bool ok=true;
            int missed=0;
            for(int x=0;x<8;x++) {
                int da=card(q3.adj[x]&a),db=card(q3.adj[x]&b);
                if((one<M>(x)&j) && (da>1 || db>1)) ok=false;
                if((one<M>(x)&a&~b) && !da) missed++;
            }
            for(int i=0;i<3;i++) if(q3.used(a,i)+q3.used(b,i)<t) ok=false;
            if(!ok || missed>2) continue;
            check(t<4,"unexpected Q3 width");
            ++admitted;
            int& value=best[card(b)][t];
            value=max(value,q3.count(a)+q3.count(b)+t);
        }
        for(int k=0;k<=8;k++) for(int widths=1;widths<16;widths++) {
            int top=-1;
            for(int t=0;t<4;t++) if(widths&(1<<t)) top=max(top,best[k][t]);
            for(int target=max(top,0);target<=top+1;target++) {
                bool got=solver.search(a,widths,target,0,card(a)+k,3);
                if(got!=(target<=top)) {
                    cerr<<"A="<<a<<" b="<<k<<" width mask="<<widths
                        <<" target="<<target<<" best="<<top<<" returned="<<got<<endl;
                    return 1;
                }
                ++questions;
                positive+=got;
            }
        }
    }
    cout<<"Q3 layer pairs="<<pairs<<" admitted="<<admitted<<" queries="<<questions
        <<" positive="<<positive<<" discrepancies=0"<<endl;

    // The supplied 191-edge path restricted to bit 5 equal to 1, then
    // split on the highest remaining bit. Both crossing colours occur.
    H a=rerun::limbs(10492382184775901387ULL,7944772647455005700ULL);
    H b=rerun::limbs(3333105299317558064ULL,10492347004698775588ULL);
    int e,iso,t;
    check(card(a)==50 && card(b)==50 && rerun::genuine(a,b,7,e,iso,t) &&
          e==95 && t==2 && iso<=2,"width-two control");
    check((a&b)==(one<H>(66)|one<H>(76)),"paired crossing colours");
    rerun::Opposite pairTest;
    check(pairTest.search(a,1<<t,e,b,100,7),"lost exact paired crossing");
    cout<<"Q8 mixed crossing colours recovered for v=100, e=95, t=2, labels 66 and 76"<<endl;
}
