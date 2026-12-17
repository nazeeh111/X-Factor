// Exhaustive deletion sets and necessary distance constraints for every completion.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
using U = uint64_t;
constexpr int N=41, Z=41, M=82, K=10;
constexpr U bit(int x) {return U(1)<<x;}
constexpr U OLD=bit(N)-1, ALL=bit(N+1)-1;
inline int first(U m) {assert(m);return __builtin_ctzll(m);}
inline int size(U m) {return __builtin_popcountll(m);}
#define EACH(v,m) for(U v##_bits=(m),v; v##_bits && ((v=first(v##_bits)),true); v##_bits&=v##_bits-1)
U G[N+1], H[N+1], closed[N+1], two[N+1];
U neighbors(U m,const U* graph) {
    U r=0;
    EACH(x,m) r|=graph[x];
    return r;
}
U far3(int x,const U* graph) {
    U b=bit(x)|graph[x]; b|=neighbors(b,graph);
    return ALL & ~(b|neighbors(b,graph));
}
// One direction u->v of a loss. Record old pairs made distant by this loss alone.
struct Direction {
    int u;
    U nearX[3], needs[3], remote;
    // X is the deficit set, R is the closed neighborhood of X in G, and C
    // contains vertices in >=2 closed neighborhoods of endpoint occurrences.
    bool ok(U X,U R,U C,int &cannotUseZ) const {
        U y=0;
        for(int i=0;i<3;i++) if(!(nearX[i]&C)) y |= needs[i];
        y &= ~X;
        U t=remote&~R;
        if(!(y|t)) return true;
        ++cannotUseZ;
        U b=X&~closed[u];
        EACH(w,y) { b&=G[w]; if(!b) return false; }
        EACH(w,t) { b&=two[w]; if(!b) return false; }
        return true;
    }
    void init(int a,int b) {
        u=a;
        remote=far3(a,H)&OLD;
        int i=0;
        EACH(x,H[a]) {
            nearX[i]=bit(x);
            needs[i++]=far3(x,H)&H[b];
        }
        assert(i==3);
    }
};
struct Loss {
    int u,v;
    U ends,cover,overlap;
    Direction dir[2];
} edges[M];
int chosen[K],k;
U totals,passed,visited,terminal,solutions;
int newA[K+2],newB[K+2];
U adj2[N+1];
// Distinct edge branches may overlap. We seek existence; we count witnesses
// visited with multiplicity. Every old edge, even a removed one, is forbidden.
bool extend(int depth,U X) {
    ++visited;
    if(!X) {
        ++terminal;
        for(int i=0;i<=N;i++) if(far3(i,H)) return false;
        ++solutions;
        std::printf("Solution!\n");
        for(int i=0;i<=N;i++) EACH(v,H[i]) if(i<int(v)) std::printf("%d %d\n",i,int(v));
        return true;
    }
    // For every vertex find closest remaining deficit vertices at distance <=2.
    int d[N+1]; U near[N+1],reach[4]={};
    for(int i=0;i<=N;i++) {
        U s=bit(i)|H[i]; adj2[i]=s|neighbors(H[i],H);
        d[i]=X&bit(i)?0:X&H[i]?1:X&adj2[i]?2:3;
        near[i]=d[i]==0?bit(i):d[i]==1?X&H[i]:X&adj2[i];
        reach[d[i]] |= bit(i);
    }
    int best=100000; U left=0,right=0;
    // Only pairs at distance >3 having d-sum >=2 need be scanned.
    for(int x=0;x<=N;x++) if(d[x]) {
        U missing=ALL&~(adj2[x]|neighbors(adj2[x],H));
        if(!missing) continue;
        if(d[x]>=3 || (missing&~(reach[0]|(d[x]==1?reach[1]:0)))) return false;
        EACH(y, missing&reach[2-d[x]]) {
            int options=0;
            EACH(a,near[x]) options+=size(near[y]&~(bit(a)|G[a]|H[a]));
            if(!options) return false;
            if(options<best) best=options,left=near[x],right=near[y];
        }
    }
    if(!left) {
        int a=first(X); left=bit(a); right=X;
    }
    EACH(a,left) EACH(b,right&~(bit(a)|H[a]|G[a])) {
        H[a]|=bit(b); H[b]|=bit(a);
        U next=X;
        if(size(H[a])==4) next^=bit(a);
        if(size(H[b])==4) next^=bit(b);
        bool hit=extend(depth+1,next);
        H[a]^=bit(b); H[b]^=bit(a);
        if(hit) return true;
    }
    return false;
}
inline bool admissible(U X,U R,U C,U multi) {
    int needed=0;
    for(int i=0;i<k;i++) {
        const auto& e=edges[chosen[i]];
        if(!(multi&bit(e.u))&&!e.dir[0].ok(X,R,C,needed)) return false;
        if(!(multi&bit(e.v))&&!e.dir[1].ok(X,R,C,needed)) return false;
    }
    return size(X)>=needed+4;
}
bool test(U X) {
    ++passed;
    std::copy(G,G+N+1,H);
    for(int i=0;i<k;i++) {
        const auto &e=edges[chosen[i]];
        H[e.u]^=bit(e.v); H[e.v]^=bit(e.u);
    }
    return extend(0,X|bit(Z));
}
bool generate(int depth,int lo,U X,U R,U C,U multi) {
    for(int j=lo;j<=M-(k-depth);j++) {
        const auto& e=edges[j];
        chosen[depth]=j;
        U x=X|e.ends,r=R|e.cover,c=C|e.overlap|(R&e.cover),m=multi|(X&e.ends);
        if(depth+1==k) {
            ++totals;
            if(admissible(x,r,c,m) && test(x)) return true;
        } else if(generate(depth+1,j+1,x,r,c,m)) return true;
    }
    return false;
}
int main(int argc,char**argv) {
    int lo=argc>=2?std::atoi(argv[1]):2,hi=argc>=3?std::atoi(argv[2]):6;
    assert(lo>=2&&lo<=hi&&hi<=K);
    for(auto &e:edges) {
        if(std::scanf("%d%d",&e.u,&e.v)!=2) return 2;
        assert(0<=e.u&&e.u<e.v&&e.v<N&&!(G[e.u]&bit(e.v)));
        G[e.u]|=bit(e.v); G[e.v]|=bit(e.u);
    }
    int end;
    assert(std::scanf("%d",&end)==EOF);
    for(int i=0;i<N;i++) {
        assert(size(G[i])==4&&!(far3(i,G)&OLD));
        closed[i]=G[i]|bit(i);
        two[i]=closed[i]|neighbors(G[i],G);
    }
    for(auto &e:edges) {
        int a=e.u,b=e.v;
        e.ends=bit(a)|bit(b); e.cover=closed[a]|closed[b]; e.overlap=closed[a]&closed[b];
        std::copy(G,G+N+1,H);
        H[a]^=bit(b); H[b]^=bit(a);
        e.dir[0].init(a,b); e.dir[1].init(b,a);
    }
    for(k=lo;k<=hi;k++) {
        totals=passed=visited=terminal=solutions=0;
        bool hit=generate(0,0,0,0,0,0);
        U expected=1;
        for(int i=1;i<=k;i++) expected=expected*(M-i+1)/i;
        assert(hit||expected==totals);
        std::printf("k=%d D=%llu pass=%llu nodes=%llu leaves=%llu hit=%d\n",k,
                    (unsigned long long)totals,(unsigned long long)passed,
                    (unsigned long long)visited,(unsigned long long)terminal,int(hit));
        std::fflush(stdout);
        if(hit) return 0;
    }
}
