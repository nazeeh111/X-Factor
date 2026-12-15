// C++17, one process. No external data or precomputed tables.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int Q = 42;
using std::min;
using std::max;
using std::cout;
struct Totals {
    long long inputs = 0, primitive = 0, tested = 0, valid = 0, zeros = 0;
    long long sumL = 0, sumD = 0, sumE = 0;
    int low = 100000000, high_c = 0;
    std::array<int,6> witness{};
    void print(int d, const char* region) const {
        cout << d << ' ' << region << " inputs " << inputs << " triples " << primitive
             << " cuts " << tested << " valid " << valid << " zeros " << zeros
             << " sumL " << sumL << " sumD " << sumD << " sumE " << sumE
             << " max_c " << high_c;
        if(valid) {
            cout << " min " << low << " at";
            for (int x : witness) cout << ' ' << x;
        }
        cout << std::endl;
    }
};

// The tested c's have q in [lo,hi] and c>b. stop if any E is negative.
// Optional print mode exposes individual tuples to a separate implementation.
void scan(int m, int a, int b, int lo, int hi, Totals &stats,
          bool dump=false, int cap=100000000) {
    ++stats.inputs;
    lo = max(lo,b/m+1);
    if (lo>hi || a%m==0) return;
    for(int x=0; x<=b; x+=a) if((b-x)%m==0) return;
    ++stats.primitive;
    const int limit = (hi+1)*m;
    std::vector<int> level(m,hi+1);
    for(int y=0;y<limit;y+=b) {
        for(int z=y;z<limit;z+=a) {
            const int r=z%m;
            level[r]=min(level[r],z/m);
        }
    }
    std::array<int,Q+2> hist{};
    for (int v:level) ++hist[v];

    int startL=0, startD=0;
    for(int q=1;q<=hi;++q) {
        // p=q-1.  At this point startL counts generated values < p*m.
        startD+=hist[q-1]; // residues with first occurrence <= level p
        if (q>=lo) {
            const int base=(q-1)*m;
            int L=startL, D=startD;
            stats.tested+=max(0,min(q*m,cap)-max(base,b));
            for(int r=0;r<m;++r) {
                const int v=level[r];
                L+=(v<q);
                D+=(v==q);
                const int c=base+r+1;
                if (v<q || c<=b || c>cap) continue;
                const int E=3*L-q*D+(m-1-r);
                ++stats.valid;
                stats.sumL+=L;
                stats.sumD+=D;
                stats.sumE+=E;
                stats.zeros+=(E==0);
                stats.high_c=max(stats.high_c,c);
                if(E<stats.low) {
                    stats.low=E;
                    stats.witness={m,a,b,c,L,D};
                }
                if (dump)
                    cout<<m<<' '<<a<<' '<<b<<' '<<c<<' '<<L<<' '<<D<<' '<<E<<'\n';
                if (E<0 && !dump) {
                    cout<<"NEGATIVE "<<m<<' '<<a<<' '<<b<<' '<<c<<' '<<L<<' '<<D<<' '<<E<<std::endl;
                    std::exit(1);
                }
            }
        }
        startL+=startD;
    }
}

void small(int d) {
    Totals stats;
    for(int m=2;m<=Q*d;++m) {
        int a=m+d;
        for(int b=a+1;b<Q*m;++b)
            scan(m,a,b,(m+d-1)/d,Q,stats);
    }
    stats.print(d,"small");
}

void large(int d) {
    // Store the least K producing each integral candidate, in ascending K.
    std::map<std::pair<int,int>,int> first;
    for (int K=1;K<=Q;++K)
    for (int j=1;j<K;++j)
    for (int h=j+1;h<K;++h)
    for (int l=j+1;l<K;++l)
    for (int n=max(h,l)+1;n<K;++n) {
        int det=h*l-j*n;
        if(det<=0 || det>h-j) continue;
        for(int x=(K-1)*d+1;x<=K*d;++x)
        for(int y=(K-1)*d+1;y<=K*d;++y) {
            const int A=h*x-j*y, B=n*x-l*y;
            if (A%det || B%det) continue;
            const int a=A/det, b=B/det, m=a-d;
            if(m<=K*d || b<=a || b>=Q*m) continue;
            first.emplace(std::make_pair(m,b),K);
        }
    }
    Totals stats;
    for (auto const& entry:first) {
        const int m=entry.first.first, b=entry.first.second;
        scan(m,m+d,b,entry.second,min(Q,(m-1)/d),stats);
    }
    stats.print(d,"large");
}

void audit() {
    constexpr int cap=80;
    for(int m=2;m<cap;++m)
    for(int d=1;d<=6;++d)
    for(int b=m+d+1;b<cap;++b) {
        Totals stats;
        scan(m,m+d,b,1,(cap+m-1)/m,stats,true,cap);
    }
    Totals known;
    scan(19,26,27,5,5,known,true,90);
}
}

int main(int argc,char** argv) {
    if (argc==2 && std::string(argv[1])=="audit") {
        audit();
        return 0;
    }
    if(argc!=1 && argc!=2) return 2;
    for(int d=2;d<=6;++d) {
        if (argc==2 && d!=std::atoi(argv[1])) continue;
        small(d);
        if (d>=3) large(d);
    }
    cout<<"No negative E in the candidate regions."<<std::endl;
}
