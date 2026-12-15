#include "interval.hpp"
// Independent common traversal for 06 / 20 and 17. The rational intervals
// are constructed by mediant insertion in a search tree, in no special order.
// At an upper endpoint r/t, the row with index j has the next threshold
// iff j*r mod t has a prescribed value. Advance in the residue classes by
// a modular inverse, skipping empty classes and handling 0 as a real cut.
struct Event{int j,base;};
struct Edge{int a,b,r,t;};
vector<Edge> edges[256];
void insert(int bound,int a,int b,int r,int t) {
    if(b+t<=bound){
        insert(bound,a,b,a+r,b+t);
        insert(bound,a+r,b+t,r,t);
    } else edges[bound].push_back({a,b,r,t});
}
struct Count{
    LL visits=0,neg=0,rem=0,intervals=0,maxbound=0;
    Ledger ledger;
    void line(int paper,int Q)const{
        cout<<paper<<" "<<Q<<" "<<visits<<" "<<neg<<" "<<rem<<" "<<intervals<<" "<<maxbound;
        ledger.print();cout<<endl;
    }
};
struct Windows{int lo=1000000,hi=-1;};
struct Parameters{
    int Q,q,M,g,k,s,N,J,W,L;
    bool a,b;
    Count& one;
    Count& two;
    Windows ranges[7][32];
    int n[260],zeros[260]={},must[260]={2,1};
    Parameters(int q0,int M0,int k0,int s0,Count& first,Count& second):
         Q(q0+1),q(q0),M(M0),k(k0),s(s0),one(first),two(second) {
        g=Q<11?0:2*Q+1-3*M;N=Q-k;J=(N-1)/s;W=q-9-3*k;L=max(2,2*q/3-8);
        int x=max(0,N-1-M);
        a=k<2 || ((k-1)*max(9,q-M)<6*q && (k-1)*x*x<8*Q*(s+1));
        b=q<230 && (q>=60 ? (k<=3 && s<=9):(s<q && k<=1+6*q/(L+6)));
    }
    void residual(int D,int F,Edge e,Event lower,Event upper,int u) {
        assert(u>0);
        ++one.rem;
        for(int d=1;d<=6;++d){
            int highest=LL(Q*d-F-1)*e.t/u;
            if(u>e.t)highest=min(highest,(q*d-1)*e.t/(u-e.t));
            one.maxbound=max(one.maxbound,LL(highest));
            assert(highest<10000);
            int m0=g>0?max(3,D-(-2*F-1)/g):3;
            // floor(g*(D-m)/2)<=-F-1 iff g*(D-m)<=-2F-1.
            for(int m=m0;m<=highest-d;++m) {
                int a0=m+d;
                int upperh=min(m-1,-F-1-g*max(0,D-m)/2);
                int begin=max(a0+1,s*a0+(a0*e.a+e.b-1)/e.b);
                int end=s*a0+(a0*e.r-1)/e.t;
                for(int b0=begin;b0<=end;++b0) {
                    int endc=min(q*m,(Q-k-lower.base)*a0+lower.j*(b0-s*a0)-m);
                    int start=max({q*m-upperh,b0+1,(Q-k-upper.base)*a0+upper.j*(b0-s*a0)-m+1});
                    if(start<=endc){
                        ++one.intervals;
                        one.ledger.check(m,d,b0,start,endc);
                    }
                }
            }
        }
    }
    void band(int D,int F,Edge e,int u) {
        if(W<0)F=least(Q,J,n,zeros);
        if(F>=0)return;
        ++two.neg;
        assert(u>0);
        int Z=Q*e.t-u,v=s*e.t+e.r;
        int start=W>0?max(L,D+2*F/W):L;
        LL numer=3LL*W*u*(N-1)*(N-1)*e.t*e.t;
        LL denom=4LL*v*(W*e.t+3*u);
        int left=-1;
        for(int d=6;d>0;--d) {
            LL A=LL(d)*Z-LL(F)*e.t;
            if(W>0 && numer>=denom*A)break;
            int last=(A-1)/u;
            if(u>e.t)last=min(last,(d*Z-1)/(u-e.t));
            if(last<start)break;
            ++two.rem;
            if(left<0){
                left=0;
                for(int j=J;j;--j)left=max(left,32*(N-j*s-1-n[j])/j);
            }
            for(int h=left;h<32 && h*e.t<=32*e.r;++h){
                auto& w=ranges[d][h];w.lo=min(w.lo,start);w.hi=max(w.hi,last);
            }
        }
    }
    void collect() {
        for(int d=1;d<=6;++d)for(int z=0;z<32;++z) {
            auto w=ranges[d][z];
            if(w.lo>w.hi)continue;
            two.maxbound=max(two.maxbound,LL(w.hi));assert(w.hi<=10000);
            for(int m=w.lo;m<=w.hi;++m) {
                int a0=m+d,first=max((q-1)*m+1,q*m+Q*d+1-(k+1)*a0);
                int last=min(q*m,q*m+Q*d-k*a0);
                if(first>last)continue;
                int start=max(a0+1,s*a0+(z*a0+31)/32),end=min(last-1,s*a0+((z+1)*a0-1)/32);
                for(int b0=start;b0<=end;++b0) {
                    ++two.intervals;two.ledger.check(m,d,b0,max(b0+1,first),last);
                }
            }
        }
    }
    void run(){
        if(!a&&!b)return;
        for(auto e:edges[J]) {
            Event ev[260];
            int used=0,D=N,F=N*(3*N-2*Q-1)/2;
            n[0]=N;
            // At y=r/t-0 the threshold for j is ceil(j*r/t)-j*y.
            // The inverse of r mod t is the adjacent denominator b.
            for(int z=0,i0=0;z<e.t;++z) {
                for(int j=i0;j<=J;j+=e.t){
                    int base=(j*e.r+z)/e.t;
                    ev[used++]={j,base};
                    if(j) {
                        n[j]=max(0,N-j*s-base+1);
                        D+=n[j];F+=n[j]*(3*n[j]-2*Q-1)/2;
                    }
                }
                i0=(i0-e.b)%e.t;
                if(i0<0)i0+=e.t;
            }
            assert(used==J+1);
            ev[used]={0,1};
            if(a)one.visits+=used;
            if(b)two.visits+=used-(e.t==1?0:e.t);
            for(int idx=0;idx<used;++idx) {
                Event low=ev[idx];int j=low.j;
                if(j && n[j]>0){
                    --D;--n[j];F+=q-3*n[j];
                }
                if(F>=0 && Q>=11 && (!b || W>=0))continue;
                int u=(k+low.base)*e.t-j*e.r;
                if(a) {
                    int f=Q<11?least(Q,J,n,must):F;
                    if(f<0){
                        ++one.neg;
                        if(g==0 || 3LL*g*u*(N-1)*(N-1)<4LL*(s*e.t+e.r)*(6*N-f)*(g+3*k+3))
                            residual(D,f,e,low,ev[idx+1],u);
                    }
                }
                if(b && (j+e.t<=J || e.t==1))band(D,F,e,u);
            }
        }
        if(b)collect();
    }
};
int main(){
    cout<<"paper Q visits neg rem intervals bound raw primitive badgen ok cmax minE sumL sumD sumE d1 d2 d3 d4 d5 d6"<<endl;
    for(int j=1;j<=254;++j)insert(j,0,1,1,1);
    for(int Q=3;Q<=255;++Q){
        int M=1;while(M*M<4*Q)++M;
        Count one,two;
        for(int k=0;k+1<Q;++k)for(int s=1;s+k<Q;++s) {
            Parameters p(Q-1,M,k,s,one,two);p.run();
        }
        one.line(6,Q);if(Q<=230)two.line(17,Q);
    }
}
