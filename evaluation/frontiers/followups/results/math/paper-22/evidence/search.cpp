// C++17. Enumerate forced near-relations, then count by direct monoid membership.
// The optional argument is an output path for the per-triple cross-check table.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Z = long long;
using Pair = pair<Z,Z>;
using Catalogue = map<Pair,Z>;
constexpr Z cap = 42;

struct Cell { Z x=0, y=0, value=0; };
struct Counts { Z tests=0, integral=0, retained=0, passed=0; };

// Upper bound on f-t using the triangular bound, before m and b are known.
Z coarse(Z d,Z t) {
    const Z r=d-1;
    Z f=0;
    while ((f+1)*(f+2)/2 <= d*t+r*r-1) ++f;
    return min(r,f-t);
}

// For a first label, charge the smallest possible distinct column offsets.
// Keep every offset whose multiple of a is close enough to a multiple of b.
Z gain(Z d,Z a,Z b,Z t,Z delta,Z n) {
    const Z r=d-1, s=d*t-delta;
    Z f=1, spent=1; // offset zero
    for (Z h=1; h<=t+n*r-2; ++h) {
        const Z rem=h*a%b;
        if (min(rem,b-rem)>=s) continue;
        spent+=h+1;
        if (spent>s+n*r-1) break;
        ++f;
    }
    return min(r,f-t);
}

bool survives(Z d,Z m,Z b,Z Q,Z J,Z t,Z j,Z T,Z H,Z delta,Z e,Counts& stats) {
    const Z a=m+d, r=d-1;
    array<Cell,7> cells{};
    for (Z y=0; y<=J && y*b<(Q+1)*m; ++y) {
        // s is a positive distance to a multiple of m.
        for (Z s=m-(y*b)%m; s<=d*cap; s+=m) {
            const Z x=(s+d-1)/d, u=d*x-s;
            if (!u) continue;
            const Z value=x*a+y*b;
            if (value>=(Q+1)*m) continue;
            Cell& old=cells[u];
            if (!old.value || value<old.value) old={x,y,value};
        }
    }
    if (cells[delta].x!=t || cells[delta].y!=j ||
        cells[delta+e].x!=t-T || cells[delta+e].y!=j+H) return false;
    ++stats.retained;
    Z n=0;
    for (Z u=1;u<=r;++u) n+=(cells[u].x!=0);
    Z sum=0;
    for (Z u=1;u<=r;++u) if (cells[u].x) {
        const Z g=gain(d,a,b,cells[u].x,u,n);
        sum += (u==delta || u==delta+e) ? g : max(0LL,g);
    }
    return sum>0;
}

Catalogue enumerate(Z d,Counts& stats) {
    const Z r=d-1;
    array<Z,cap+1> bound{};
    for (Z t=1;t<=cap;++t) bound[t]=coarse(d,t);
    Catalogue triples;
    for (Z t=2;t<=cap;++t)
    for (Z T=1;T<t;++T) {
        if (bound[t]+bound[t-T]+(r-2)*r<=0) continue;
        const Z Q=d*T+d*d+r*r;
        for (Z H=1;H<=T;++H)
        for (Z delta=1;delta<=r;++delta)
        for (Z other=1;other<=r;++other) {
            const Z e=other-delta;
            if (!e || (H==T && e<0)) continue;
            const Z K=d*T+e, J=d*H+d+r*r;
            for (Z j=0;j+H<=J;++j) {
                ++stats.tests;
                const Z M=(t+1)*(j+1)+(t-T+1)*H;
                const Z S=(d*t-delta)*H+j*K;
                for (Z z=H-(j*T)%H; z*M<=S; z+=H) {
                    if (S%z) continue;
                    const Z m=S/z, a=m+d;
                    if ((T*a+e)%H) continue;
                    const Z b=(T*a+e)/H;
                    ++stats.integral;
                    if (!survives(d,m,b,Q,J,t,j,T,H,delta,e,stats)) continue;
                    ++stats.passed;
                    Z& depth=triples[{m,b}];
                    depth=max(depth,Q);
                }
            }
        }
    }
    return triples;
}

