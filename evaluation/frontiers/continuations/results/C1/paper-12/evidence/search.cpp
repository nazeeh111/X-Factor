// Exhaustive integer check for the 9-cube. See README.md for the reduction.
// Compile with a 64-bit GCC or Clang and -std=c++17 -O3.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <vector>

namespace {
using std::array;
using std::cout;
using std::min;
using std::max;
using U = uint64_t;
using W = __uint128_t;
int size(U x) { return __builtin_popcountll(x); }
int size(W x) { return size(U(x)) + size(U(x >> 64)); }
int first(U x) { return __builtin_ctzll(x); } // only on nonempty sets
int first(W x) { return U(x) ? first(U(x)) : 64 + first(U(x >> 64)); }
void require(bool p, const char* mess) { if (!p) throw std::runtime_error(mess); }
U adj[7][64];
W full_adj[128];
U low[6];
W wide_low[7];

int edges(U a, int i) { return size(a & (a >> (1 << i)) & low[i]); }
int edges(W a, int i) { return size(a & (a >> (1 << i)) & wide_low[i]); }

void init() {
    for (int x=0; x<128; ++x) for (int i=0; i<7; ++i) {
        int y=x^(1<<i);
        full_adj[x] |= W(1)<<y;
        if (x<y) wide_low[i] |= W(1)<<x;
        for (int n=i+1; n<=6; ++n)
            if (x<(1<<n)) adj[n][x] |= U(1)<<y;
    }
    for (int i=0; i<6; ++i) low[i]=U(wide_low[i]);
}

// Delete paths starting from their ends. Any remaining component is a cycle.
template<class T> bool forest(T a, const T* nb, T& inner) {
    T ends=0;
    inner=0;
    for (T z=a; z; z&=z-1) {
        int d=size(nb[first(z)] & a);
        if (d>2) return false;
        if (d==2) inner |= z & -z;
        if (d==1) ends |= z & -z;
    }
    T rest=ends|inner;
    while (ends) {
        T x=ends & -ends;
        while (x) {
            rest ^= x;
            ends &= ~x;
            x=nb[first(x)] & rest;
        }
    }
    return rest==0;
}

// A normal form using coordinate permutations and translations only.
// Ties may be permuted. Gray-code translations flip coordinate ctz(step).
template<class T, int n> T normal(T a) {
    array<std::pair<int,int>,n> p;
    for (int i=0; i<n; ++i) p[i]={edges(a,i),i};
    std::sort(p.begin(),p.end());
    T best=~T(0);
    while (true) {
        T b=0;
        for (T z=a; z; z&=z-1) {
            int x=first(z), y=0;
            for (int i=0; i<n; ++i) y |= ((x>>p[i].second)&1)<<i;
            b |= T(1)<<y;
        }
        best=min(best,b);
        for (int j=1; j<(1<<n); ++j) {
            int i=first(U(j)), h=1<<i;
            T m=T(wide_low[i]);
            b=((b&m)<<h)|((b>>h)&m);
            best=min(best,b);
        }
        int i=0;
        while (i<n) {
            int k=i+1;
            while (k<n && p[k].first==p[i].first) ++k;
            if (std::next_permutation(p.begin()+i,p.begin()+k)) break;
            i=k;
        }
        if (i==n) return best;
    }
}

struct Small { uint32_t s,inner; };
std::vector<Small> four[9], five[17];
std::set<U> six[33];
int max6[33];

// On a 3- or 4-cube let P,Q be disjoint induced linear forests.
// Check e(Q) <= 2 e(P) + 2 (half - |P|), including negative deficits.
void tiny(int n) {
    int v=1<<n, m=1<<v;
    std::vector<int> f(m,-1);
    for (int a=0; a<m; ++a) {
        U inner=0;
        if (!forest(U(a),adj[n],inner)) continue;
        int e=0;
        for (int i=0; i<n; ++i) e+=edges(U(a),i);
        f[a]=e;
        if (n==4) {
            require(size(U(a))<=8,"Q4 vertex cap");
            four[size(U(a))].push_back({uint32_t(a),uint32_t(inner)});
        }
    }
    auto g=f;
    for (int j=1;j<m;j<<=1)
        for (int a=0;a<m;++a) g[a]=max(g[a],g[a&~j]);
    for (int a=0;a<m;++a) if (f[a]>=0)
        require(g[m-1-a]<=2*f[a]+v-2*size(U(a)),"small complement cut");
}

// Join all pairs of 4-faces. At the next join reduce only the denser side,
// since a common symmetry must also be applied to the opposite side.
void catalog() {
    tiny(3);
    tiny(4);
    std::set<U> reps[17];
    for (int v=13;v<=16;++v) {
        for (int l=v-8;l<=8;++l) for (auto a:four[l]) for (auto b:four[v-l]) {
            if ((a.inner&b.s)|(b.inner&a.s)) continue;
            U s=a.s|(U(b.s)<<16), inner;
            if (!forest(s,adj[5],inner)) continue;
            five[v].push_back({uint32_t(s),uint32_t(inner)});
            if (v>=15) reps[v].insert(normal<U,5>(s));
        }
        cout<<"Q5  v="<<v<<"  labelled="<<five[v].size()<<"\n";
    }
    for (int v=29;v<=32;++v) {
        int hits=0;
        for (int l=(v+1)/2;l<=16;++l) for (U a:reps[l]) {
            U inside=0;
            require(forest(a,adj[5],inside),"Q5 representative");
            for (auto b:five[v-l]) {
                if ((inside&b.s)|(a&b.inner)) continue;
                U s=a|(U(b.s)<<32), inner;
                if (!forest(s,adj[6],inner)) continue;
                ++hits;
                six[v].insert(normal<U,6>(s));
            }
        }
        for (U s:six[v]) {
            int e=0;
            for (int i=0;i<6;++i) e+=edges(s,i);
            max6[v]=max(max6[v],e);
        }
        cout<<"Q6  v="<<v<<"  joins="<<hits<<"  orbits="<<six[v].size()
            <<"  max edges="<<max6[v]<<std::endl;
    }
    for (int v=1;v<29;++v) max6[v]=v-1;
}

// Upper bound on t, the minimum direction count in the parent.
// counts[] is the sorted vector in a half of deficit h.
template<size_t n> int split_cap(const array<int,n>& counts, int h, int cap) {
    int sum=0;
    for (int i=0;i<int(n);++i) {
        sum+=counts[i];
        if (i>0) cap=min(cap,(2*sum+(i+1)*h)/i);
        if (i==2||i==3) cap=min(cap,(3*sum+2*h)/i);
    }
    return cap;
}

constexpr int target=101; // edges sought in Q8 with =114 vertices, <=2 isolates
constexpr int gap=14;     // at most 128-114
std::set<W> candidates[8];
U masks[8], checked[8];

// B has 50+d vertices, and A has at least as many edges in a tie.
int edge_limit(int d,int t) {
    return d==7 ? 48 : 50+d-max(1,(t+1)/2);
}
int upper_width(array<int,7> freq, int e, int d) {
    std::sort(freq.begin(),freq.end());
    int t=split_cap(freq,d,(e+edge_limit(d,0))/7);
    while (7*t>e+edge_limit(d,t)) --t;
    return t;
}
bool potential(int d, int e, int t) {
    int b=edge_limit(d,t);
    if (d==7) b=min(b,e);
    return 7*t<=e+b && e+t+b>=target;
}

// Search an opposite 6-face R for each possible denser L of A.
// j=L & R is the crossing set, u=|j| is the least direction count in A.
struct Seven {
    U L;
    int h, d, u, max_u, eL, eMin;
    array<int,6> a;
    U const* nb=adj[6];

