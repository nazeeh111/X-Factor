#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <fstream>
#include <vector>
#include <cstdlib>
using namespace std;
using Mask=unsigned long long;
Mask bit(int x){return 1ULL<<x;}
int low(Mask m){return __builtin_ctzll(m);}
int sizeM(Mask m){return __builtin_popcountll(m);}
constexpr int n=41;
Mask N[42],nearby[42],two[42];
Mask expand(Mask m,Mask *g){
    Mask b=m;
    for(;m;m&=m-1)b|=g[low(m)];
    return b;
}
struct Edge{
    int u,v,score;
    Mask ends,one,farU,farV;
    vector<pair<int,int>> internal;
} E[82];
int k,I[9];
long long sets=0,feasible=0,leaves=0,solutions=0;
Mask must[41],adj[42];
int deg[42];
int choice[20];
bool check(){
    constexpr Mask all=(1ULL<<42)-1;
    for(int i=41;i>=0;--i){
        Mask b=expand(bit(i),adj);
        b=expand(b,adj);
        if(expand(b,adj)!=all)return false;
    }
    return true;
}
void branch(int t,Mask S){
    if(!t){
        ++leaves;
        if(check()){
            ++solutions;
            cout<<"SOLUTION\n";
            for(int i=0;i<42;i++)for(int j=i+1;j<42;j++)
                if(adj[i]&bit(j))cout<<i<<" "<<j<<"\n";
            cout<<flush;
        }
        return;
    }
    int u=-1,best=100;
    Mask options=0;
    for(Mask m=S;m;m&=m-1){
        int v=low(m);
        Mask p=S&~(N[v]|bit(v)|adj[v]);
        if(v!=41)p&=must[v];
        int score=sizeM(p)-deg[v];
        if(score<0)return;
        if(score<best){u=v;options=p;best=score;}
    }
    for(;options;options&=options-1){
        int v=low(options);
        if(v!=41 && !(must[v]&bit(u)))continue;
        Mask s=S;
        if(--deg[u]==0)s^=bit(u);
        if(--deg[v]==0)s^=bit(v);
        adj[u]|=bit(v);adj[v]|=bit(u);
        branch(t-1,s);
        ++deg[u];++deg[v];adj[u]^=bit(v);adj[v]^=bit(u);
    }
}
void process(Mask S,Mask multiple,Mask close){
    ++sets;
    Mask fixed=0;
    for(Mask m=S;m;m&=m-1){
        int a=low(m);
        must[a]=(S|bit(41))&~nearby[a];
    }
    auto constrain=[&](int a,Mask p){
        if(multiple&bit(a))return bool(p&~nearby[a]);
        fixed|=bit(a);
        return bool(must[a]&=p);
    };
    for(int h=0;h<k;h++){
        auto &e=E[I[h]];
        for(Mask m=e.farU&~close;m;m&=m-1)
            if(!constrain(e.u,two[low(m)]&S))return;
        for(Mask m=e.farV&~close;m;m&=m-1)
            if(!constrain(e.v,two[low(m)]&S))return;
        for(auto [x,y]:e.internal){
            if(S&(bit(x)|bit(y)))continue;
            Mask a=N[x]&S,b=N[y]&S;
            if(!a||!b)return;
            if(!(a&(a-1))&&!constrain(low(a),b))return;
            if(!(b&(b-1))&&!constrain(low(b),a))return;
        }
    }
    if(sizeM(fixed)>2*k-4)return;
    ++feasible;
    copy(N,N+42,adj);fill(deg,deg+42,0);deg[41]=4;
    for(int h=0;h<k;h++){
        auto &e=E[I[h]];
        adj[e.u]^=bit(e.v);adj[e.v]^=bit(e.u);
        ++deg[e.u];++deg[e.v];
    }
    branch(k+2,S|bit(41));
}
void choose(int h,int start,Mask s,Mask multi,Mask close){
    for(int i=start;i<=82-(k-h);i++){
        I[h]=i;
        Mask a=s|E[i].ends,b=multi|(s&E[i].ends),c=close|E[i].one;
        if(h+1==k)process(a,b,c);
        else choose(h+1,i+1,a,b,c);
    }
}
int main(int argc,char**argv){
    ifstream input("support/ports.txt");
    for(auto &e:E){
        input>>e.u>>e.v;
        assert(input&&e.u>=0&&e.u<e.v&&e.v<n&&!(N[e.u]&bit(e.v)));
        N[e.u]|=bit(e.v);N[e.v]|=bit(e.u);
    }
    for(int i=0;i<n;i++){
        assert(sizeM(N[i])==4);
        nearby[i]=bit(i)|N[i];
        two[i]=expand(nearby[i],N);
        assert(sizeM(expand(two[i],N))==n);
    }
    for(auto &e:E){
        e.ends=bit(e.u)|bit(e.v);e.one=nearby[e.u]|nearby[e.v];
        N[e.u]^=bit(e.v);N[e.v]^=bit(e.u);
        for(int x=0;x<n;x++){
            Mask b=expand(expand(expand(bit(x),N),N),N);
            for(int y=x+1;y<n;y++)if(!(b&bit(y))){
                e.score++;
                if(e.ends&bit(x))(x==e.u?e.farU:e.farV)|=bit(y);
                else if(e.ends&bit(y))(y==e.u?e.farU:e.farV)|=bit(x);
                else e.internal.emplace_back(x,y);
            }
        }
        N[e.u]|=bit(e.v);N[e.v]|=bit(e.u);
    }
    stable_sort(E,E+82,[](const Edge&a,const Edge&b){return a.score>b.score;});
    k=atoi(argv[1]);
    int lo=argc>2?atoi(argv[2]):0,hi=argc>3?atoi(argv[3]):83-k;
    assert(k>=2&&k<=7&&0<=lo&&lo<hi&&hi<=83-k);
    for(int i=lo;i<hi;i++){
        I[0]=i;choose(1,i+1,E[i].ends,0,E[i].one);
    }
    cout<<k<<" ["<<lo<<","<<hi<<") sets "<<sets<<" feasible "<<feasible<<" leaves "<<leaves<<" solutions "<<solutions<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
