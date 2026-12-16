// c++ -O3 -std=c++17 evidence/upgrade.cpp -o upgrade
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <ctime>
#include <vector>
using namespace std;
using B=uint64_t;
constexpr int n=41,m=82,z=n;
constexpr B all=(B(1)<<(n+1))-1, old=all>>1;
inline B bit(int v){return B(1)<<v;}
inline int ix(B a){return __builtin_ctzll(a);}
inline int pop(B a){return __builtin_popcountll(a);}
#define FOR(i,set) for(B m##i=(set),i; m##i && ((i=ix(m##i)),1);m##i&=m##i-1)
B g[n+1],h[n+1],endpts[m];
int a[m],b[m],del[6];
int k;
long long filtered,covering,reached,solutions,subset,totalPairs,possible,states;
B ball(B x, const B *adj){
    B y=x;
    FOR(i,x) y|=adj[i];
    return y;
}
B radius(int x,int r,const B *adj){
    B X=bit(x);
    for(int i=0;i<r;i++) X=ball(X,adj);
    return X;
}
void load(){
    FILE *f=fopen("support/ports.txt","r");assert(f);
    for(int i=0;i<m;i++){
        int x,y;assert(fscanf(f,"%d%d",&x,&y)==2);
        assert(x>=0 && x<y && y<n && !(g[x]&bit(y)));
        a[i]=x;b[i]=y;endpts[i]=bit(x)|bit(y);
        g[x]|=bit(y);g[y]|=bit(x);
    }
    int excess; assert(fscanf(f,"%d",&excess)==EOF); fclose(f);
    for(int i=0;i<n;i++) {
        assert(pop(g[i])==4 && radius(i,3,g)==old);
        h[i]=g[i];
    }
}
struct Pair {int x,y;};
vector<Pair> demand[m];
vector<B> clauses[m];
void implications(){
    for(int e=0;e<m;e++){
        int u=a[e],v=b[e];
        h[u]^=bit(v);h[v]^=bit(u);
        FOR(x,h[u]) FOR(y,h[v]){
            if(!(radius(x,3,h)&bit(y))) demand[e].push_back({int(x),int(y)});
        }
        for(int t=0;t<2;t++,swap(u,v)){
            for(auto p:demand[e]) for(auto q:demand[e]){
                if(t){ swap(p.x,p.y);swap(q.x,q.y);}
                int x=p.x,y=p.y,X=q.x,Y=q.y;
                if(t) swap(p.x,p.y);
                if(y==Y && x!=X) continue;
                B need=((bit(x)|bit(X)|g[x]|g[X])&~bit(u)) | bit(y)|bit(Y) | (g[y]&g[Y]&~g[u]);
                if(y!=Y) need|=bit(u);
                if(need&bit(v)) continue;
                clauses[e].push_back(need);
            }
        }
        h[u]^=bit(v);h[v]^=bit(u);
        auto &c=clauses[e];
        sort(c.begin(),c.end(),[](B x,B y){return pop(x)<pop(y) || (pop(x)==pop(y) && x<y);});
        unsigned r=0;
        for(B x:c){
            bool use=true;
            for(unsigned j=0;j<r;j++) if((x&c[j])==c[j]) { use=false;break; }
            if(use)c[r++]=x;
        }
        c.resize(r);
    }
}
// Remains fixed through one matching search, endpoints of removed edges.
B D;
int nd,ds[12];
struct Link {int u,v;};
Link links[8];
int amount[n+1];
B avail;
// Output each feasible graph encountered and stop.
void check(){
    reached++;
    if(radius(z,3,h)!=all) return;
    possible++;
    for(int v=0;v<n;v++) if(radius(v,3,h)!=all) return;
    solutions++;
    printf("SOLUTION\n");
    for(int u=0;u<=n;u++) FOR(v,h[u]) if(u<int(v)) printf("%d %d\n",u,int(v));
    fflush(stdout);exit(1);
}
// Finish by recursively choosing partners for remaining free endpoints.
// For use when no more constraints are available.
void complete(int lower=0){
    if(!avail){check();return;}
    int u=ix(avail);
    B cand=avail&~(g[u]|h[u]|bit(u))&(~B(0)<<lower);
    if(pop(cand)<amount[u]) return;
    if(--amount[u]==0) avail^=bit(u);
    FOR(v,cand){
        if(--amount[v]==0) avail^=bit(v);
        h[u]|=bit(v);h[v]|=bit(u);
        complete(amount[u]?v+1:0);
        h[u]^=bit(v);h[v]^=bit(u);
        if(++amount[v]==1) avail|=bit(v);
    }
    if(++amount[u]==1) avail|=bit(u);
}
// At most 6*9 critical pairs.
Pair req[54]; int nr;
void cover(int budget,int start){
    states++;
    while(start<nr){
        auto [x,y]=req[start++];
        B X=g[x]&D,Y=g[y]&D;
        bool covered=false;
        FOR(u,X) if(h[u]&Y){covered=true;break;}
        if(covered)continue;
        if(!budget)return;
        FOR(u,X&avail) FOR(v,Y&avail&~g[u]){
            if(--amount[u]==0)avail^=bit(u);
            if(--amount[v]==0)avail^=bit(v);
            h[u]|=bit(v);h[v]|=bit(u);
            cover(budget-1,start);
            h[u]^=bit(v);h[v]^=bit(u);
            if(++amount[v]==1)avail|=bit(v);
            if(++amount[u]==1)avail|=bit(u);
        }
        return;
    }
    covering++;
    complete();
}
void match(B d){
    filtered++;
    D=d;avail=d|bit(z);amount[z]=4;
    nr=0;
    for(int j=0;j<k;j++){
        int e=del[j],u=a[e],v=b[e];
        amount[u]++;amount[v]++;
        h[u]^=bit(v);h[v]^=bit(u);
        for(auto p:demand[e]) if(!(D&(bit(p.x)|bit(p.y))))req[nr++]=p;
    }
    cover(k-2,0);
    for(int j=0;j<k;j++){
        int e=del[j],u=a[e],v=b[e];
        amount[u]--;amount[v]--;
        h[u]^=bit(v);h[v]^=bit(u);
    }
}
constexpr int np=m*(m-1)/2, words=(np+63)/64;
int r1[np],r2[np],first[m+1];
struct Clause{
    B mask;
    B ok[words];
};
vector<Clause> test[m];
void setup(){
    int cnt=0;
    for(int i=0;i<m;i++){
        first[i]=cnt;
        for(int j=i+1;j<m;j++){r1[cnt]=i;r2[cnt++]=j;}
    }
    first[m]=cnt;assert(cnt==np);
    for(int e=0;e<m;e++) for(B mask:clauses[e]){
        Clause c={}; c.mask=mask;
        for(int j=0;j<np;j++) if(mask&(endpts[r1[j]]|endpts[r2[j]])) c.ok[j>>6]|=bit(j&63);
        test[e].push_back(c);
    }
}
inline bool valid(int e,B others){
    for(B mask:clauses[e]) if(!(others&mask)) return false;
    return true;
}
void prefix(int step,int low,B d){
    if(step<k-2){
        for(int i=low;i<=m-(k-step);i++){
            del[step]=i;
            prefix(step+1,i+1,d|endpts[i]);
        }
        return;
    }
    int begin=first[low],word=begin>>6;
    subset+=np-begin;
    B ok[words];
    for(int w=word;w<words;w++)ok[w]=~B(0);
    ok[word]&=~B(0)<<(begin&63);
    ok[words-1]&=(~B(0)>>(words*64-np));
    for(int i=0;i<step;i++){
        B other=0;
        for(int j=0;j<step;j++) if(i!=j)other|=endpts[del[j]];
        for(auto &c:test[del[i]]) if(!(c.mask&other)){
            for(int w=word;w<words;w++)ok[w]&=c.ok[w];
        }
    }
    for(int w=word;w<words;w++) FOR(pos,ok[w]){
        int p=64*w+pos,i=r1[p],j=r2[p];
        totalPairs++;
        if(!valid(i,d|endpts[j]) || !valid(j,d|endpts[i]))continue;
        del[step]=i;del[step+1]=j;
        match(d|endpts[i]|endpts[j]);
    }
}
int main(int argc,char**argv){
    load();implications();setup();
    int lo=argc>1?atoi(argv[1]):2, hi=argc>2?atoi(argv[2]):6, limit=argc>3?atoi(argv[3]):m;
    for(k=lo;k<=hi;k++){
        filtered=covering=reached=solutions=subset=totalPairs=possible=states=0;
        if(k==2) prefix(0,0,0);
        else for(int i=0;i<limit && i<=m-k;i++){
            del[0]=i;prefix(1,i+1,endpts[i]);
        }
        printf("k=%d limit=%d sets=%lld prefixOK=%lld clausesOK=%lld states=%lld covers=%lld checks=%lld starOK=%lld solutions=%lld cpu=%.3f\n",k,limit,subset,totalPairs,filtered,states,covering,reached,possible,solutions,double(clock())/CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