struct Summary {
    Z good=0, bad=0, empty=0, tuples=0, noncoprime=0, nonmultiple=0, zeros=0;
    Z maxm=0, maxc=0, maxq=0, minimum=1000000000, minLarge=1000000000;
    Z minLargeM=0,minLargeB=0,minLargeC=0;
};

void sweep(Z d,Z m,Z b,Z Q,Summary& all,ostream* table) {
    const Z a=m+d, C=Q*m;
    if (table) *table<<d<<' '<<m<<' '<<b<<' '<<Q;
    bool ok=(m>1 && a<b && a%m!=0);
    for (Z i=0;i*a<=b;++i) if ((b-i*a)%m==0) ok=false;
    if (!ok) {
        ++all.bad;
        if (table) *table<<" invalid\n";
        return;
    }
    ++all.good;
    all.maxm=max(all.maxm,m);
    const bool common=gcd(gcd(m,a),b)>1;
    // G is the monoid generated before adjoining the conductor tail.
    vector<unsigned char> G(C+m);
    G[0]=1;
    for (Z u=1;u<C+m;++u)
        G[u]=(u>=m && G[u-m]) || (u>=a && G[u-a]) || (u>=b && G[u-b]);

    Z L=0,D=1, count=0,minE=1000000000, sumL=0,sumD=0,sumE=0;
    for (Z c=1;c<=C;++c) {
        L+=G[c-1];
        D+=G[c+m-1]-G[c-1];
        if (c<=b || G[c-1]) continue;
        const Z q=(c+m-1)/m;
        const Z E=3*L-q*D+q*m-c;
        if (E<0) {
            cerr<<"Negative "<<m<<" "<<a<<" "<<b<<" "<<c
                <<" L="<<L<<" D="<<D<<" q="<<q<<" E="<<E<<'\n';
            exit(1);
        }
        ++count; sumL+=L; sumD+=D; sumE+=E;
        minE=min(minE,E);
        all.zeros+=(E==0);
        all.nonmultiple+=(c%m!=0);
        all.maxc=max(all.maxc,c);
        all.maxq=max(all.maxq,q);
        if (c>400 && E<all.minLarge) {
            all.minLarge=E; all.minLargeM=m; all.minLargeB=b; all.minLargeC=c;
        }
    }
    all.empty+=(count==0);
    all.tuples+=count;
    if (common) all.noncoprime+=count;
    all.minimum=min(all.minimum,minE);
    if (table) *table<<' '<<count<<' '<<sumL<<' '<<sumD<<' '<<sumE<<' '<<(count?minE:-1)<<'\n';
}

int main(int argc,char** argv) {
    ofstream file;
    if (argc>1) {
        file.open(argv[1]);
        if (!file) return 2;
    }
    for (Z d=3;d<=6;++d) {
        Counts counters;
        Catalogue triples=enumerate(d,counters);
        Summary stats;
        for (auto const& item:triples)
            sweep(d,item.first.first,item.first.second,item.second,stats,argc>1?&file:nullptr);
        cout<<"d="<<d<<" parameters="<<counters.tests<<" integral="<<counters.integral
            <<" tied="<<counters.retained<<" passed="<<counters.passed<<" distinct="<<triples.size()
            <<" invalid="<<stats.bad<<" primitive="<<stats.good<<" empty="<<stats.empty
            <<" cases="<<stats.tuples<<" common_factor="<<stats.noncoprime
            <<" c_mod_m_nonzero="<<stats.nonmultiple<<" max_m="<<stats.maxm
            <<" max_q="<<stats.maxq<<" max_c="<<stats.maxc<<" min="<<stats.minimum
            <<" zeros="<<stats.zeros<<" min_above_400="<<stats.minLarge
            <<" example="<<stats.minLargeM<<","<<stats.minLargeM+d<<","<<stats.minLargeB
            <<","<<stats.minLargeC<<endl;
    }
    if (argc>1) { file.close(); if (!file) return 2; }
}
