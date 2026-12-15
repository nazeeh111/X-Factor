// Optional check without the offset bound. The candidate loop is shared
// in substance with search.cpp. It uses only the triangular estimate here.
// A separate packed sweep checks a much larger superset.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <map>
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


Z gain(Z d,Z t,Z delta,Z n) {
    Z v=0;
    while ((v+1)*(v+2)/2<=d*t-delta+n*(d-1)-1) ++v;
    return min(d-1,v-t);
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
        const Z g=gain(d,cells[u].x,u,n);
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


using Bits=unsigned long long;
struct Summary {
    Z triples=0, bad=0, domain=0, tuples=0, tested=0;
};
Bits prefix(Z size) { return size==64 ? ~0ULL : (1ULL<<size)-1; }

void sweep(Z d,Z m,Z b,Z Q,Summary& stats) {
    const Z a=m+d;
    if (a%m==0) {++stats.bad;return;}
    for (Z x=0;x<=b;x+=a) if ((b-x)%m==0) {++stats.bad;return;}
    ++stats.triples;
    stats.domain+=Q*m;
    const Z K=(m+63)/64;
    vector<Bits> grid((Q+1)*K,0);
    // Born in layer q at residue u when p[u]=q
    vector<Z> p(m,Q+1);
    for (Z y=0;y<(Q+1)*m;y+=b)
    for (Z v=y;v<(Q+1)*m;v+=a) {
        const Z U=v%m, V=v/m;
        p[U]=min(p[U],V);
    }
    for (Z u=0;u<m;++u) if(p[u]<=Q) grid[K*p[u]+u/64]|=1ULL<<(u%64);
    Z L=0,D=1;
    for (Z q=1;q<=Q;++q) {
        for (Z k=0;k<K;++k) {
            const Bits old=grid[k], fresh=grid[q*K+k];
            grid[k]|=fresh;
            const Z lo=64*k, hi=min(lo+64,m), base=(q-1)*m;
            const int nOld=__builtin_popcountll(old), nNew=__builtin_popcountll(fresh);
            // Indices 0..skip-1 correspond to c<=b.
            Z count=hi-lo-nOld;
            if (base+lo<b) {
                const Z skip=min(b-base-lo,hi-lo);
                count-=skip-__builtin_popcountll(old&prefix(skip));
            }
            stats.tuples+=count;
            if(count>0 && 3*L-q*(D+nNew)+m-hi<0) {
                ++stats.tested;
                for (Z u=1;u<=hi-lo;++u) {
                    const Z c=base+lo+u;
                    if (c<=b || (old>>(u-1)&1)) continue;
                    const Z l=L+__builtin_popcountll(old&prefix(u));
                    const Z right=D+__builtin_popcountll(fresh&prefix(u));
                    if (3*l-q*right+m-lo-u<0) {
                        cerr<<"Negative "<<m<<" "<<a<<" "<<b<<" "<<c<<endl;
                        exit(1);
                    }
                }
            }
            L+=nOld;
            D+=nNew;
        }
    }
}
int main() {
    for (Z d=3;d<=6;++d) {
        Counts c;
        Catalogue triples=enumerate(d,c);
        Summary stats;
        for(auto const& item:triples)
            sweep(d,item.first.first,item.first.second,item.second,stats);
        cout<<"d="<<d<<" retained="<<c.retained<<" passed="<<c.passed<<" distinct="<<triples.size()
            <<" invalid="<<stats.bad<<" primitive="<<stats.triples
            <<" domain="<<stats.domain<<" cases="<<stats.tuples<<" detailed="<<stats.tested<<endl;
    }
}
