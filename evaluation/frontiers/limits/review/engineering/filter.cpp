// Independent check with local obstructions and ascending deficit recursion.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr U B(int i) {return U(1)<<i;}
struct Edge{int a,b;};
vector<Edge> E;
U old[42], adj[42];
int need[42], lost[5];
U examined, passed, candidates, solutions;
int low(U m){return __builtin_ctzll(m);}
void add(int a,int b){
    adj[a]|=B(b); adj[b]|=B(a);
    --need[a]; --need[b];
}
void drop(int a,int b){
    adj[a]&=~B(b); adj[b]&=~B(a);
    ++need[a]; ++need[b];
}
// A path of length <=3 exists iff the closed neighbourhoods intersect
// or are joined by an edge.
bool short_path(int x,int y){
    U X=adj[x]|B(x), Y=adj[y]|B(y);
    if(X&Y)return true;
    for(U t=X;t;t&=t-1)if(adj[low(t)]&Y)return true;
    return false;
}
bool diameter_ok(){
    for(int y=41;y>0;--y)for(int x=0;x<y;++x)
        if(!short_path(x,y))return false;
    return true;
}
// For a fixed cut set D, all missing degrees (the new vertex included)
// must be filled by simple edges, each absent from the original graph.
// At each step finish the least deficient vertex in numerical order.
void complete(U missing,int minpartner){
    if(!missing){
        ++candidates;
        if(diameter_ok()) ++solutions;
        return;
    }
    int x=low(missing);
    U choices=missing&~old[x]&~adj[x]&~(B(max(x+1,minpartner))-1);
    for(;choices;choices&=choices-1){
        int y=low(choices);
        add(x,y);
        U next=missing;
        if(need[y]==0) next^=B(y);
        if(need[x]==0) next^=B(x);
        complete(next,need[x]?y+1:0);
        drop(x,y);
    }
}
struct Constraint {int x,y; U contact;};
vector<Constraint> obligations[82];
void prepare(int i){
    const auto [a,b]=E[i];
    drop(a,b);
    for(U p=adj[a];p;p&=p-1)for(U q=adj[b];q;q&=q-1){
        int x=low(p),y=low(q);
        if(short_path(x,y))continue;
        U contact=(B(x)|B(y)|adj[x]|adj[y])&~(B(a)|B(b));
        obligations[i].push_back({x,y,contact});
    }
    add(a,b);
}
// An x,y pair separated by removing e stays separated after all cuts.
// If x,y are untouched by cuts, only a NEW middle edge can repair it.
bool possible(int k,U S){
    for(int j=0;j<k;++j)for(auto [x,y,contact]:obligations[lost[j]]){
        if(!(S&contact))return false;
        if(S&(B(x)|B(y)))continue;
        U X=S&old[x],Y=S&old[y];
        bool feasible=false;
        for(;X;X&=X-1)if(Y&~old[low(X)]&~B(low(X))) {
            feasible=true;break;
        }
        if(!feasible)return false;
    }
    return true;
}
// A cut set may create several such obligations. Enumerate the possible
// repairs of the first unsatisfied obligation. If more than one final
// edge repairs it we can visit a completion more than once.
void cover(int k,U S,U missing,int left){
    if(__builtin_popcountll(missing)<4)return;
    for(int j=0;j<k;++j)for(auto [x,y,contact]:obligations[lost[j]]){
        if(S&(B(x)|B(y)) || short_path(x,y))continue;
        if(!left)return;
        for(U X=missing&old[x];X;X&=X-1){
            int u=low(X);
            for(U Y=missing&old[y]&~old[u]&~adj[u]&~B(u);Y;Y&=Y-1){
                int v=low(Y);
                add(u,v);
                U next=missing;
                if(!need[u])next^=B(u);
                if(!need[v])next^=B(v);
                cover(k,S,next,left-1);
                drop(u,v);
            }
        }
        return;
    }
    complete(missing|B(41),0);
}
void enumerate(int k,int left,int start,U S){
    if(left){
        for(int i=start;i<=82-left;++i){
            auto [u,v]=E[i]; lost[left-1]=i;
            enumerate(k,left-1,i+1,S|B(u)|B(v));
        }
        return;
    }
    ++examined;
    if(!possible(k,S))return;
    ++passed;
    for(int i=0;i<k;++i){auto [x,y]=E[lost[i]];drop(x,y);}
    cover(k,S,S,k-2);
    for(int i=0;i<k;++i){auto [x,y]=E[lost[i]];add(x,y);}
}
int main(){
    fill(need,need+42,4);
    int a,b;
    while(cin>>a>>b){
        assert(0<=a&&a<b&&b<41&&!(adj[a]&B(b)));
        E.push_back({a,b}); add(a,b);
    }
    assert(E.size()==82);
    for(int i=0;i<41;++i){
        assert(!need[i]);
        old[i]=adj[i];
        for(int j=0;j<i;++j) assert(short_path(i,j));
    }
    for(int i=0;i<82;++i)prepare(i);
    for(int k=2;k<=5;++k){
        examined=passed=candidates=solutions=0;
        enumerate(k,k,0,0);
        cout<<"k="<<k<<" cuts="<<examined<<" possible="<<passed
            <<" completions="<<candidates<<" diameter_all="<<solutions<<endl;
    }
}
