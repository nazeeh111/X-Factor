#include "direct.hpp"
// On an interval [a,b] of actual conductors, read the two prefix
// ranks independently of either endpoint classification.
struct Ledger {
    LL raw=0,primitive=0,badgen=0,ok=0,SL=0,SD=0,SE=0;
    int cmax=0,mine=1000000000;
    LL by[7]={},hits[7]={};
    void check(int m,int d,int b,int lo,int hi,bool *cs=nullptr){
        if(lo>hi)return;
        assert(m>1 && b>m+d && lo>b && (lo-1)/m==(hi-1)/m);
        int q=1+(hi-1)/m;
        raw+=hi-lo+1;by[d]+=hi-lo+1;
        if(d%m==0){badgen+=hi-lo+1;return;}
        Monoid G(m,d,b,hi+m);
        if(G.h.empty()){badgen+=hi-lo+1;return;}
        ++primitive;
        int left=G.before(lo-1),right=G.before(lo-1+m);
        for(int u=lo;u<=hi;u+=64){
            U x=G.read(u-1),y=G.read(u-1+m);
            U mask=(~x)&low(min(64,hi-u+1));
            hits[d]+=pop(mask);ok+=pop(mask);
            for(;mask;mask&=mask-1) {
                int h=__builtin_ctzll(mask);
                U upto=low(h+1);
                int c=u+h,L=left+pop(x&upto),D=right+pop(y&upto)-L;
                int e=3*L-c+q*(m-D);
                if(cs)cs[c]=true;
                assert(e>=0);
                SL+=L;SD+=D;SE+=e;
                cmax=max(cmax,c);mine=min(mine,e);
            }
            left+=pop(x);right+=pop(y);
        }
    }
    void print() const {
        cout<<" "<<raw<<" "<<primitive<<" "<<badgen<<" "<<ok<<" "<<cmax<<" "<<(ok?mine:-1)<<" "<<SL<<" "<<SD<<" "<<SE;
        for(int i=1;i<=6;++i)cout<<" "<<hits[i];
    }
};
// Forward minimization. Use each exact length as a state, with a running
// minimum over permissible predecessors whose lengths are no smaller.
int least(int Q,int J,const int* lengths,const int* required){
    constexpr int inf=10000000;
    int prev[260];
    fill_n(prev,Q+1,inf);prev[Q]=0;
    for(int j=0;j<=J;++j) {
        int z=inf;
        for(int x=Q;x>=0;--x) {
            z=min(z,prev[x]);
            if(x<required[j] || x>lengths[j] || z==inf)prev[x]=inf;
            else prev[x]=z+x*(6*lengths[j]-3*x-2*Q-1)/2;
        }
    }
    return *min_element(prev,prev+Q+1);
}