    void finish(U R) {
        array<int,7> counts;
        int e=u;
        for (int i=0;i<6;++i) {
            counts[i]=a[i]+edges(R,i);
            if (counts[i]<u) return;
            e+=counts[i];
        }
        if (e<eMin) return;
        counts[6]=u;
        int t=upper_width(counts,e,d); if(d==7)t=min(t,2*e/7);
        if (e<=48 && (2*d>gap || !potential(d,e,t))) return;
        W S=L|(W(R)<<64), inner;
        if (!forest(S,full_adj,inner)) return;
        int iso=0;
        for(W z=S;z;z&=z-1) iso+=!(full_adj[first(z)]&S);
        if(e<=48 && iso>t+2) return;
        require(e<=48,"Q7 dense edge cap");
        ++masks[d];
        candidates[d].insert(normal<W,7>(S));
    }

    // R is still too large by k. Only elements of del can be removed.
    void thin(U R,U del,int k) {
        if (size(del)<k) return;
        if (!k) { finish(R); return; }
        int e=u+eL;
        for (int i=0;i<6;++i) {
            int c=edges(R,i);
            if (a[i]+c<u) return;
            e+=c;
        }
        if (e<eMin) return;
        for (U z=R;z;z&=z-1) {
            U ns=nb[first(z)] & R;
            if (size(ns)<3) continue;
            U bad=z&-z;
            for (int i=0;i<3;++i) { bad|=ns&-ns; ns&=ns-1; }
            // A three-leaf star has to lose a vertex. Branch on the first loss.
            for (U y=bad&del;y;y&=y-1) {
                U x=y&-y;
                del^=x;
                thin(R^x,del,k-1);
            }
            return;
        }
        // No branch is forced. Enumerate all remaining deletions in order.
        while (size(del)>=k) {
            U x=del&-del;
            del^=x;
            if (e-size(nb[first(x)]&R)>=eMin) thin(R^x,del,k-1);
        }
    }

