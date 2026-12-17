// Exact finite reduction and exhaustive residual check. C++17.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>
using namespace std;
using i64 = long long;
constexpr int STOP = 230, BINS = 32;
struct Stats {
    i64 patterns=0, survivors=0, intervals=0, raw=0, nonprimitive=0, gaps_fail=0, valid=0;
    int minE=1000000000, maxm=0, maxc=0;
    array<i64,7> by_gap{};
    array<int,5> witness{};
};
[[noreturn]] void fail(const char *s) {
    fprintf(stderr,"FAILED %s\n",s);
    exit(1);
}

// For consecutive rho in [lo,hi], c=qm-rho. Require 0<=lo<=hi<m and m<a<b<qm-hi.
// The callback gets exactly the admissible tuples and their counts.
#ifdef AUDIT
#include "audit.hpp"
#endif
template<class Callback>
void sweep(int q,int m,int a,int b,int lo,int hi,Stats &log,Callback emit) {
    if(!(0<=lo && lo<=hi && hi<m && m<a && a<b && b<q*m-hi)) fail("bad sweep limits");
    ++log.intervals;
    log.raw+=hi-lo+1;
    bool reject=(a%m==0);
    for(int v=b;v>=0;v-=a) if(v%m==0) {reject=true;break;}
#ifdef AUDIT
    Reference reference(q,m,a,b,lo);
    if(reference.reject!=reject) fail("primitive test disagrees");
#endif
    if(reject) {log.nonprimitive+=hi-lo+1;return;}
    // Minimum of i*a+j*b in each residue up to the largest necessary cutoff.
    int cutoff=(q+1)*m-lo;
    vector<int> w(m,cutoff);
    for(int y=0;y<cutoff;y+=b) {
        int h=y%m;
        for(int x=y;x<cutoff;x+=a) {
            w[h]=min(w[h],x);
            h+=a-m;
            if(h>=m) h%=m;
        }
    }
    int D=0,L=0;
    for(int t:w) if(t<cutoff) {
        ++D;
        L+=q-(lo+t)/m;
    }
    for(int rho=lo;rho<=hi;rho++) {
        int c=q*m-rho;
        int minimum=w[m-1-rho]; // residue of c-1
#ifdef AUDIT
        reference.compare(c,m,minimum>c-1,L,D);
#endif
        if(minimum>c-1) {
            ++log.valid;
            int E=3*L-q*D+rho;
            emit(m,a,b,c,L,D,E);
        } else ++log.gaps_fail;
        // Moving c down by one loses c-1 on the left and shifts the right interval.
        if(minimum<=c-1) --L;
        else if(minimum==c-1+m) --D;
    }
}

struct Window {
    int low=1000000000, high=0;
    void include(int L,int H) {
        low=min(low,L);high=max(high,H);
    }
};

int contribution(int q,int p) { return p*(3*p-3-2*q)/2; }

// Minimize the lower sum on any downset of the full diagram, allowing the empty set.
// dp[x] is the suffix minimum for a cap of x on the next row length.
int least_sum(int q,int J,const int *P) {
    int dp[STOP+2]={};
    for(int j=J;j>=0;j--) {
        int best=0;
        for(int x=1;x<=q+1;x++) {
            if(x<=P[j])
                best=min(best,dp[x]+x*(6*P[j]-3*x-3-2*q)/2);
            dp[x]=best;
        }
    }
    return dp[q+1];
}

