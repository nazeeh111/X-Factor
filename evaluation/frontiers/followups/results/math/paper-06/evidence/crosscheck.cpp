// Supplemental replay. Generate rational endpoints by sorting all reduced
// fractions, sweep U upward at fixed r, and count generated integers directly
// using a bounded bit vector. No least-residue calculation is used.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <numeric>
#include <vector>
#ifdef NDEBUG
#error Compile without NDEBUG
#endif
using namespace std;

using I = long long;
struct Fraction {
    int p, t;
    bool operator<(const Fraction& y) const {return p*y.t < t*y.p;}
};
static vector<Fraction> right_ends[256];
static int Q, g;
struct Counts {
    I cells=0, neg=0, kept=0, raw=0, ranges=0, valid=0, largest=0;
    I sumL=0, sumD=0, sumE=0;
    int minimum=10000000;
};
static Counts countQ;

// Bounded additive closure by shifts of g, 2g, 4g, ... .
struct Monoid {
    int words;
    uint64_t w[40960];
    void reset(int limit) {
        words=(limit+63)/64;
        assert(words>0 && words<40960);
        fill(w,w+words,0);
        w[0]=1;
    }
    void add(int g) {
        for(int shift=g;shift<64*words;shift*=2) {
            int z=shift/64, s=shift%64;
            if(s==0) {
                for(int x=words-1;x>=z;--x) w[x]|=w[x-z];
            } else {
                for(int x=words-1;x>z;--x)
                    w[x]|=(w[x-z]<<s)|(w[x-z-1]>>(64-s));
                w[z]|=w[0]<<s;
            }
        }
    }
    int has(int x) const {
        assert(x>=0 && x<words*64);
        return int((w[x/64]>>(x%64))&1);
    }
    int below(int x) const {
        int total=0;
        for(int i=0;i<x/64;++i) total+=__builtin_popcountll(w[i]);
        if(x%64) total+=__builtin_popcountll(w[x/64]&((uint64_t(1)<<(x%64))-1));
        return total;
    }
};
static Monoid generated;

static void direct(int m,int a,int b,int low_c,int high_c) {
    countQ.raw+=high_c-low_c+1;
    generated.reset(high_c+m);
    generated.add(m);
    if(generated.has(a)) return;
    generated.add(a);
    if(generated.has(b)) return;
    generated.add(b);
    ++countQ.ranges;
    int L=generated.below(low_c), D=generated.below(low_c+m)-L;
    for(int c=low_c;c<=high_c;++c) {
        if(!generated.has(c-1)) {
            int q=(c+m-1)/m;
            assert(q==Q-1);
            int E=3*L-q*D+q*m-c;
            assert(E>=0);
            ++countQ.valid;
            countQ.largest=max(countQ.largest,I(c));
            countQ.minimum=min(countQ.minimum,E);
            countQ.sumL+=L;
            countQ.sumD+=D;
            countQ.sumE+=E;
        }
        if(c<high_c) {
            L+=generated.has(c);
            D+=generated.has(c+m)-generated.has(c);
        }
    }
}

// The small-Q bound can also be computed by listing all downsets.
static int lengths[256];
static int enumerate(int j,int cap) {
    if(cap==0 || j>=Q) return 0;
    int best=1000000, cost=0;
    for(int size=0;size<=min(cap,lengths[j]);++size) {
        if(size+j>=2)
            best=min(best,cost+enumerate(j+1,size));
        cost+=2*(Q-1)-3*(Q-lengths[j]+size);
    }
    return best;
}

