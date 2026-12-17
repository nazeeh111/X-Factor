// Exact edit-distance search for the given reference. Vertex 41 is the new node.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using Mask=uint64_t;
using Count=unsigned long long;
constexpr int n=41, m=82, maxk=8;
inline Mask bit(int i) { return Mask(1)<<i; }
inline int low(Mask s) { return __builtin_ctzll(s); }
inline int pop(Mask s) { return __builtin_popcountll(s); }
constexpr Mask OLD=(Mask(1)<<n)-1;
constexpr Mask ALL=(Mask(1)<<(n+1))-1;
struct Pair { int x,y; Mask endpoints,extra; };
struct Edge { int a,b; Mask endpoints; int q; Pair crit[9]; };
Edge E[m];
Mask adj[n+1],g[n+1]; // original and current
int k,d[n],sel[maxk],limit; // d = residual old degrees
Count sets,passed,calls,completions,reach,success;
Count leafD[maxk+1];
inline Mask neighbors(Mask s, const Mask *graph) {
    Mask r=0;
    for (;s;s&=s-1) r |= graph[low(s)];
    return r;
}
inline Mask ball3(int u,const Mask *graph) {
    Mask b=bit(u)|graph[u];
    b |= neighbors(graph[u],graph);
    return b|neighbors(b,graph);
}
void read_graph() {
    ifstream file("support/ports.txt");
    int count=0, x,y;
    while(file>>x>>y) {
        assert(0<=x && x<n && 0<=y && y<n && x!=y && count<m && !(adj[x]&bit(y)));
        adj[x]|=bit(y); adj[y]|=bit(x);
        Edge &e=E[count++]; e.a=x; e.b=y; e.endpoints=bit(x)|bit(y);
    }
    assert(file.eof() && count==m);
    int hist[4]={};
    for(int i=0;i<n;i++){
        assert(pop(adj[i])==4 && ball3(i,adj)==OLD);
        g[i]=adj[i];
        int b=pop(bit(i)|adj[i]|neighbors(adj[i],adj));
        hist[1]+=4; hist[2]+=b-5; hist[3]+=n-b;
    }
    int counts[10]={};
    for(Edge &e:E) {
        int a=e.a,b=e.b;
        g[a]^=bit(b);g[b]^=bit(a);
        for(Mask s=g[a];s;s&=s-1) {
            x=low(s);
            for(Mask t=g[b]&~ball3(x,g);t;t&=t-1) {
                y=low(t);
                e.crit[e.q++]={x,y,bit(x)|bit(y),(adj[x]|adj[y])&~e.endpoints};
            }
        }
        g[a]^=bit(b);g[b]^=bit(a);
        counts[e.q]++;
    }
    printf("reference distances 1 2 3: %d %d %d\ncritical pairs per deleted edge:",hist[1]/2,hist[2]/2,hist[3]/2);
    for(int i=0;i<=9;i++) if(counts[i])printf(" %d:%d",i,counts[i]);
    puts("");
    stable_sort(E,E+m,[](const Edge& e,const Edge& f){return e.q>f.q;});
}
inline void add(int a,int b) {
    g[a]|=bit(b);g[b]|=bit(a); --d[a];--d[b];
}
inline void remove_new(int a,int b) {
    g[a]^=bit(b);g[b]^=bit(a); ++d[a];++d[b];
}
// Use exactly r old-old additions; order by lesser endpoint, ties allowed.
void complete(Mask avail,int r,int begin) {
    if(!r) {
        ++completions;
        if(pop(avail)!=4) return;
        Mask f=neighbors(avail,g);
        if((avail|f|neighbors(f,g))!=OLD) return;
        ++reach;
        g[n]=avail;
        for(Mask s=avail;s;s&=s-1)g[low(s)]|=bit(n);
        int i=0;
        while(i<n && ball3(i,g)==ALL)++i;
        if(i==n){
            ++success;
            printf("FOUND size 42 losing %d\n",k);
            for(int u=0;u<=n;u++)for(int v=0;v<u;v++)if(g[u]&bit(v))printf("%d %d\n",v,u);
            fflush(stdout);
        }
        for(Mask s=avail;s;s&=s-1)g[low(s)]^=bit(n);
        g[n]=0;
        return;
    }
    for(Mask s=avail & (OLD<<begin);s;s&=s-1){
        int a=low(s);
        for(Mask t=s & ~bit(a) & ~(g[a]|adj[a]);t;t&=t-1){
            int b=low(t);
            add(a,b);
            Mask rest=avail;
            if(!d[a])rest^=bit(a);
            if(!d[b])rest^=bit(b);
            complete(rest,r-1,a);
            remove_new(a,b);
        }
    }
}
// Select an unsatisfied critical pair with few viable repairs.
void repair(Mask touched, Mask avail,int r) {
    ++calls;
    int best=100;
    Mask P=0,Q=0;
    for(int j=0;j<k;j++) {
        const Edge &e=E[sel[j]];
        for(int i=0;i<e.q;i++){
            const Pair &p=e.crit[i];
            if(p.endpoints&touched)continue;
            Mask nx=adj[p.x]&touched,ny=adj[p.y]&touched;
            if(neighbors(nx,g)&ny)continue;
            if(!r)return;
            nx &= avail; ny &= avail;
            if(!nx||!ny)return;
            int cost=pop(nx)*pop(ny);
            if(cost<=1 && (adj[low(nx)]&ny))return;
            if(cost<best){best=cost;P=nx;Q=ny;}
        }
    }
    if(!P){
        ++leafD[r]; complete(avail,r,0);return;
    }
    for(;P;P&=P-1){
        int a=low(P);
        for(Mask t=Q&~adj[a];t;t&=t-1){
            int b=low(t);
            add(a,b);
            Mask rest=avail;
            if(!d[a])rest^=bit(a);
            if(!d[b])rest^=bit(b);
            repair(touched,rest,r-1);
            remove_new(a,b);
        }
    }
}
inline void process_set(Mask touched) {
    ++sets;
    for(int j=0;j<k;j++){
        const Edge &e=E[sel[j]];
        for(int i=0;i<e.q;i++){
            const Pair &p=e.crit[i];
            if(!(touched&(p.endpoints|p.extra)))return;
        }
    }
    ++passed;
    for(int j=0;j<k;j++){
        const Edge &e=E[sel[j]];
        ++d[e.a]; ++d[e.b]; g[e.a]^=bit(e.b);g[e.b]^=bit(e.a);
    }
    repair(touched,touched,k-2);
    for(int j=0;j<k;j++){
        const Edge &e=E[sel[j]];
        --d[e.a]; --d[e.b];g[e.a]^=bit(e.b);g[e.b]^=bit(e.a);
    }
}
void choose(int depth,int first,Mask touched){
    for(int i=first;i<=m-k+depth;i++){
        sel[depth]=i;
        Mask more=touched|E[i].endpoints;
        if(depth+1==k) process_set(more);
        else choose(depth+1,i+1,more);
        if(limit && sets>=Count(limit))return;
    }
}
Count binom(int a,int b){Count z=1;for(int t=1;t<=b;t++)z=z*(a+1-t)/t;return z;}
int main(int argc,char** argv) {
    read_graph();
    int from=(argc>1?atoi(argv[1]):2),to=(argc>2?atoi(argv[2]):6);
    limit=(argc>3?atoi(argv[3]):0);
    assert(from>=2 && from<=to && to<=maxk && limit>=0);
    for(k=from;k<=to;k++) {
        sets=passed=calls=completions=reach=success=0;
        fill(leafD,leafD+maxk+1,0);
        choose(0,0,0);
        assert(sets==binom(m,k) || (limit && sets==Count(limit)));
        printf("k=%d sets=%llu/%llu pass=%llu calls=%llu leaf[0..%d]=",k,sets,binom(m,k),passed,calls,k-2);
        for(int i=0;i<=k-2;i++)printf("%llu,",leafD[i]);
        printf(" checks=%llu reach=%llu solutions=%llu\n",completions,reach,success);
        fflush(stdout);
    }
}
