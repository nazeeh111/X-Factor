// Independent tiny-domain coverage test, explicit positive pair sums and invalid controls.
#define TEST_SWEEP
#include "finite.cpp"

#include "literal.hpp"

int main() {
    constexpr int limit=80;
    Stats log;
    i64 wanted=0,tried=0;
    array<i64,7> by_gap{};
    vector<bool> conductors(limit+1);
    array<array<bool,limit+1>,7> per_gap{};
    for(int m=2;m<limit;m++) for(int a=m+1;a<=m+6;a++) for(int b=a+1;b<limit;b++) {
        array<Answer,limit+1> all{};
        for(int q=2;(q-1)*m<limit;q++) {
            int lo=max(0,q*m-limit),hi=min(m-1,q*m-b-1);
            if(lo>hi) continue;
            sweep(q,m,a,b,lo,hi,log,[&](int,int,int,int c,int L,int D,int E){
                if(c<=b||c>limit||all[c].L!=-1) fail("coverage duplicate");
                all[c]={L,D,E};
            });
        }
        for(int c=b+1;c<=limit;c++) {
            ++tried;
            Answer x=direct(m,a,b,c),y=all[c];
            if(x.L!=y.L||x.D!=y.D||x.E!=y.E) fail("small coverage or value");
            if(x.L>=0) {
                ++wanted;++by_gap[a-m];conductors[c]=true;
                per_gap[a-m][c]=true;
                if(x.E<0) fail("small counterexample");
            }
        }
    }
    if(log.raw!=tried||wanted!=log.valid) fail("small totals");
    printf("Through c=%d tested %lld valid %lld nonprimitive %lld wrong_conductor %lld\n",
           limit,tried,wanted,log.nonprimitive,log.gaps_fail);
    printf("By gap");
    for(int d=1;d<=6;d++) printf(" %lld",by_gap[d]);
    printf("\nAttainable conductors");
    for(int c=1;c<=limit;c++) if(conductors[c]) printf(" %d",c);
    printf("\n");
    for(int d=1;d<=6;d++) {
        printf("Gap %d below %d",d,2*d+6);
        for(int c=1;c<2*d+6;c++) if(per_gap[d][c]) printf(" %d",c);
        printf("\n");
    }
    // Known gap-seven example beyond the target, plus invalid cases.
    auto test=[&](int m,int a,int b,int c,bool valid,int E) {
        Answer x=direct(m,a,b,c);
        if((x.L>=0)!=valid||(valid && x.E!=E)) fail("direct control");
        Stats tmp;
        int q=(c+m-1)/m,r=q*m-c;
        sweep(q,m,a,b,r,r,tmp,[&](int,int,int,int,int L,int D,int e){
            if(L!=x.L||D!=x.D||e!=x.E) fail("control counts");
        });
        if(tmp.valid!=int(valid)) fail("control eligibility");
        printf("Control %d %d %d %d valid %d L %d D %d E %d\n",m,a,b,c,valid,x.L,x.D,x.E);
    };
    test(19,26,27,90,true,-1);
    test(7,11,12,18,true,0);
    test(200,206,414,1798,true,44); // common factor, c not divisible by m
    test(4,8,9,12,false,0); // a decomposes
    test(5,7,12,14,false,0); // b decomposes
    test(7,11,12,22,false,0); // c-1 decomposes
}