    // At a crossing R can retain at most one internal neighbor.
    void contacts(U j,U pending,U holes,U keep) {
        if (size(holes)>d+u) return;
        if (!pending) {
            thin((~L^holes)|j,~(L|holes|keep),d+u-size(holes));
            return;
        }
        U rest=pending&(pending-1);
        U ns=nb[first(pending)] & ~(L|holes);
        if (ns&keep) {
            if (size(ns&keep)==1) contacts(j,rest,holes|(ns&~keep),keep);
            return;
        }
        contacts(j,rest,holes|ns,keep);
        for (U y=ns;y;y&=y-1) {
            U x=y&-y;
            contacts(j,rest,holes|(ns^x),keep|x);
        }
    }

    void choose(U j,U pool,U neighbors) {
        int m=size(j);
        if (size(neighbors)>d+max_u+m) return;
        if (eL+m+max6[32-d+h]>=eMin && size(neighbors)<=d+2*m) {
            u=m;
            contacts(j,j,0,0);
        }
        if (m>=max_u) return;
        while (pool) {
            U x=pool&-pool, ns=nb[first(x)];
            pool^=x;
            choose(j|x,pool&~ns,neighbors|(ns&~L));
        }
    }

    void run(U s,int deficit) {
        L=s;
        h=32-size(L);
        d=deficit;
        eL=0;
        for (int i=0;i<6;++i) { a[i]=edges(L,i); eL+=a[i]; }
        require(std::is_sorted(a.begin(),a.end()),"coordinate order");
        max_u=split_cap(a,h,(eL+max6[32-d+h])/6);
        // Need all e>=49 cases to prove the Q7 cap. Below 49, only cases
        // that could meet the Q8 target for some t are needed.
        eMin=49;
        if (2*d<=gap)
            for (int e=0;e<49;++e) for (int t=0;t<=e;++t)
                if (potential(d,e,t)) eMin=min(eMin,e);
        U inner;
        require(forest(L,nb,inner),"Q6 representative");
        if (eL+max_u+max6[32-d+h]>=eMin) choose(0,L^inner,0);
    }
};

void phase1() {
    init();
    catalog();
    Seven check;
    for (int d=0; d<=7; ++d) {
        for (int v=32; 2*(32-v)<=d; --v)
            for (auto L:six[v]) check.run(L,d);
        cout<<"Q7  v="<<64-d<<"  candidates="<<masks[d]
            <<"  orbits="<<candidates[d].size()<<std::endl;
    }
}
// X is an induced linear forest in Q8. A is its denser 7-face in a
// least-used split. Test necessary conditions for the opposite face B.
struct Eight {
    W A, ends, isolated;
    int d,t,e,needed;
    array<int,7> counts;
    U branches=0, leaves=0, tests=0;

    W J,N;
    bool firstlive=true;
    bool feasible(W g,int k) {
        int eligible=0;
        W touched=0;
        for (W z=N;z;z&=z-1) {
            W nb=full_adj[first(z)];
            if(size(nb&(J|g))>2)continue;
            bool good=true;
            for(W y=nb&g;y;y&=y-1)
                if(size(full_adj[first(y)]&g)==2) good=false;
            if(good){ ++eligible; touched|=nb&J; }
        }
        return min(eligible,size(touched))>=k;
    }
    // The free part of B is a subset of U with <=budget omissions.
    // Is there a degree-at-most-two subset with enough edges?
    bool residual(W s,W del,int budget) {
        if (budget<0) return false;
        int twice=0, worst=2;
        W star=0;
        for (W z=s;z;z&=z-1) {
            W ns=full_adj[first(z)] & s;
            int k=size(ns);
            twice+=min(2,k);
            if (k>worst) {
                worst=k;
                star=z&-z;
                for (int i=0;i<3;++i) { star|=ns&-ns; ns&=ns-1; }
            }
        }
        if (twice/2+2*t<needed) return false;
        if (!star) {
            int k=t-budget;
            if(firstlive) {
                cout<<"old degree survivor A "<<U(A)<<" "<<U(A>>64)<<" t "<<t<<" J "<<U(J)<<" "<<U(J>>64)<<" G "<<U(s)<<" "<<U(s>>64)<<" k "<<k<<" feasible "<<feasible(s,k)<<std::endl;
                firstlive=false;
            }
            if(k>=0 && twice/2+2*k>=needed && feasible(s,k)) return true;
            if(!budget)return false;
            star=del;
        }
        if(!budget)return false;
        for (W z=star&del;z;z&=z-1) {
            W x=z&-z;
            del^=x;
            if (residual(s^x,del,budget-1)) return true;
        }
        return false;
    }

