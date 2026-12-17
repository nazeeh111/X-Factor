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
template<int N> struct Bits{
    Word w[N]={};
    void add(int j){assert(0<=j&&j<64*N); w[j/64]|=1ull<<(j%64);}
    int count()const {int n=0;for(int i=0;i<N;i++)n+=__builtin_popcountll(w[i]);return n;}
    bool any()const {Word u=0;for(int i=0;i<N;i++)u|=w[i];return u!=0;}
    Bits operator|(Bits const&b)const{Bits out;for(int i=0;i<N;i++)out.w[i]=w[i]|b.w[i];return out;}
    Bits operator&(Bits const&b)const{Bits out;for(int i=0;i<N;i++)out.w[i]=w[i]&b.w[i];return out;}
    Bits operator-(Bits const&b)const{Bits out;for(int i=0;i<N;i++)out.w[i]=w[i]&~b.w[i];return out;}
};
using Mask=Bits<6>;
using Pool=Bits<4>;
struct Col {Mask del;Pool hits;int size,r;};
struct Prime {
    int p; vector<Col> col;
#ifdef TIGHTER
    Mask repr;
    int index[343]={},outsideMax=0,freeCount=0;
#endif
};
struct Window {
    Mask outside;Pool inside;int a;
#ifdef ENDS
    Mask mandatory;
    Pool extraMust;
    int diameter;
#endif
};
struct Trial {int id,net;Pool open;};
int mod(int x,int p){int r=x%p;return r<0?r+p:r;}
bool prime(int p){for(int i=2;i*i<=p;i++)if(!(p%i))return false;return true;}
vector<int> P,X;
vector<Window> W;
vector<Prime> fixeds,low,high;
struct Law {bool ready=false;int best=-1;vector<Trial> v;};
vector<Law> laws;
Mask boundary;
int K,cut,capprime,timeout;
#ifdef ENDS
int only=0;
const Window* current;
#endif
Word nodes=0,tests=0,trials=0,leaves=0,highnodes=0,computed=0,scans=0;
auto started=clock();
void stats(){
    cout<<"nodes "<<nodes<<" computed "<<computed<<" scans "<<scans<<" tests "<<tests<<" trials "<<trials
        <<" leaves "<<leaves<<" highnodes "<<highnodes<<endl;
}
void guard(){
    if((clock()-started)/double(CLOCKS_PER_SEC)>timeout){stats();cout<<"INCOMPLETE"<<endl;exit(2);}
}
bool clear_fixed(int x){
    for(const auto&z:fixeds)if(mod(x,z.p)==z.col[0].r)return false;
    return true;
}
void init(){
    ifstream in("support/engelsma.txt");for(int x;in>>x;)P.push_back(x);
    assert(P.size()==343&&P[0]==0&&P[342]==2340);
    for(int i=1;i<343;i++)assert(P[i-1]<P[i]&&!(P[i]&1));
    for(int p=2;p<=343;p++)if(prime(p)){
        vector<Col> A(p);
        for(int j=0;j<343;j++)A[P[j]%p].del.add(j);
        Prime z{p,{}};
        for(int r=0;r<p;r++){
            A[r].r=r;A[r].size=A[r].del.count();
            if(A[r].size<=K)z.col.push_back(A[r]);
        }
        stable_sort(z.col.begin(),z.col.end(),[](auto&a,auto&b){return a.size<b.size;});
        assert(!z.col.empty()&&!z.col[0].size);
        if(p>capprime)continue;
        if(z.col.size()==1)fixeds.push_back(z);
        else if(p<=cut){assert(z.col[1].size>0);low.push_back(z);}
        else high.push_back(z);
    }
    int left=P[342-K]-2338,right=P[K];
    for(int x=left;x<=right+2338;x+=2)
        if(!binary_search(P.begin(),P.end(),x)&&clear_fixed(x))X.push_back(x);
    assert(X.size()<=256);
    for(auto v:{&low,&high})for(auto&z:*v)for(auto&c:z.col)
        for(int j=0;j<(int)X.size();j++)if(mod(X[j],z.p)==c.r)c.hits.add(j);
    for(int a=left;a<=right;a+=2)if(clear_fixed(a)){
#ifdef ENDS
        for(int h=2334;h<=2338;h+=2)if(!only||only==h)
        for(int f=2;f<=h-2330;f+=2)
        for(int g=2;g<=h-2330;g+=2){
            int b=a+h;
            if(!clear_fixed(a+f)||!clear_fixed(b-g)||!clear_fixed(b))continue;
            // Reject a forced four-point set covering 3.
            if((1|(1<<(f%3))|(1<<((h-g)%3))|(1<<(h%3)))==7)continue;
            Window t{{},{},a,{},{},h};
            for(int j=0;j<343;j++){
                int x=P[j];
                if(x==a||x==a+f||x==b-g||x==b)t.mandatory.add(j);
                else if(x<a+f||x>b-g)t.outside.add(j);
            }
            if(t.outside.count()>K)continue;
            for(int j=0;j<(int)X.size();j++){
                int x=X[j];
                if(x==a||x==a+f||x==b-g||x==b)t.extraMust.add(j);
                if(x==a||x==b||(a+f<=x&&x<=b-g))t.inside.add(j);
            }
            assert(t.mandatory.count()+t.extraMust.count()==4);
            W.push_back(t);boundary=boundary|t.outside;
        }
#else
        Window t{{},{},a};
        for(int j=0;j<343;j++)if(P[j]<a||P[j]>a+2338)t.outside.add(j);
        if(t.outside.count()>K)continue;
        for(int j=0;j<(int)X.size();j++)if(a<=X[j]&&X[j]<=a+2338)t.inside.add(j);
        assert(!t.outside.w[1]&&!t.outside.w[2]&&!t.outside.w[3]&&!t.outside.w[4]);
        W.push_back(t);boundary=boundary|t.outside;
#endif
    }
#ifdef ENDS
    for(int h=2334;h<=2338;h+=2){
        int n=0;for(auto&w:W)if(w.diameter==h)n++;
        cout<<"diameter "<<h<<" windows "<<n<<endl;
    }
#endif
#ifdef TIGHTER
    // Each nonempty P column has a representative P index.
    for(auto&z:high){
        for(int j=0;j<(int)z.col.size();j++){
            const auto&c=z.col[j];
            if(!c.size){++z.freeCount;continue;}
            int t=-1;
            for(int i=0;i<343;i++)if(P[i]%z.p==c.r){
                t=i;
                if(!(boundary.w[i/64]&(1ull<<(i%64))))break;
            }
            assert(t>=0);
            z.repr.add(t);
            z.index[t]=j;
        }
    }
    for(auto&z:low)for(auto&c:z.col)for(auto&w:W)
        z.outsideMax=max(z.outsideMax,(c.del&w.outside).count());
#endif
    assert(low.size()<22);
    laws.resize(1u<<low.size());
    cout<<"K "<<K<<" split "<<cut<<" cutoff "<<capprime<<" first "<<left<<" last "<<right
        <<" windows "<<W.size()<<" extra universe "<<X.size()<<" forced";
    for(auto&z:fixeds)cout<<' '<<z.p;
    cout<<endl;
}
Law& law(unsigned s){
    auto& L=laws[s];
    if(L.ready)return L;
    ++computed;
    L.ready=true;
    Pool forbidden;
    for(unsigned i=0;i<low.size();i++)if(!(s&(1u<<i)))forbidden=forbidden|low[i].col[0].hits;
    for(int id=0;id<(int)W.size();id++){
        const auto&w=W[id];
#ifdef ENDS
        if((w.extraMust&forbidden).any())continue;
#endif
        Pool E=w.inside-forbidden;
        int net=min(E.count(),K)-w.outside.count();
        if(net<0)continue;
        // Discard contained windows for this switch pattern.
        bool dominated=false;
#ifndef ENDS
        for(const auto&prev:L.v)if(!(E-prev.open).any() && !(W[prev.id].outside-w.outside).any()){
            dominated=true;break;
        }
#endif
        if(!dominated){ L.v.push_back({id,net,E});L.best=max(L.best,net); }
    }
    sort(L.v.begin(),L.v.end(),[](auto&a,auto&b){return a.net>b.net;});
    return L;
}
void highcheck(int i,const Mask&D,int k,const Pool&E,int n){
    if((++highnodes&262143)==0)guard();
    for(;i<(int)high.size();i++){
        const auto&cols=high[i].col;
        if(!(cols[0].hits&E).any())continue;
        bool free=false;
#ifdef TIGHTER
        const auto&z=high[i];
        for(int j=1;j<z.freeCount;j++)if(!(cols[j].hits&E).any()){free=true;break;}
        for(int u=0;u<6&&!free;u++){
            for(Word a=z.repr.w[u]&D.w[u];a;a&=a-1){
                const auto&c=cols[z.index[64*u+__builtin_ctzll(a)]];
                if(!(c.del-D).any()&&!(c.hits&E).any()){free=true;break;}
            }
        }
#else
        for(int j=1;j<(int)cols.size();j++){
            auto&c=cols[j];
            if(!(c.del-D).any()&&!(c.hits&E).any()){free=true;break;}
        }
#endif
        if(free)continue;
        if(n==k)return;
        for(auto&c:cols){
#ifdef ENDS
            if((c.del&current->mandatory).any()||(c.hits&current->extraMust).any())continue;
#endif
            int d=k+(c.del-D).count();
            if(d>K||d>n)continue;
            Pool F=E-c.hits;
            int m=F.count();
            if(m<d)continue;
            highcheck(i+1,D|c.del,d,F,m);
        }
        return;
    }
    cout<<"POTENTIAL "<<k<<" "<<n<<endl;stats();exit(1);
}
int interior(const Mask&D,int k){
    return k-(D&boundary).count();
}
void dfs(unsigned start,const Mask&D,int k,unsigned s,const Pool&lost){
    if((++nodes&262143)==0)guard();
    int core=interior(D,k);
    const Law&L=law(s);
    if(core<=L.best)for(const auto&t:L.v){
        if(core>t.net)break;
        ++tests;
        const auto&b=W[t.id].outside;
        int shared=(D&b).count();
        if(k>t.net+shared)continue;
#ifdef ENDS
        current=&W[t.id];
        if((D&current->mandatory).any()||(lost&current->extraMust).any())continue;
#endif
        ++trials;
        int d=k+b.count()-shared;
        Pool E=t.open-lost;
        int n=E.count();
        if(d>n)continue;
        ++leaves;
        highcheck(0,D|b,d,E,n);
    }
    for(unsigned i=start;i<low.size();i++){
        unsigned tail=((1u<<low.size())-(1u<<i));
        int best=law(s|tail).best;
        if(core>best)break;
#ifdef TIGHTER
        // Maximum remaining slack over all optimistic windows for this suffix.
        int slack=-1;
        for(const auto&t:law(s|tail).v){
            if(core+slack>=t.net)break;
            const auto&b=W[t.id].outside;
            int shared=(D&b).count();
            if(k+slack>=t.net+shared)continue;
#ifdef ENDS
            if((D&W[t.id].mandatory).any()||(lost&W[t.id].extraMust).any())continue;
#endif
            int d=k+b.count()-shared;
            int r=min(K,(t.open-lost).count())-d;
            slack=max(slack,r);
        }
        if(slack<0)break;
        int common=0;
        for(unsigned a=s;a;a&=a-1)common+=1+1170/(low[i].p*low[__builtin_ctz(a)].p);
        const int maxsize=common+min(K-k,slack+low[i].outsideMax);
#endif
        const auto&cols=low[i].col;
        for(unsigned j=1;j<cols.size();j++){
#ifdef TIGHTER
            if(cols[j].size>maxsize)break;
#endif
            ++scans;
            const auto&c=cols[j];
            int d=k+(c.del-D).count();
            if(d>K)continue;
            Mask F=D|c.del;
            if(interior(F,d)>best)continue;
            dfs(i+1,F,d,s|(1u<<i),lost|c.hits);
        }
    }
}
int main(int argc,char**argv){
#ifdef ENDS
    assert(argc==6);
    only=atoi(argv[5]);
    assert(!only||only==2334||only==2336||only==2338);
#else
    assert(argc==5);
#endif
    K=atoi(argv[1]);cut=atoi(argv[2]);capprime=atoi(argv[3]);timeout=atoi(argv[4]);
#ifdef ENDS
    assert(1<=K&&K<=29&&cut<=83&&capprime>=cut&&capprime<=343);
#else
    assert(1<=K&&K<=22&&cut<=83&&capprime>=cut&&capprime<=343);
#endif
    init();dfs(0,Mask(),0,0,Pool());guard();stats();cout<<"EXCLUDED"<<endl;
}
