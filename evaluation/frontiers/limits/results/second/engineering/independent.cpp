// Independent check, standard input is ports.txt. No permutation reductions.
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <iostream>
#include <vector>
using Set = std::uint64_t;
constexpr Set at(int i){return Set(1)<<i;}
constexpr Set all=at(42)-1;
using Rows=std::array<Set,42>;
int take(Set &s){assert(s); int i=__builtin_ctzll(s); s&=s-1;return i;}
int num(Set s){return __builtin_popcountll(s);}
Set grow(const Rows& g,Set s){
    Set ans=s;
    while(s)ans |= g[take(s)];
    return ans;
}
Set within(const Rows& g,int v,int r){
    Set s=at(v);
    while(r--)s=grow(g,s);
    return s;
}
Rows G{},second{};
struct Pair{int u,v;};
struct Edge{
    int a,b;
    Set ends;
    std::vector<Pair> damage;
    std::vector<Set> cut;
} E[82];
Set examined,screen,eligible,nodes,finished,success;
int sel[6];
void finish(Rows& g,const Rows& can,Set free);
// Settle all open edges of one vertex in one branch.
void settle(Rows& g,const Rows& can,Set free,int v,Set choices,int need){
    if(!need){finish(g,can,free);return;}
    while(num(choices)>=need){
        int w=take(choices);
        g[v]|=at(w);g[w]|=at(v);
        settle(g,can,num(g[w])==4?free^at(w):free,v,choices,need-1);
        g[v]^=at(w);g[w]^=at(v);
    }
}
void finish(Rows& g,const Rows& can,Set free){
    ++nodes;
    if(!free)++finished;
    // Every regular completion lies inside this optimistic graph.
    Rows upper=g;
    int best=-1,slack=43;
    for(Set m=free;m;){
        int x=take(m);
        upper[x]|=can[x]&free;
        int z=num(upper[x])-4;
        if(z<0)return;
        if(z<slack){best=x;slack=z;}
    }
    for(int x=41;x>=0;x--)if(within(upper,x,3)!=all)return;
    if(!free){++success;return;}
    settle(g,can,free^at(best),best,can[best]&free,4-num(g[best]));
}
void check(int k,Set T){
    ++examined;
    if(num(T)<4)return;
    for(int j=0;j<k;j++)for(Set s:E[sel[j]].cut)if(!(s&T))return;
    ++screen;
    Rows g=G,c{};
    Set free=T|at(41);
    for(int j=0;j<k;j++){
        auto &e=E[sel[j]];
        g[e.a]^=at(e.b);g[e.b]^=at(e.a);
    }
    for(Set s=free;s;){
        int u=take(s); c[u]=free&~(G[u]|at(u));
    }
    auto require=[&](Set a,Set b){
        if(!a||!b)return false;
        if(num(a)>1)return true;
        int x=take(a);
        if(num(g[x])==3)c[x]&=b;
        return bool(c[x]&b);
    };
    for(int j=0;j<k;j++)for(auto [x,y]:E[sel[j]].damage){
        if(!(T&(at(x)|at(y)))){
            Set a=T&G[x],b=T&G[y];
            if(!require(a,b)||!require(b,a))return;
        }else if(!(T&(at(y)|G[y]))){
            if(!require(at(x),T&second[y]))return;
        }else if(!(T&(at(x)|G[x]))){
            if(!require(at(y),T&second[x]))return;
        }
    }
    for(Set s=free;s;){
        int x=take(s);
        for(Set r=c[x];r;){
            int y=take(r);
            if(!(c[y]&at(x)))c[x]^=at(y);
        }
        if(num(c[x])+num(g[x])<4)return;
    }
    ++eligible;
    finish(g,c,free);
}
void enumerate(int k,int r,int stop,Set T){
    for(int j=r-1;j<stop;j++){
        sel[r-1]=j;
        if(r==1)check(k,T|E[j].ends);
        else enumerate(k,r-1,j,T|E[j].ends);
    }
}
int main(){
    for(auto &e:E){
        if(!(std::cin>>e.a>>e.b))return 2;
        int x=e.a,y=e.b;
        if(x<0||y<=x||y>=41||(G[x]&at(y)))return 2;
        G[x]|=at(y);G[y]|=at(x);e.ends=at(x)|at(y);
    }
    for(int x=0;x<41;x++){
        if(num(G[x])!=4||within(G,x,3)!=at(41)-1)return 2;
        second[x]=within(G,x,2);
    }
    for(auto &e:E){
        Rows h=G;h[e.a]^=at(e.b);h[e.b]^=at(e.a);
        for(int x=0;x<41;x++){
            Set reach=within(h,x,3);
            for(int y=x+1;y<41;y++)if(!(reach&at(y))){
                e.damage.push_back({x,y});
                if(!((at(x)|at(y))&e.ends))
                    e.cut.push_back((G[x]|G[y]|at(x)|at(y))&~e.ends);
            }
        }
    }
    // Reorder to exercise coverage independently from input order.
    std::stable_sort(E,E+82,[](const Edge& x,const Edge& y){return x.cut.size()>y.cut.size();});
    Set bin=82;
    for(int k=2;k<=6;k++){
        examined=screen=eligible=nodes=finished=success=0;
        enumerate(k,k,82,0);
        bin=bin*(83-k)/k;
        std::cout<<k<<" "<<examined<<" "<<screen<<" "<<eligible<<" "<<nodes<<" "<<finished<<" "<<success<<std::endl;
        if(bin!=examined||success)return 3;
    }
}

