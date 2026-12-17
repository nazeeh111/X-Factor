// Finite part of the proof in report.md. Only integer arithmetic is used.
// Q = q + 1. A strip is given by lp/lt <= r < rp/rt,
// lz - lj*r <= z < uz - uj*r. The uncut row lengths n[] are constant on it.
#include <algorithm>
#include <cassert>
#include <climits>
#include <cstdio>
#include <cstdlib>
#ifdef NDEBUG
#error Enable assertions by removing NDEBUG
#endif
static_assert(INT_MAX >= 2147483647);
using namespace std;
using Int = long long;

static constexpr int MAX_Q=255;
static int Q, g; // g=2*gamma at Q>=11, zero for the small-Q calculation
static int n[MAX_Q+2], bucket[2*MAX_Q+4], f[MAX_Q+2];

struct Totals {
    Int cells=0, negative=0, survivors=0, maxA=0;
    Int raw=0, eligible=0, ranges=0, maxC=0;
    Int sumL=0, sumD=0, sumE=0;
    int minimum=10000000, wm=0, wd=0, wb=0, wc=0;
};
static Totals stats;

// For h in [lo,hi] all least representatives (if present) stay fixed.
// Count L at lo, then update it using the positions of the floor jumps.
static void exact(int J,int a,int d,int b,int lo,int hi) {
    static int earliest[10000], jumps[10001];
    const int m=a-d, q=Q-1;
    stats.raw+=hi-lo+1;
    if(a%m==0) return;
    for(int i=0;i*a<=b;++i) if((b-i*a)%m==0) return;

    fill(earliest,earliest+m,Q*m);
    fill(jumps,jumps+m+1,0);
    for(int j=0;j<=J;++j) {
        assert(n[j]==max(0,Q-(lo+Q*d+j*b)/a));
        assert(n[j]==max(0,Q-(hi+Q*d+j*b)/a));
        for(int i=0;i<n[j];++i) {
            int w=i*a+j*b;
            earliest[w%m]=min(earliest[w%m],w);
        }
    }
    assert((J+1)*b+lo+Q*d>=Q*a);
    int L=0,D=0;
    for(int x=0;x<m;++x) if(earliest[x]<Q*m) {
        ++D;
        L+=q-(earliest[x]+lo)/m;
        ++jumps[m-x];
    }
    ++stats.ranges;
    for(int h=lo;h<=hi;++h) {
        if(h!=lo) L-=jumps[h];
        int c=q*m-h;
        if(earliest[(c-1)%m]<=c-1) continue;
        ++stats.eligible;
        int E=3*L-q*D+h;
        stats.maxC=max(stats.maxC,Int(c));
        stats.sumL+=L;
        stats.sumD+=D;
        stats.sumE+=E;
        if(E<stats.minimum) {
            stats.minimum=E;
            stats.wm=m; stats.wd=d; stats.wb=b; stats.wc=c;
        }
        if(E<0) {
            fprintf(stderr,"negative m=%d d=%d b=%d c=%d L=%d D=%d h=%d\n",m,d,b,c,L,D,h);
            abort();
        }
    }
}

// F is the lower bound on E-h, v/rt the lower bound on z,
// and population the number of points before residue selection.
static void integers(int J,int lp,int lt,int rp,int rt,int v,
                     int lz,int lj,int uz,int uj,int F,int population) {
    for(int d=1;d<=6;++d) {
        Int top=Int(Q*d-F-1)*rt/v;
        if(v>rt) top=min(top,Int((Q-1)*d-1)*rt/(v-rt));
        assert(top<10000);
        stats.maxA=max(stats.maxA,top);
        for(int a=d+3;a<=top;++a) {
            int m=a-d;
            int hmax=min(m-1,-F-1-g*max(0,population-m)/2);
            if(hmax<0) continue;
            int bmin=max(a+1,(lp*a+lt-1)/lt);
            int bmax=(rp*a-1)/rt;
            for(int b=bmin;b<=bmax;++b) {
                int lo=max(0,lz*a-lj*b-Q*d);
                int hi=min({hmax,uz*a-uj*b-Q*d-1,(Q-1)*m-b-1});
                if(lo<=hi) exact(J,a,d,b,lo,hi);
            }
        }
    }
}

static int row(int length) {
    return length*(3*length-2*Q-1)/2;
}

