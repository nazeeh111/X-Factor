// Finite branch m > d*q. Every negative instance has at least one witness
// consisting of a row k and two nearby residues from (4) of the report.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
constexpr int Q=99, inf=100000000;

struct Stats {
    long long raw=0, viable=0, probes=0, invalid=0, tested=0, zero=0;
    int low=inf, highQ=0, highC=0, highM=0;
    void print(int d) const {
        cout << d << " raw " << raw << " viable " << viable
             << " probes " << probes << " invalid " << invalid
             << " tested " << tested << " zeros " << zero << " min_E " << low
             << " max_q " << highQ << " max_c " << highC << " max_m " << highM << endl;
    }
};

// Canonical pairs within the square 0 <= i,j <= cap, for values < (cap+1)m.
// At each j store the largest allowed i, before the conductor cutoff.
struct Diagram {
    array<int,Q+1> last;
    int top;
    bool primitive;
    Diagram(int m, int a, int b, int cap) {
        int d=a-m;
        assert(cap*d<m && cap<=Q);
        top=cap;
        primitive=(b%m!=0 && (b%m%d!=0 || (b%m/d)*a>b));
        fill_n(last.begin(),cap+1,cap);
        for (int h=1;h<=cap;++h) {
            int y=h*b%m;
            if (y%d==0) {
                int p=y/d;
                if (p<=cap) {
                    if (p*a>h*b) last[0]=min(last[0],p-1);
                    else top=min(top,h-1);
                }
            }
            if ((m-y)%d==0) last[h]=min(last[h],(m-y)/d-1);
        }
        for (int j=1;j<=top;++j) last[j]=min(last[j],last[j-1]);
    }
    bool has(int i, int j) const { return j<=top && i<=last[j]; }
};

struct Result { int L,D,E; bool valid; };
Result countRows(int m, int a, int b, int q, int t, const Diagram& rows) {
    int d=a-m, c=q*m-t, L=0,D=0;
    bool valid=rows.primitive && b<c;
    for (int j=0;j<=rows.top && j*b<c+m;++j) {
        int width=1+min(rows.last[j],(c+m-1-j*b)/a);
        int h=(j*b+t)/m, residue=(j*b+t)%m;
        int v=m-residue;
        int carries=max(0,width-(v+d-1)/d);
        D+=width;
        L+=(q-h)*width-width*(width-1)/2-carries;
        // c-1 in this row modulo m? Check whether its representative is below c.
        if ((v-1)%d==0) {
            int i=(v-1)/d;
            if (i<width && i*a+j*b<c) valid=false;
        }
    }
    return {L,D,3*L-q*D+t,valid};
}

#ifndef TEST_DRIVER
// A necessary lower bound on a from m>d*q and the area of the boundary.
int minA(int d,int q,int budget) {
    int lo=d*q+1;
    if (q>=budget+2) {
        int p=q-budget;
        lo=max(lo,p*(p+1)/2);
    }
    return lo+d;
}

bool checkWitness(Stats& stats, int d,int N,int j,int n,int H,int r,
                  int p,int eps,int a,int b) {
    int m=a-d,B=d*(d-2)-1;
    ++stats.raw;
    if (N>=B+2 && (N-B-1)*b >= (N+1)*m) return true;
    int cap=min(Q,(m-1)/d);
    Diagram rows(m,a,b,cap);
    if (!rows.primitive || !rows.has(N-r,j) || !rows.has(N-r-H,j+n)) return true;
    // Count distinct p-values that can support the same k, before fixing v.
    unsigned mask=0;
    for(int l=1;l<=rows.top && l<=N-2;++l) {
        int z=l*b, R=(z+m-1)/m;
        if(R>=N)break;
        int P=N*d+z-R*a;
        if(P>0 && P<=B && z<R*m && rows.has(N-R,l)) mask|=1u<<P;
    }
    int first=max(p,p+eps)+1;
    if(__builtin_popcount(mask)<=(first+d-1)/d) return true;
    ++stats.viable;
    for(int v=first;v<=B+1 && v<m;++v) {
        if(__builtin_popcount(mask & ((1u<<v)-1))<=(v+d-1)/d) continue;
        for(int k=0;k<=cap-N;++k) {
            if (!rows.has(N-r,j+k) || !rows.has(N-r-H,j+n+k)) break;
            int u=(k*b+v+m-1)/m;
            int q=N+u-1, t=u*m-k*b-v;
            if (q>cap || a<minA(d,q,B)) break;
            if (q>=B+2 && (rows.last[0]<q-1 || rows.top<q-B-1)) break;
            if (q>=B+2 && (q-B-1)*b+t >= (q+1)*m) continue;
            if (t>(q+1)*(q+2)/2+B) continue;
            ++stats.probes;
            Result z=countRows(m,a,b,q,t,rows);
            if (!z.valid) { ++stats.invalid; continue; }
            int c=q*m-t;
            ++stats.tested;
            stats.zero+=z.E==0;
            stats.low=min(stats.low,z.E);
            stats.highQ=max(stats.highQ,q); stats.highM=max(stats.highM,m);
            stats.highC=max(stats.highC,c);
            if (z.E<0) {
                cerr << "negative " << m << ' ' << a << ' ' << b << ' ' << c
                     << " L " << z.L << " D " << z.D << " E " << z.E << endl;
                return false;
            }
        }
    }
    return true;
}

int main() {
    for (int d=3;d<=6;++d) {
        Stats stats;
        int B=d*(d-2)-1;
        for (int N=4;N<=Q;++N) {
            int amin=minA(d,N,B);
            for (int j=1;j+2<N;++j) for (int n=1;j+n+1<N;++n) {
                int maxK=(n*N*d+j*d)/amin;
                for (int H=n;H+j+1<N;++H) {
                    // K=n*r-j*H must be positive.
                    for (int r=max(j+1,j*H/n+1);r+H<N;++r) {
                        int K=n*r-j*H;
                        if (K>maxK) break;
                        for (int eps=1-d;eps<d;++eps) {
                            if (!eps || (H==n && eps<n)) continue;
                            for (int p=1;p<=B;++p) {
                                if (p+eps<1 || p+eps>B) continue;
                                if (p>=d*(N-r) || p+eps>=d*(N-r-H)) continue;
                                int x=n*(N*d-p)+j*eps;
                                if (x%K) continue;
                                int a=x/K;
                                if (a<amin || (H*a+eps)%n) continue;
                                int b=(H*a+eps)/n;
                                if (b<=a) continue;
                                if (!checkWitness(stats,d,N,j,n,H,r,p,eps,a,b)) return 1;
                            }
                        }
                    }
                }
            }
        }
        stats.print(d);
    }
}
#endif
