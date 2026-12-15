// Finite branch m <= d*q. Integer arithmetic with arrays indexed by residue.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
using namespace std;
constexpr int SQ = 99, CAP = 6*SQ, infinity = 100000000;

int bLimit(int m, int a, int d, int q) {
    int high = 0;
    for (int I=1; I<=q && I<m; ++I) {
        int slack = (I+1)*max(0,q-(I*a+m-1)/m);
        int room = d*(d-1)-1-slack;
        if (room < 0) continue;
        int p = max(1, I+1-room);              // lower bound for P
        if (p*(p+1)/2 > m) continue;
        int cap = q*m-1;
        if (p>1) cap = min(cap,((q+1)*m-1)/(p-1));
        high = max(high,cap);
    }
    return high;
}

struct SmallStats {
    long long tested=0, rejected=0, reducible=0, zero=0;
    int highC=0, highQ=0, low=infinity;
    void print(int d) const {
        cout << d << " eligible " << tested << " bad_conductor " << rejected
             << " reducible_b_triples " << reducible << " max_c " << highC
             << " max_q " << highQ << " min_E " << low << " zeros " << zero << '\n';
    }
};

void initializeBare(int m,int a,array<int,CAP>& bare) {
    fill_n(bare.begin(),m,infinity);
    for (int i=0;i<m;++i) {
        int r=(i*a)%m;
        bare[r]=min(bare[r],i*a);
    }
}

template<class Visit>
void scanCutoffs(int m,int a,int b,int q,Visit visit) {
    assert(m<=CAP);
    array<int,CAP> w;
    fill_n(w.begin(),m,infinity);
    int bound=(q+1)*m;
    for (int base=0;base<bound;base+=b)
        for (int z=base;z<bound;z+=a)
            w[z%m]=min(w[z%m],z);
    int L=0,D=0;
    for (int r=0;r<m;++r) if (w[r]<bound) {
        ++D; L+=q-w[r]/m;
    }
    for (int t=0;t<m && q*m-t>b;++t) {
        int c=q*m-t;
        if (t>0) {
            int z=w[m-t];
            if (z<q*m) --L;
            else if (z<bound) --D;
        }
        visit(c,L,D,3*L-q*D+t,w[m-1-t]>=c);
    }
}

#ifndef TEST_DRIVER
int main() {
    array<int,CAP> bare;
    for (int d=2;d<=6;++d) {
        SmallStats stats;
        for (int q=4;q<=SQ;++q) for (int m=2;m<=d*q;++m) {
            int a=m+d;
            if (a%m==0) continue;
            int high=bLimit(m,a,d,q);
            if (high<=a) continue;
            initializeBare(m,a,bare);
            for (int b=a+1;b<=high;++b) {
                if (bare[b%m]<=b) { ++stats.reducible; continue; }
                scanCutoffs(m,a,b,q,[&](int c,int L,int D,int E,bool valid) {
                    if (!valid) { ++stats.rejected; return; }
                    if (E<0) {
                        cerr << "negative " << m << ' ' << a << ' ' << b << ' '
                             << c << " L " << L << " D " << D << " E " << E << '\n';
                        std::exit(1);
                    }
                    ++stats.tested; stats.zero+=E==0;
                    stats.low=min(stats.low,E);
                    stats.highC=max(stats.highC,c); stats.highQ=max(stats.highQ,q);
                });
            }
        }
        stats.print(d);
    }
}
#endif