struct Edge {int u,j;}; // z = u - j r
static void test_strip(Fraction l,Fraction r,Edge low,Edge high,int k,int F,int population) {
    ++countQ.cells;
    if(Q<=10) F=enumerate(0,Q);
    if(F>=0) return;
    ++countQ.neg;
    I numerator=low.u*r.t-low.j*r.p;
    if(Q>=11) {
        I u=Q-k-1;
        I scaled=(F-6*(u+1))*4*r.p*(g+3*(k+1)) + 3*numerator*u*u*g;
        if(scaled>=0) return;
    }
    ++countQ.kept;
    assert(numerator>0);
    for(int d=6;d>=1;--d) {
        for(int m=3;;++m) {
            int a=m+d,q=Q-1;
            if(a*numerator>I(Q*d-F-1)*r.t) break;
            if(numerator>r.t && a*numerator>I(Q*d+m-1)*r.t) break;
            assert(a<10000);
            // U=(c+m)/a, so c=(Q-z)*a-m.
            int c0=max((q-1)*m+1,q*m+1+F+g*max(0,population-m)/2);
            if(c0>q*m) continue;
            for(int b=(a*r.p-1)/r.t;b>a && b*l.t>=l.p*a;--b) {
                int from=max({c0,b+1,(Q-high.u)*a+high.j*b-m+1});
                int to=min(q*m,(Q-low.u)*a+low.j*b-m);
                if(from<=to) direct(m,a,b,from,to);
            }
        }
    }
}

static int contribution(int n) {return n*(3*n-2*Q-1)/2;}

static void section(int base,int k,int J) {
    int head[256], next[256], floor_j[256];
    Fraction prev{base,1};
    for(auto frac:right_ends[J]) {
        Fraction now{frac.p+base*frac.t,frac.t};
        // Just below the right endpoint r=now-epsilon the positive fractional parts are
        // sorted by residue (0 is last), breaking ties by *decreasing* j.
        fill(head,head+now.t+1,0);
        int population=Q-k, F=contribution(population);
        lengths[0]=population;
        if(Q<=10) fill(lengths+J+1,lengths+Q,0);
        for(int j=1;j<=J;++j) {
            floor_j[j]=(j*now.p-1)/now.t;
            int bucket=j*now.p-floor_j[j]*now.t;
            next[j]=head[bucket]; head[bucket]=j;
            lengths[j]=max(0,Q-k-1-floor_j[j]);
            population+=lengths[j];
            F+=contribution(lengths[j]);
        }
        Edge top{k+1,0};
        for(int bucket=1;bucket<=now.t;++bucket) {
            for(int j=head[bucket];j;j=next[j]) {
                Edge bottom{k+1+floor_j[j],j};
                test_strip(prev,now,bottom,top,k,F,population);
                int new_length=max(0,Q-k-floor_j[j]);
                F+=contribution(new_length)-contribution(lengths[j]);
                population+=new_length-lengths[j];
                lengths[j]=new_length;
                top=bottom;
            }
        }
        test_strip(prev,now,{k,0},top,k,F,population);
        prev=now;
    }
    assert(prev.p==base+1 && prev.t==1);
}

int main() {
    for(int J=1;J<=254;++J) {
        for(int t=1;t<=J;++t)
            for(int p=1;p<=t;++p)
                if(gcd(p,t)==1) right_ends[J].push_back({p,t});
        sort(right_ends[J].begin(),right_ends[J].end());
    }
    puts("Q,cells,negative_bound,survivors,raw_offsets,primitive_ranges,eligible_offsets,max_c,min_E,sum_L,sum_D,sum_E");
    for(Q=3;Q<=255;++Q) {
        countQ=Counts{};
        int M=0;
        while(M*M<4*Q) ++M;
        g=Q<11 ? 0 : 2*Q+1-3*M;
        for(int base=Q-1;base>=1;--base) {
            for(int k=Q-base-1;k>=0;--k) {
                if((k-1)*9>=6*(Q-1)) continue;
                if(k>=2 && (k-1)*(Q-1-M)>=6*(Q-1)) continue;
                if(k>=2 && Q-k-1>M &&
                   (k-1)*(Q-k-1-M)*(Q-k-1-M)>=8*Q*(base+1)) continue;
                section(base,k,(Q-1-k)/base);
            }
        }
        auto x=countQ;
        printf("%d,%lld,%lld,%lld,%lld,%lld,%lld,%lld,",Q,x.cells,x.neg,x.kept,x.raw,x.ranges,x.valid,x.largest);
        if(x.valid) printf("%d",x.minimum);
        printf(",%lld,%lld,%lld\n",x.sumL,x.sumD,x.sumE);
    }
}