void region(int q,int n,int k,int lower,Stats &log) {
    // n=floor(A), k=floor(B), A=n+x, B=k+y, 0<=x,y<1.
    int N=q+1-n,J=(N-1)/k;
    if(J<=0) return; // T=N-x > B >= k since b<c
    int twice_w=q-6-3*(n+1); // twice a uniform lower bound for the omission coefficient
    Window ranges[7][BINS];
    int P[STOP+2],head[STOP+2],link[STOP+2];
    for(int s=1;s<=J;s++) for(int r=1;r<=s;r++) if(gcd(r,s)==1) {
#ifdef AUDIT
        VertexAudit vertices;
        vertices.prepare(q,n,k,J,r,s);
#endif
        // Sweep the thresholds in x at y=r/s, visiting tied rows in increasing j.
        // Initial lengths at x infinitesimally below zero, clipped at zero.
        fill(head,head+s,-1);
        int full=0,F=0;
        for(int j=J;j>=0;j--) {
            int t=(s-j*r%s)%s;
            link[j]=head[t];head[t]=j;
            P[j]=max(0,N-k*j-(j*r+s-1)/s+1);
            full+=P[j];F+=contribution(q,P[j]);
        }
        for(int t=0;t<s;t++) for(int j=head[t];j!=-1;j=link[j]) {
            if(P[j]>0) {
                --full;--P[j];
                F-=3*P[j]-q;
            }
            if(link[j]<0 && s>1) continue;
            ++log.patterns;
#ifdef AUDIT
            vertices.check(t,j,full,F,P);
#endif
            int f=twice_w<0 ? least_sum(q,J,P) : F;
            if(f>=0) continue;
            // A>=A0=u/s, B<=B0=v/s, N-1<T<=Z/s.
            int u=n*s+t,v=k*s+r,Z=(q+1)*s-u;
            if(u<=0) fail("negative lower sum with zero offset bound");
            // For twice_w>0 the packing contribution times s is at least num/den.
            i64 num=3LL*u*twice_w*(N-1)*(N-1)*s*s;
            i64 den=4LL*v*(twice_w*s+3*u);
            if(twice_w>0 && num>=den*(6LL*Z-i64(f)*s)) continue;
            int first=-1;
            for(int d=1;d<=6;d++) {
                if(twice_w>0 && num>=den*(i64(d)*Z-i64(f)*s)) continue;
                // f+rho<0 and rho<m, using rho>=A0*m-d*Z/s.
                int H=int((i64(d)*Z-i64(f)*s-1)/u);
                if(u>s) H=min(H,(d*Z-1)/(u-s));
                int L=lower;
                if(twice_w>0) L=max(L,full+(2*f)/twice_w); // rounds negative quotient toward zero
                if(H<L) continue;
                ++log.survivors;
                if(H>10000) fail("large residual window");
                // Every possible floor(BINS*y) is enclosed in [first,last].
                if(first<0) {
                    first=0;
                    for(int h=1;h<=J;h++)
                        first=max(first,(N-k*h-P[h]-1)*BINS/h);
                }
                int last=min(BINS-1,BINS*r/s);
                for(int bin=first;bin<=last;bin++) ranges[d][bin].include(L,H);
            }
        }
#ifdef AUDIT
        vertices.finish();
#endif
    }

    for(int d=1;d<=6;d++) for(int bin=0;bin<BINS;bin++) {
        Window window=ranges[d][bin];
        for(int m=window.low;m<=window.high;m++) {
            log.maxm=max(log.maxm,m);
            int a=m+d;
            int lo=max(0,n*a-(q+1)*d);
            int hi=min(m-1,(n+1)*a-(q+1)*d-1);
            if(lo>hi) continue;
            int start=max(a+1,k*a+(bin*a+BINS-1)/BINS);
            int end=min(q*m-lo-1,k*a+((bin+1)*a-1)/BINS);
            for(int b=start;b<=end;b++) {
                sweep(q,m,a,b,lo,min(hi,q*m-b-1),log,
                    [&](int m1,int a1,int b1,int c,int L,int D,int E) {
                        ++log.by_gap[d];
                        log.maxc=max(log.maxc,c);
                        if(E<log.minE) {
                            log.minE=E;log.witness={m1,a1,b1,c,E};
                        }
                        if(E<0) {
                            fprintf(stderr,"negative %d %d %d %d L=%d D=%d E=%d\n",
                                    m1,a1,b1,c,L,D,E);
                            fail("counterexample");
                        }
                    });
            }
        }
    }
}

void show(int q,const Stats &S) {
    if(S.raw!=S.nonprimitive+S.gaps_fail+S.valid) fail("counts");
    printf("%d %lld %lld %lld %lld %lld %lld %lld %d %d",q,S.patterns,S.survivors,
           S.intervals,S.raw,S.nonprimitive,S.gaps_fail,S.valid,S.maxm,S.maxc);
    for(int d=1;d<=6;d++) printf(" %lld",S.by_gap[d]);
    for(int x:S.witness) printf(" %d",x);
    printf("\n");fflush(stdout);
}
#ifndef TEST_SWEEP
int main() {
    Stats log;
    puts("through_q patterns survivors intervals raw nonprimitive wrong_conductor valid max_m max_c d1 d2 d3 d4 d5 d6 min_m min_a min_b min_c min_E");
    for(int q=2;q<STOP;q++) {
        int lower=max(2,2*q/3-8);
        int nmax=q>=60 ? 3 : 1+6*q/(lower+6);
        int kmax=q>=60 ? 9 : q-1;
        for(int n=0;n<=nmax;n++) for(int k=1;k<=kmax;k++)
            region(q,n,k,lower,log);
        show(q,log);
    }
}
#endif
