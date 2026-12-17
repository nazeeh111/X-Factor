// Search for an admissible 343-set of span <= 2338 within R exchanges of P.
#include <algorithm>
#include <cassert>
#include <bitset>
#include <ctime>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <set>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=343;
using Core=bitset<N>;
using Extra=bitset<256>;
int P[N];
vector<int> O,Q;
struct Cell { Core c; Extra x; };
struct Table {int p; vector<Cell> a;};
vector<Table> sieve;
int R;
Core lockedC;
Extra lockedX;
long long nodes[N],total,limit;
int rem(int x,int p){return (x%p+p)%p;}
void rows(){
    // Check both possible extensions of every published representative.
    ifstream input("support/optimal342.txt");
    string line;
    set<vector<int>> rows;
    while(getline(input,line)){
        istringstream in(line);
        vector<int> row;
        int v;
        while(in>>v)row.push_back(v);
        if(row.empty())continue;
        assert(row.size()==342 && row[0]==0 && row.back()==2328);
        for(size_t j=1;j<row.size();++j)assert(row[j]>row[j-1]);
        rows.insert(row);
        for(int p:Q){
            set<int> h;
            for(int x:row)h.insert(x%p);
            assert(int(h.size())<p);
        }
        for(int D:{2334,2336,2338})for(int end:{2328-D,D}){
            bool full=false;
            for(int p:Q){
                set<int> h;
                for(int x:row)h.insert(x%p);
                h.insert(rem(end,p));
                if(int(h.size())==p)full=true;
            }
            assert(full);
        }
    }
    assert(rows.size()==16);
    cout<<"16 distinct rows checked, 96 endpoint extensions excluded"<<endl;
}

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
            if(l+m<=spare && (v.c&lockedC).none() && (v.x&lockedX).none()){ choices[length]=k;cost[length++]=l; }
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
    rows();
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
    int placements=0;
    for(int D:{2334,2336,2338}){
      for(int s=max(lo,start);s<=min(hi,end);++s)if(good(s)&&good(s+D)){
        int t=s+D;
        vector<int> left,right;
        for(int g=2;g<D-2328;g+=2){
            if(good(s+g))left.push_back(s+g);
            if(good(t-g))right.push_back(t-g);
        }
        if(left.empty()||right.empty())continue;
        Core C;Extra X;
        for(int i=0;i<N;++i)if(P[i]>=s&&P[i]<=t)C.set(i);
        for(size_t i=0;i<O.size();++i)if(O[i]>=s&&O[i]<=t)X.set(i);
        if(N-int(C.count())>R || C.count()+X.count()<N)continue;
        lockedC.reset();lockedX.reset();
        auto lock=[](int x){
            if(binary_search(P,P+N,x))lockedC.set(lower_bound(P,P+N,x)-P);
            else {assert(binary_search(O.begin(),O.end(),x));lockedX.set(lower_bound(O.begin(),O.end(),x)-O.begin());}
        };
        lock(s);lock(t);
        if(left.size()==1)lock(left[0]);
        if(right.size()==1)lock(right[0]);
        auto prev=total;
        ++placements;
        stop=rec(0,C,X,N-int(C.count()));
        cout<<D<<" "<<s<<" "<<N-C.count()<<" "<<X.count()<<" "<<total-prev<<" "<<total<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(stop)break;
      }
      if(stop)break;
    }
    cout<<"placements "<<placements<<endl;
    for(size_t i=0;i<sieve.size();++i)cout<<sieve[i].p<<"="<<nodes[i]<<" ";
    cout<<endl;
    if(!stop)cout<<"finished R="<<R<<endl;
    return stop;
}
