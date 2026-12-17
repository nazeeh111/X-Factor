#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using Word=unsigned long long;
struct Mask {
    Word w[6]={};
    void set(int i){ w[i/64] |= 1ull<<(i%64); }
    bool has(int i) const {return (w[i/64]>>(i%64))&1;}
    int delta(Mask const&old) const { // size of set difference
        int k=0;
        for(int i=0;i<6;i++) k+=__builtin_popcountll(w[i]&~old.w[i]);
        return k;
    }
    Mask operator|(Mask const&b) const {
        Mask a;
        for(int i=0;i<6;i++)a.w[i]=w[i]|b.w[i];
        return a;
    }
};
struct Column {int r; Mask del; int n;};
struct Prime {int p;vector<int> miss;vector<Column> col;};
struct Extra {int x;unsigned req;};
struct Window {int left;Mask outside;vector<Extra> ext;};
struct Trial {int id;int cap;};
int mod(int x,int p){return (x%p+p)%p;}
vector<int> P;
vector<Window> windows;
vector<Prime> low,high,fixed_primes;
vector<vector<Trial>> law;
vector<bool> ready;
int choices[30];
unsigned long long nodes=0,trials=0,leaves=0,tests=0,subsets=0,highnodes=0;
int K=13,cut=83,capprime=139,timeout=10;
bool prime(int p){for(int i=2;i*i<=p;i++) if(p%i==0)return false;return true;}
bool possible(int x){for(auto &z:fixed_primes) if(mod(x,z.p)==z.miss[0])return false;return true;}
void init(){
    ifstream in("support/engelsma.txt"); for(int x;in>>x;) P.push_back(x);
    assert(P.size()==343 && P.front()==0 && P.back()==2340);
    for(int j=1;j<343;j++)assert(P[j]>P[j-1] && !(P[j]&1));
    for(int p=2;p<=343;p++)if(prime(p)){
        Prime z{p,{},{}};
        for(int r=0;r<p;r++){
            Mask del;
            for(int j=0;j<343;j++)if(P[j]%p==r)del.set(j);
            int n=del.delta(Mask());
            if(n==0)z.miss.push_back(r);
            if(n<=K)z.col.push_back({r,del,n});
        }
        assert(!z.miss.empty());
        if(p>capprime)continue;
        stable_sort(z.col.begin(),z.col.end(),[](auto&a,auto&b){return a.n<b.n;});
        if(z.col.size()==1)fixed_primes.push_back(z);
        else if(p<=cut){
            assert(z.miss.size()==1 && z.col.front().n==0);
            low.push_back(z);
        }else high.push_back(z);
    }
    assert(low.size()<25);
    law.resize(1u<<low.size());ready.resize(law.size());
    for(int a=P[342-K]-2338;a<=P[K];a+=2) if(possible(a)){
        Window w{a,{},{}};
        for(int i=0;i<343;i++)if(P[i]<a || P[i]>a+2338)w.outside.set(i);
        if(w.outside.delta(Mask())>K)continue;
        for(int x=a;x<=a+2338;x+=2)if(!binary_search(P.begin(),P.end(),x)&&possible(x)){
            unsigned s=0;
            for(unsigned i=0;i<low.size();i++)if(mod(x,low[i].p)==low[i].miss[0])s|=1u<<i;
            w.ext.push_back({x,s});
        }
        windows.push_back(w);
    }
    cout<<"K "<<K<<" first "<<P[342-K]-2338<<" last "<<P[K]<<" windows "<<windows.size()<<" fixed";
    for(auto&z:fixed_primes)cout<<' '<<z.p;
    cout<<" low";for(auto&z:low)cout<<' '<<z.p;
    cout<<" high";for(auto&z:high)cout<<' '<<z.p;
    cout<<endl;
}
void stats(){
    cout<<"nodes "<<nodes<<" subsets "<<subsets<<" tests "<<tests<<" trials "<<trials
        <<" leaves "<<leaves<<" highnodes "<<highnodes<<endl;
}
void guard(){
    if(clock()>CLOCKS_PER_SEC*timeout){stats();cout<<"INCOMPLETE"<<endl;exit(2);}
}
int vals[256]; // point index -> value for extra mask
int nextra;
void check(int i,Mask D,int k,Mask E,int n){
    if((++highnodes&65535)==0)guard();
    for(;i<(int)high.size();i++){
        const Prime &z=high[i];
        Mask hits[343]; // hits by residue on surviving extras
        bool free_choice=false;
        for(int j=0;j<nextra;j++)if(E.has(j))hits[mod(vals[j],z.p)].set(j);
        for(auto&c:z.col) if(c.n<=k && !c.del.delta(D) && !hits[c.r].delta(Mask())){
            free_choice=true;break;
        }
        if(free_choice)continue;
        if(k==K && n==k)return;
        for(auto&c:z.col){
            int d=k+c.del.delta(D);
            if(d>K || d>n)continue;
            int m=E.delta(hits[c.r]); if(m<d)continue;
            Mask F=E;for(int j=0;j<6;j++)F.w[j]&=~hits[c.r].w[j];
            check(i+1,D|c.del,d,F,m);
        }
        return;
    }
    cout<<"POTENTIAL "<<k<<' '<<n<<endl;
    for(int j=0;j<343;j++)if(D.has(j))cout<<P[j]<<' '; cout<<endl;
    for(int j=0;j<nextra;j++)if(E.has(j))cout<<vals[j]<<' ';cout<<endl;stats();exit(1);
}
void test(unsigned s,Mask const&D,int k){
    auto& v=law[s];
    if(!ready[s]){
        ready[s]=true; ++subsets;
        for(int id=0;id<(int)windows.size();id++){
            auto&w=windows[id];
            int m=0;for(auto&e:w.ext)if(!(e.req&~s))m++;
            m=min(m,K);
            if(m>=w.outside.delta(Mask()))v.push_back({id,m});
        }
        sort(v.begin(),v.end(),[](auto&a,auto&b){return a.cap>b.cap;});
    }
    for(auto&t:v){
        if(t.cap<k)break;
        ++tests;
        auto&w=windows[t.id];
        int d=k+w.outside.delta(D);
        if(d>t.cap)continue;
        ++trials;
        nextra=0;Mask E;
        for(auto&e:w.ext)if(!(e.req&~s)){
            bool ok=true;
            for(unsigned l=s;l;l&=l-1){
                int i=__builtin_ctz(l);
                if(mod(e.x,low[i].p)==choices[i]){ok=false;break;}
            }
            if(ok){assert(nextra<256);vals[nextra]=e.x;E.set(nextra++);}
        }
        if(nextra<d)continue;
        ++leaves;
        check(0,D|w.outside,d,E,nextra);
    }
}
void dfs(int start,Mask D,int k,unsigned s){
    if((++nodes&262143)==0)guard();
    test(s,D,k);
    for(int i=start;i<(int)low.size();i++){
        auto&cols=low[i].col;
        for(int j=1;j<(int)cols.size();j++){
            auto &c=cols[j];
            int d=k+c.del.delta(D);
            if(d<=K){
                choices[i]=c.r;
                dfs(i+1,D|c.del,d,s|(1u<<i));
            }
        }
    }
}
int main(int argc,char**argv){
    if(argc>1)K=atoi(argv[1]);if(argc>2)cut=atoi(argv[2]);
    if(argc>3)capprime=atoi(argv[3]);if(argc>4)timeout=atoi(argv[4]);
    assert(K>=1&&K<40&&cut<89&&capprime>=cut&&capprime<=343);
    init();dfs(0,Mask(),0,0);guard();stats();cout<<"EXCLUDED"<<endl;
}
