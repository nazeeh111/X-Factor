#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;

using Word=unsigned long long;
struct Mask {
    Word a[7]{};
    void set(int i){assert(i>=0&&i<448);a[i/64]|=Word(1)<<(i%64);}
    int cnt() const {int n=0;for(auto x:a)n+=__builtin_popcountll(x);return n;}
    Mask operator&(const Mask &b)const{Mask c;for(int i=0;i<7;i++)c.a[i]=a[i]&b.a[i];return c;}
    Mask operator-(const Mask &b)const{Mask c;for(int i=0;i<7;i++)c.a[i]=a[i]&~b.a[i];return c;}
    bool has(int i) const {return a[i/64]>>(i%64)&1;}
};
int K;
struct Choice{Mask m;int cost;};
struct Prime{int p;vector<Choice> choices;};
vector<Prime> Q;
vector<int> P,U,primes;
Mask old;
long long counts[344],nodes;
double limit;
int mod(int x,int p){return (x%p+p)%p;}
void search(int i,const Mask &avail,int budget,int slack){
    if((++nodes&1048575)==0 && double(clock())/CLOCKS_PER_SEC>limit){
        cerr<<"timeout "<<nodes<<"\n";for(int j=0;j<344;j++)if(counts[j])cerr<<j<<":"<<counts[j]<<" ";cerr<<"\n";exit(2);
    }
    while(i<int(Q.size())){
        const Prime &q=Q[i++];
        counts[q.p]++;
        bool skip=false;
        for(const Choice &c:q.choices){
            int cost=(c.m&avail).cnt();
            if(cost==0){skip=true;break;}
        }
        if(skip)continue;
        for(const Choice &c:q.choices){
            int cost=(c.m&avail).cnt();if(cost>slack)continue;
            int ocost=(c.m&avail&old).cnt();if(ocost>budget)continue;
            search(i,avail-c.m,budget-ocost,slack-cost);
        }
        return;
    }
    cout<<"FOUND "<<budget<<" "<<slack<<"\n";
    for(int i=0;i<int(U.size());i++)if(avail.has(i))cout<<U[i]<<" ";
    cout<<endl;exit(1);
}
int main(int argc,char**argv){
    assert(argc==3);K=atoi(argv[1]);limit=atof(argv[2]);
    ifstream f("support/engelsma.txt");
    int x;while(f>>x)P.push_back(x);
    assert(P.size()==343&&P[0]==0&&P[342]==2340);
    for(int i=1;i<343;i++)assert(P[i-1]<P[i]);
    int lo=P[342-K]-2338, hi=P[K];
    vector<bool> can(hi+2339-lo,true);
    for(int p=2;p<=343;p++){
        bool prime=true;for(int d=2;d<p;d++)if(p%d==0)prime=false;
        if(!prime)continue;
        int h[344]{};for(int x:P)h[x%p]++;
        auto mn=min_element(h,h+p);
        assert(*mn==0);
        if(count(h,h+p,0)==1&&count_if(h,h+p,[](int n){return n>0&&n<=K;})==0){
            for(int x=lo;x<=hi+2338;x++)if(mod(x,p)==mn-h)can[x-lo]=false;
        }else primes.push_back(p);
    }
    cout<<"range "<<lo<<" "<<hi<<" first prime "<<primes.front()<<endl;
    int tests=0;
    for(int a=lo;a<=hi;a++)for(int d:{2334,2336,2338}){
        int b=a+d;if(!can[a-lo]||!can[b-lo])continue;
        U.clear();old={};Mask avail;
        for(int x=a;x<=b;x++)if(can[x-lo]){
            if(binary_search(P.begin(),P.end(),x))old.set(U.size());
            avail.set(U.size());U.push_back(x);
        }
        int k=K-343+old.cnt();if(k<0||U.size()<343)continue;
        Q.clear();
        for(int p:primes){
            vector<Mask> classes(p);
            for(int i=0;i<int(U.size());i++)classes[mod(U[i],p)].set(i);
            if(any_of(classes.begin(),classes.end(),[](Mask m){return !m.cnt();}))continue;
            Prime q{p,{}};
            for(int r=0;r<p;r++)if(mod(a,p)!=r&&mod(b,p)!=r&&(classes[r]&old).cnt()<=k)
                q.choices.push_back({classes[r],classes[r].cnt()});
            sort(q.choices.begin(),q.choices.end(),[](const Choice &a,const Choice &b){return a.cost<b.cost;});
            Q.push_back(q);
        }
        long long start=nodes;
        search(0,avail,k,int(U.size())-343);
        cout<<++tests<<" "<<a<<" "<<b<<" "<<k<<" "<<Q.size()<<" "<<nodes-start<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<"COMPLETE "<<K<<" "<<tests<<" "<<nodes<<endl;
}
