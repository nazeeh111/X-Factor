// Exhaust deletions, filter impossible extensions, complete surviving stubs.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <utility>
#include <vector>
using namespace std;
using M=uint64_t;
using Pair=pair<int,int>;
constexpr M bit(int x){return M(1)<<x;}
const int X=41;
const M old=bit(X)-1, all=bit(X+1)-1;
int pop(M x){return __builtin_popcountll(x);}
int low(M x){return __builtin_ctzll(x);}
int take(M& x){int a=low(x);x&=x-1;return a;}
M G[42],H[42],dist2[42],near[42];
M expand(M m, M *graph){
    M out=m;
    while(m)out |= graph[take(m)];
    return out;
}
M ball(int u,int n,M *graph){
    M b=bit(u);while(n--)b=expand(b,graph);return b;
}

const int pi[41]={0,2,1,36,27,11,16,23,17,13,10,5,20,9,30,24,6,8,34,40,12,31,37,7,15,35,26,4,39,32,14,21,29,38,18,25,3,22,33,28,19};
struct Direction {
    int u,v;
    M mask[3], opp[3], far;
    M target[3];
    void init(int a,int b){
        u=a;v=b;
        M y=G[v]^bit(u);
        H[u]^=bit(v);H[v]^=bit(u);
        far=old & ~ball(u,3,H);
        M x=H[u];
        for(int i=0;i<3;i++){
            int r=take(x);
            mask[i]=near[r]^bit(u);
            opp[i]=H[v] & ~ball(r,3,H);
            target[i]=G[take(y)];
        }
        H[u]^=bit(v);H[v]^=bit(u);
    }
};
struct Cut {
    Direction d[2];
    M ends,covered;
    void init(int u,int v){
        d[0].init(u,v);d[1].init(v,u);
        ends=bit(u)|bit(v);
        covered=near[u]|near[v];
    }
} edges[82];
int paired=0;
void prepare(){
    int u,v;
    vector<Pair> first,fixed;
    while(scanf("%d%d",&u,&v)==2){
        assert(0<=u && u<v && v<X && !(G[u]&bit(v)));
        G[u]|=bit(v);G[v]|=bit(u);
        Pair a{u,v},b=minmax(pi[u],pi[v]);
        if(a==b)fixed.push_back(a);
        if(a<b)first.push_back(a);
    }
    for(int i=0;i<X;i++){
        assert(pi[pi[i]]==i && pop(G[i])==4 && ball(i,3,G)==old);
        M n=G[i];
        while(n)assert(G[pi[i]]&bit(pi[take(n)]));
        H[i]=G[i];near[i]=G[i]|bit(i);dist2[i]=ball(i,2,G);
    }
    assert(2*first.size()+fixed.size()==82);
    for(auto e:first){
        edges[paired++].init(e.first,e.second);
        edges[paired++].init(pi[e.first],pi[e.second]);
    }
    int z=paired;
    for(auto e:fixed)edges[z++].init(e.first,e.second);
}
int K,chosen[12];
M examined,weight,filter_pass,branches,leaves;
int missing[42];
void solution(){
    puts("Solution");
    for(int v=1;v<=X;v++)
        for(int u=0;u<v;u++)
            if(H[u]&bit(v))printf("%d %d\n",u,v);
    exit(1);
}
void complete(M s);
void put(int u,int v,M s){
    assert(u!=v && !(G[u]&bit(v)) && !(H[u]&bit(v)));
    H[u]|=bit(v);H[v]|=bit(u);
    if(--missing[u]==0)s^=bit(u);
    if(--missing[v]==0)s^=bit(v);
    complete(s);
    ++missing[u];++missing[v];
    H[u]^=bit(v);H[v]^=bit(u);
}
void complete(M s){
    ++branches;
    if(!s){
        ++leaves;
        for(int i=X;i>=0;i--)if(ball(i,3,H)!=all)return;
        solution();
    }
    if(missing[X]>pop(s&old))return;
    // Every missing short path between saturated vertices needs a new middle link.
    M a=all^s;
    while(a){
        int u=take(a);
        M b=a & ~ball(u,3,H);
        if(!b)continue;
        int v=low(b);
        M left=H[u]&s, right=H[v]&s;
        while(left){
            int x=take(left);
            M avail=right & ~(bit(x)|G[x]|H[x]);
            while(avail)put(x,take(avail),s);
        }
        return;
    }
    int x=low(s);
    M avail=s&~(bit(x)|G[x]|H[x]);
    while(avail)put(x,take(avail),s);
}
void extend(M s){
    ++filter_pass;
    for(int i=0;i<K;i++){
        const Direction &d=edges[chosen[i]].d[0];
        int u=d.u,v=d.v;
        H[u]^=bit(v);H[v]^=bit(u);++missing[u];++missing[v];
    }
    missing[X]=4;
    complete(s|bit(X));
    for(int i=0;i<K;i++){
        const Direction &d=edges[chosen[i]].d[0];
        int u=d.u,v=d.v;
        H[u]^=bit(v);H[v]^=bit(u);--missing[u];--missing[v];
    }
}
void test(M s,M multi,M cov,bool tied){
    ++examined;weight+=tied?1:2;
    int roots=pop(multi);
    for(int i=0;i<K;i++){
        for(auto &d:edges[chosen[i]].d){
            if(multi&bit(d.u))continue;
            M far=d.far&~cov;
            M need=(((s&d.mask[0])?0:d.opp[0]) |
                    ((s&d.mask[1])?0:d.opp[1]) |
                    ((s&d.mask[2])?0:d.opp[2])) & ~s;
            if(!far && !need){++roots;continue;}
            M p=s&~near[d.u];
            while(need && p)p &= G[take(need)];
            while(far && p)p &= dist2[take(far)];
            if(!p)return;
        }
    }
    if(roots>=4)extend(s);
}
void generate(int h,int start,M s,M multi,M cov,bool tied){
    for(int j=start;j<=82-(K-h);j++){
        // Paired edges come first. If still tied, the second can
        // appear only when the first immediately preceded it.
        bool t=tied;
        // A previously chosen first may have just become unmatched.
        if(h && chosen[h-1]<paired && !(chosen[h-1]&1) && j!=chosen[h-1]+1)t=false;
        if(t && j<paired && (j&1) && (h==0 || chosen[h-1]!=j-1))continue;
        chosen[h]=j;
        Cut &e=edges[j];
        if(h+1==K)test(s|e.ends,multi|(s&e.ends),cov|e.covered,t && (j>=paired || (j&1)));
        else generate(h+1,j+1,s|e.ends,multi|(s&e.ends),cov|e.covered,t);
    }
}
int main(int argc,char** argv){
    prepare();
    for(K=2;K<=(argc>1?atoi(argv[1]):6);K++){
        assert(K<=10);
        examined=weight=filter_pass=branches=leaves=0;
        generate(0,0,0,0,0,true);
        M choose=1;
        for(int i=1;i<=K;i++)choose=choose*(83-i)/i;
        printf("k=%d representatives=%llu weighted=%llu pass=%llu calls=%llu leaves=%llu\n",K,
          (unsigned long long)examined,(unsigned long long)weight,(unsigned long long)filter_pass,
          (unsigned long long)branches,(unsigned long long)leaves);
        fflush(stdout);assert(weight==choose);
    }
}