// Q <= 10. Minimize over prefix lengths forming a downset.
// dp[v] is the best suffix cost under an upper bound v on its first length.
static int downset_bound(int J) {
    int dp[12]={};
    for(int j=J;j>=0;--j) {
        int best=100000;
        for(int v=0;v<=Q;++v) {
            if(v<=n[j] && v>=max(0,2-j))
                best=min(best,dp[v]+v*(6*n[j]-2*Q-1-3*v)/2);
            dp[v]=best;
        }
    }
    return dp[Q];
}

static void inspect(int J,int lp,int lt,int rp,int rt,int k,
                    int lz,int lj,int uz,int uj,int F,int population) {
    ++stats.cells;
    if(Q<11) F=downset_bound(J);
    if(F>=0) return;
    ++stats.negative;
    int v=lz*rt-lj*rp;
    // Bound (3), using z >= v/rt, z < k+1, r < rp/rt.
    if(g>0 && Int(3)*v*(Q-k-1)*(Q-k-1)*g>=Int(6*(Q-k)-F)*4*rp*(g+3*(k+1))) return;
    ++stats.survivors;
    assert(v>0);
    integers(J,lp,lt,rp,rt,v,lz,lj,uz,uj,F,population);
}

static void sweep(int base,int J,int k) {
    // Consecutive Farey intervals in [base,base+1).
    int lp=base,lt=1,rp=base*J+1,rt=J;
    while(lp<lt*(base+1)) {
        assert(rp*lt-lp*rt==1 && lt+rt>J && rt>0 && rt<=J);
        int den=lt+rt,num=lp+rp;
        fill(bucket,bucket+den,0);
        int F=0,population=0;
        for(int j=0;j<=J;++j) {
            f[j]=j*lp/lt;
            n[j]=max(0,Q-k-f[j]);
            F+=row(n[j]);
            population+=n[j];
            if(j) {
                int position=(j*num)%den;
                assert(position>0 && !bucket[position]);
                bucket[position]=j;
            }
        }
        // Sweep z upward through k <= z < k+1. The mediant orders the thresholds.
        int lj=0,lz=k;
        for(int pos=den-1;pos>=1;--pos) {
            int j=bucket[pos];
            if(!j) continue;
            int uz=k+f[j]+1;
            inspect(J,lp,lt,rp,rt,k,lz,lj,uz,j,F,population);
            if(n[j]>0) {
                F+=Q+2-3*n[j];
                --n[j];
                --population;
            }
            lj=j; lz=uz;
        }
        inspect(J,lp,lt,rp,rt,k,lz,lj,k+1,0,F,population);
        int t=(J+lt)/rt, np=t*rp-lp,nt=t*rt-lt;
        lp=rp; lt=rt; rp=np; rt=nt;
    }
}

int main() {
    Int cells=0,neg=0,surv=0,raw=0,valid=0;
    puts("Q,cells,negative_bound,survivors,raw_offsets,primitive_ranges,eligible_offsets,max_c,min_E,sum_L,sum_D,sum_E,max_a,m,d,b,c");
    for(Q=3;Q<=MAX_Q;++Q) {
        int M=0;
        while(M*M<4*Q) ++M;
        g=Q>=11?2*Q+1-3*M:0;
        stats=Totals{};
        for(int k=0;k<Q-1;++k) for(int base=1;base<Q-k;++base) {
            int s=max(0,Q-k-1-M);
            if(k>=2 && (k-1)*max(9,Q-1-M)>=6*(Q-1)) continue;
            if(k>=2 && (k-1)*s*s>=8*Q*(base+1)) continue;
            int J=(Q-k-1)/base;
            sweep(base,J,k);
        }
        const auto& x=stats;
        printf("%d,%lld,%lld,%lld,%lld,%lld,%lld,%lld,",Q,x.cells,x.negative,x.survivors,
               x.raw,x.ranges,x.eligible,x.maxC);
        if(x.eligible) printf("%d",x.minimum);
        printf(",%lld,%lld,%lld,%lld,",x.sumL,x.sumD,x.sumE,x.maxA);
        if(x.eligible) printf("%d,%d,%d,%d\n",x.wm,x.wd,x.wb,x.wc);
        else puts(",,,");
        cells+=x.cells; neg+=x.negative; surv+=x.survivors;
        raw+=x.raw; valid+=x.eligible;
    }
    fprintf(stderr,"PASS cells=%lld negative_bound=%lld survivors=%lld raw_offsets=%lld eligible_offsets=%lld\n",
            cells,neg,surv,raw,valid);
}
