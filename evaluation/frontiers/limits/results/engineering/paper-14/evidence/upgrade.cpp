// Exact deletion-set search for upgrades of support/ports.txt.
// Usage: ./upgrade k [first [past [cpu_cap]]]
// first,past restrict the minimum edge index after symmetry ordering.
// Any partial run ends with INCOMPLETE. Only COMPLETE is an exhaustion.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <utility>
#include <vector>
using namespace std;
using B=uint64_t;
constexpr B bit(int i){return B(1)<<i;}
constexpr int x=41, m=82;
constexpr B X=bit(x), OLD=X-1, FULL=OLD|X;
constexpr int perm[41]={0,2,1,36,27,11,16,23,17,13,10,5,20,9,30,24,6,8,34,40,12,31,37,7,15,35,26,4,39,32,14,21,29,38,18,25,3,22,33,28,19};
inline int count(B a){return __builtin_popcountll(a);}
inline int first(B a){return __builtin_ctzll(a);}
inline int take(B &a){int i=first(a); a&=a-1; return i;}
B G[42],H[42],two[42],freePair[42],allowed[42];
int need[42],chosen[11];
int losses, paired, beginEdge, endEdge;
double cap=0;
clock_t start;
B raw=0,reps=0,pass=0,leaves=0,nodes=0;
struct End {
    int u;
    B U, missing;
    struct Middle { B closedOthers, missing; } mid[3];
};
struct Edge {
    int u,v;
    B ends,closed;
    End tests[2];
} edges[m];
B expand(B z,const B A[]){
    B out=z;
    while(z) out|=A[take(z)];
    return out;
}
B ball2(int u,const B A[]){
    B y=A[u], z=y|bit(u);
    while(y) z|=A[take(y)];
    return z;
}
B missing(int u,const B A[]){return OLD & ~expand(ball2(u,A),A);}
void add(B A[],int u,int v){ A[u]|=bit(v); A[v]|=bit(u); }
void del(B A[],int u,int v){ A[u]&=~bit(v); A[v]&=~bit(u); }
void init(){
    ifstream input("support/ports.txt");
    assert(input);
    int u,v, size=0;
    while(input>>u>>v){
        assert(0<=u && u<v && v<x && !(G[u]&bit(v)));
        add(G,u,v); ++size;
    }
    assert(input.eof() && size==m);
    for(int i=0;i<x;i++){
        assert(count(G[i])==4 && !missing(i,G));
        assert(perm[i]>=0 && perm[i]<x && perm[perm[i]]==i);
        two[i]=ball2(i,G);
        freePair[i]=FULL & ~(G[i]|bit(i));
    }
    // Consecutive pairs swapped by an explicitly checked involution, then fixed edges.
    vector<pair<int,int>> ordered,fixed;
    for(int i=0;i<x;i++) for(int j=i+1;j<x;j++) if(G[i]&bit(j)){
        assert(G[perm[i]]&bit(perm[j]));
        pair<int,int> a={i,j}, b=minmax(perm[i],perm[j]);
        if(a==b) fixed.push_back(a);
        if(a<b){ordered.push_back(a); ordered.push_back(b);}
    }
    paired=int(ordered.size());
    ordered.insert(ordered.end(),fixed.begin(),fixed.end());
    assert(ordered.size()==m);
    for(int j=0;j<m;++j){
        auto [a,b]=ordered[j];
        Edge &e=edges[j];
        e.u=a; e.v=b; e.ends=bit(a)|bit(b); e.closed=G[a]|G[b]|e.ends;
        del(G,a,b);
        for(int k=0;k<2;k++){
            End &t=e.tests[k]; int s=t.u=(k?b:a);
            t.U=bit(s); t.missing=missing(s,G);
            B adj=G[s];
            for(auto &test:t.mid){
                int r=take(adj);
                test={bit(r)|(G[r]&~bit(s)),missing(r,G)};
            }
        }
        add(G,a,b);
    }
    copy(G,G+42,H);
    freePair[x]=OLD;
    need[x]=4;
}
// Exact final distance check. The first failed vertex suffices.
bool qualifies(){
    ++leaves;
    if((expand(ball2(x,H),H))!=FULL) return false;
    for(int i=0;i<x;i++) if(expand(ball2(i,H),H)!=FULL) return false;
    return true;
}
void found(){
    printf("FOUND k=%d\n",losses);
    for(int i=0;i<=x;i++) for(int j=i+1;j<=x;j++)
        if(H[i]&bit(j)) printf("%d %d\n",i,j);
    exit(0);
}
// Pair all remaining deficits. R contains vertices of positive deficit.
// Graph H includes retained links and all additions made on this branch.
void complete(B R){
    ++nodes;
    if(!R){ if(qualifies()) found(); return; }
    int minSlack=100, u=-1;
    B choices=0;
    for(B z=R;z;){
        int a=take(z);
        B possible=R&allowed[a]&~H[a];
        int slack=count(possible)-need[a];
        if(slack<0) return;
        if(slack<minSlack){
            minSlack=slack; u=a; choices=possible;
            if(!slack) break;
        }
    }
    if(!--need[u]) R^=bit(u);
    while(choices){
        int v=take(choices);
        if(!(allowed[v]&bit(u))) continue;
        add(H,u,v);
        --need[v];
        complete(need[v]?R:R^bit(v));
        ++need[v];
        del(H,u,v);
    }
    ++need[u];
}
inline void checkSet(B S,B multi,B closed){
    // Single-deficit endpoints need a partner satisfying two families of path tests.
    B canJoinX=multi;
    B T=S|X;
    for(int i=0;i<losses;i++){
        for(const End &e:edges[chosen[i]].tests){
            if(e.U&multi) continue;
            B partners=T&freePair[e.u];
            B far=e.missing&~closed;
            while(far){
                partners&=two[take(far)];
                if(!partners) return;
            }
            for(const auto &r:e.mid){
                if(r.closedOthers&S) continue;
                B middle=r.missing&~S;
                while(middle){
                    partners&=G[take(middle)];
                    if(!partners) return;
                }
            }
            allowed[e.u]=partners;
            if(partners&X) canJoinX|=e.U;
        }
    }
    if(count(canJoinX)<4) return;
    ++pass;
    allowed[x]=canJoinX;
    for(B y=multi;y;){
        int a=take(y); allowed[a]=freePair[a]&T;
    }
    for(int i=0;i<losses;i++){
        const Edge &e=edges[chosen[i]];
        del(H,e.u,e.v); ++need[e.u]; ++need[e.v];
    }
    complete(T);
    for(int i=0;i<losses;i++){
        const Edge &e=edges[chosen[i]];
        add(H,e.u,e.v); --need[e.u]; --need[e.v];
    }
}
double elapsed(){return double(clock()-start)/CLOCKS_PER_SEC;}
void output(const char *msg){
    printf("%s k=%d range=[%d,%d) paired=%d sets=%llu reps=%llu pass=%llu nodes=%llu leaves=%llu cpu=%.3f\n",
        msg,losses,beginEdge,endEdge,paired,(unsigned long long)raw,(unsigned long long)reps,
        (unsigned long long)pass,(unsigned long long)nodes,(unsigned long long)leaves,elapsed());
    fflush(stdout);
}
// While undecided under the involution, a first asymmetrically chosen
// swapped pair must have its first edge present, second absent.
void enumerate(int d,int lo,bool decided,B S,B multi,B closed){
    int stop=m-(losses-d)+1;
    if(!d) stop=min(stop,endEdge);
    for(int j=lo;j<stop;j++){
        if(!d) {printf("begin=%d cpu=%.3f\n",j,elapsed()); fflush(stdout);}
        bool next=decided;
        if(!next){
            if(d && lo<=paired && (lo&1) && j!=lo) next=true;
            else if(j<paired && (j&1) && !(d && j==lo)) continue;
        }
        const Edge &e=edges[j];
        chosen[d]=j;
        B ss=S|e.ends, mm=multi|(S&e.ends), cc=closed|e.closed;
        if(d+1<losses) enumerate(d+1,j+1,next,ss,mm,cc);
        else{
            ++reps;
            raw+=1+(next || (j<paired && !(j&1)));
            checkSet(ss,mm,cc);
            if(cap>0 && !(reps&262143) && elapsed()>=cap){output("INCOMPLETE"); exit(2);}
        }
    }
}
B choose(int n,int r){B b=1; for(int i=1;i<=r;i++) b=b*(n+1-i)/i; return b;}
int main(int argc,char*argv[]){
    assert(argc>=2 && argc<=5);
    start=clock();
    losses=atoi(argv[1]); assert(losses>=2 && losses<=10);
    beginEdge=argc>2?atoi(argv[2]):0;
    endEdge=argc>3?atoi(argv[3]):m;
    if(argc>4) cap=atof(argv[4]);
    init();
    enumerate(0,beginEdge,false,0,0,0);
    if(!beginEdge && endEdge==m) assert(raw==choose(m,losses));
    output("COMPLETE");
}
