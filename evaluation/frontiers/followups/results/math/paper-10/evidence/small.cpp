// Finite branch m <= d*q. Integer arithmetic with arrays indexed by residue.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
constexpr int Q = 99, CAP = 6*Q, inf = 100000000;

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

struct Stats {
    long long tested=0, rejected=0, reducible=0, zero=0;
    int highC=0, highQ=0, low=inf;
    void print(int d) const {
        cout << d << " eligible " << tested << " bad_conductor " << rejected
             << " reducible_b_triples " << reducible << " max_c " << highC
             << " max_q " << highQ << " min_E " << low << " zeros " << zero << '\n';
    }
};

#ifndef TEST_DRIVER
int main() {
    array<int,CAP> bare, w;
    for (int d=2;d<=6;++d) {
        Stats stats;
        for (int q=4;q<=Q;++q) for (int m=2;m<=d*q;++m) {
            int a=m+d;
            if (a%m==0) continue;
            int high=bLimit(m,a,d,q);
            if (high<=a) continue;
            fill_n(bare.begin(),m,inf);
            for (int i=0;i<m;++i) {
                int r=(i*a)%m;
                bare[r]=min(bare[r],i*a);
            }
            for (int b=a+1;b<=high;++b) {
                if (bare[b%m]<=b) { ++stats.reducible; continue; }
                fill_n(w.begin(),m,inf);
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
                    if (w[m-1-t]<c) { ++stats.rejected; continue; }
                    int E=3*L-q*D+t;
                    if (E<0) {
                        cerr << "negative " << m << ' ' << a << ' ' << b << ' '
                             << c << " L " << L << " D " << D << " E " << E << '\n';
                        return 1;
                    }
                    ++stats.tested; stats.zero+=E==0;
                    stats.low=min(stats.low,E);
                    stats.highC=max(stats.highC,c); stats.highQ=max(stats.highQ,q);
                }
            }
        }
        stats.print(d);
    }
}
#endif
