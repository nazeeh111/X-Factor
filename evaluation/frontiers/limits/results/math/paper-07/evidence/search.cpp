// Search for an admissible 343-set of span <= 2338 within R exchanges of P.
#include <algorithm>
#include <cassert>
#include <bitset>
#include <ctime>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=343;
using Core=bitset<N>;
using Extra=bitset<128>;
int P[N];
vector<int> O,Q;
struct Cell { Core c; Extra x; };
struct Table {int p; vector<Cell> a;};
vector<Table> sieve;
int R;
long long nodes[N],total,limit;
int rem(int x,int p){return (x%p+p)%p;}
bool rec(int j,const Core& C,Extra X,int d){
    if(++total>limit) {cout<<"capped at "<<limit<<endl;return true;}
    ++nodes[j];
    int spare=int(X.count())-d;
    for(;j<(int)sieve.size();++j){
        auto& A=sieve[j].a;
        int p=sieve[j].p;
        // A is in nondecreasing order of original core population.
        if((X&A[0].x).none() && (C&A[0].c).none()) continue;
        int choices[343],cost[343],length=0;
        bool sat=false;
        for(int k=0;k<p;++k){
            const auto &v=A[k];
            int l=(C & v.c).count();
            if(l>R-d || l>spare) continue;
            int m=(X & v.x).count();
            if(l+m==0){sat=true;break;}
            if(l+m<=spare){ choices[length]=k;cost[length++]=l; }
        }
        if(sat)continue;
        if(length==1 && cost[0]==0){
           X&=~A[choices[0]].x;
           spare=int(X.count())-d;
           continue;
        }
        for(int k=0;k<length;++k){
            auto&v=A[choices[k]];
            if(rec(j+1,C&~v.c,X&~v.x,d+cost[k]))return true;
        }
        return false;
    }
    cout<<"candidate d="<<d<<", spare="<<spare<<endl;
    for(int i=0;i<N;++i) if(C[i])cout<<P[i]<<' ';
    for(size_t i=0;i<O.size();++i)if(X[i])cout<<O[i]<<' ';
    cout<<endl;
    return true;
}
int main(int argc,char**argv){
    assert(argc==5);
    R=atoi(argv[1]);limit=atoll(argv[2]);int start=atoi(argv[3]),end=atoi(argv[4]);
    ifstream f("support/engelsma.txt");
    for(int i=0;i<N;++i){if(!(f>>P[i]))abort();if(i)assert(P[i]>P[i-1]);}
    int z;assert(!(f>>z));assert(P[0]==0&&P[N-1]==2340);
    vector<int> uniq(N+1,-1);
    for(int p=2;p<=N;++p){
        bool prime=true;
        for(int a=2;a*a<=p;++a)if(p%a==0)prime=false;
        if(!prime)continue;
        Q.push_back(p);
        vector<int> h(p);
        for(int x:P)++h[rem(x,p)];
        assert(count(h.begin(),h.end(),0)>0);
        if(count(h.begin(),h.end(),0)==1 && all_of(h.begin(),h.end(),[](int n){return n==0||n>R;}))
           uniq[p]=find(h.begin(),h.end(),0)-h.begin();
    }
    cout<<"P verified "<<N<<" terms, span 2340, "<<Q.size()<<" primes\n";
    int lo=P[N-1-R]-2338,hi=P[R];
    auto good=[&](int x){for(int p:Q) if(rem(x,p)==uniq[p])return false;return true;};
    for(int x=lo;x<=hi+2338;++x)
        if(good(x)&&!binary_search(P,P+N,x))O.push_back(x);
    cout<<"range "<<lo<<" to "<<hi<<" extra "<<O.size()<<endl;
    assert(O.size()<=Extra().size());
    for(int p:Q)if(uniq[p]<0){
        Table t; t.p=p;t.a.resize(p);
        for(int i=0;i<N;++i)t.a[rem(P[i],p)].c.set(i);
        for(size_t i=0;i<O.size();++i)t.a[rem(O[i],p)].x.set(i);
        stable_sort(t.a.begin(),t.a.end(),[](const Cell&a,const Cell&b){return a.c.count()<b.c.count();});
        if(none_of(t.a.begin(),t.a.end(),[](const Cell&v){return v.c.none()&&v.x.none();}))sieve.push_back(t);
    }
    bool stop=false;
    for(int s=max(lo,start);s<=min(hi,end);++s)if(good(s)){
        Core C;Extra X;
        for(int i=0;i<N;++i)if(P[i]>=s&&P[i]<=s+2338)C.set(i);
        for(size_t i=0;i<O.size();++i)if(O[i]>=s&&O[i]<=s+2338)X.set(i);
        auto prev=total;
        stop=rec(0,C,X,N-int(C.count()));
        cout<<s<<" "<<N-C.count()<<" "<<X.count()<<" "<<total-prev<<" "<<total<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(stop)break;
    }
    for(size_t i=0;i<sieve.size();++i)cout<<sieve[i].p<<"="<<nodes[i]<<" ";
    cout<<endl;
    if(!stop)cout<<"finished R="<<R<<endl;
    return stop;
}