    // An upper bound even when only part of the crossing set is fixed.
    bool enough(W free) const {
        int need=0,twice=0;
        for (int i=0;i<7;++i) need+=max(0,t-counts[i]-edges(free,i));
        if (need>2*t) return false;
        for (W z=free;z;z&=z-1) twice+=min(2,size(full_adj[first(z)]&free));
        return twice/2+2*t>=needed;
    }

    // j is a partial crossing set, n its outside neighborhood.
    bool crossings(W j,W n,W pool) {
        ++branches;
        int room=gap+t+size(j)-size(n), left=t-size(j);
        if (room<0 || size(pool)<left) return false;
        W free=~(A|n);
        if (left==0) {
            ++leaves;
            if (!enough(free)) return false;
            ++tests;
            J=j; N=n; return residual(free,free,room);
        }
        if(size(j)>=4 && (left==1 || size(j)%3==1)) {
            int m=size(j),p=0;
            W once=0,multi=0;
            for(W z=j;z;z&=z-1){
                W ns=full_adj[first(z)]&n;
                multi|=once&ns;
                once|=ns;
            }
            for(W z=j;z;z&=z-1) p+=bool(full_adj[first(z)]&n&~multi);
            int loss=(m-p+1)/2;
            room-=loss;
            int cap=t+m-2*loss;
            int twice=0;
            if(room<0)return false;
            for(W z=free;z;z&=z-1)twice+=min(2,size(full_adj[first(z)]&free));
            if(twice/2+cap<needed)return false;
        }
        // Each proposed addition must pass the same neighborhood test.
        if (left>=3) for (W z=pool;z;z&=z-1)
            if (size(full_adj[first(z)]&free)>room+1) pool^=z&-z;
        while (size(pool)>=left) {
            W x=pool&-pool, ns=full_adj[first(x)];
            pool^=x;
            if (crossings(j|x,n|(ns&~A),pool&~ns)) return true;
        }
        return false;
    }

    // All but at most two isolates in A must cross, as X has <=2 isolates.
    bool omissions(W j,W may_omit,int budget) {
        if (size(j)<=t) {
            W n=0;
            for (W z=j;z;z&=z-1) n|=full_adj[first(z)]&~A;
            if (crossings(j,n,ends)) return true;
        }
        if (!budget) return false;
        while (may_omit) {
            W x=may_omit&-may_omit;
            may_omit^=x;
            if (omissions(j^x,may_omit,budget-1)) return true;
        }
        return false;
    }

    void run(W s) {
        A=s;
        d=64-size(A);
        e=0; ends=isolated=0;
        for (int i=0;i<7;++i) { counts[i]=edges(A,i);e+=counts[i]; }
        for (W z=A;z;z&=z-1) {
            int k=size(full_adj[first(z)]&A);
            if (k==0) isolated|=z&-z;
            if (k==1) ends|=z&-z;
        }
        int high=upper_width(counts,e,d);
        for (t=max(0,size(isolated)-2);t<=high;++t) if (potential(d,e,t)) {
            ++checked[d];
            needed=target-e-t;
            if (omissions(isolated,isolated,2)) {
                cout<<"Unresolved A="<<U(A)<<","<<U(A>>64)<<" t="<<t<<"\n";
                throw std::runtime_error("surviving relaxation");
            }
        }
    }
};

void phase2() {
    for(int d=0;d<=7;++d) {
        Seven check;
        for(int v=32;2*(32-v)<=d;--v)
            for(auto L:six[v])check.run(L,d);
        cout<<"catalog vA="<<64-d<<" generated="<<masks[d]<<" orbits="<<candidates[d].size()<<std::endl;
        Eight probe;
        for(auto A:candidates[d])probe.run(A);
        cout<<"excluded vA="<<64-d<<" widths="<<checked[d]<<" nodes="<<probe.branches<<" leaves="<<probe.leaves<<" residual="<<probe.tests<<std::endl;
    }
}
}
int main(){init();catalog();phase2();}
