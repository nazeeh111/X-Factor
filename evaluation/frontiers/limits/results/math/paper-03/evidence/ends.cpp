#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <ctime>
#include <vector>
using namespace std;
using U = uint64_t;
struct Bits {
    U a[6]={};
    void put(int j){a[j/64]|=U(1)<<(j%64);}
};
struct Add {
    U a[6]={};
    void put(int j){assert(j<384);a[j/64]|=U(1)<<(j%64);}
    int n()const{int k=0;for(U x:a)k+=__builtin_popcountll(x);return k;}
    bool hit(const Add &b)const{for(int i=0;i<6;i++)if(a[i]&b.a[i])return true;return false;}
    Add minus(const Add &b)const{Add t;for(int i=0;i<6;i++)t.a[i]=a[i]&~b.a[i];return t;}
};
struct Cl {
    int r; bool required=false;
    Bits t;
    Add z;
    int cost=0;
    int where[64]={};
    int diff(const Bits &D) const {
        int m=cost;
        for(int i=0;i<cost;i++)m-=(D.a[where[i]/64]>>(where[i]%64))&1;
        return m;
    }
    Bits more(const Bits &D) const {
        Bits b;
        for(int i=0;i<6;i++)b.a[i]=D.a[i]|t.a[i];
        return b;
    }
};
struct Prime { int p; vector<Cl> a; };
vector<Prime> ps;
vector<int> P,Z;
int R;
uint64_t visits[400]={},leaves=0,branches=0;
double now(){return double(clock())/CLOCKS_PER_SEC;}
void solve(int j,const Bits &D,int d,Add A) {
    if(A.n()<d)return;
    if(j==(int)ps.size()){
        cout<<"FAIL at "<<d<<" available "<<A.n()<<endl;
        for(int i=0;i<343;i++)if(D.a[i/64]>>(i%64)&1)cout<<P[i]<<" ";
        cout<<"\n";
        for(int i=0;i<(int)Z.size();i++)if(A.a[i/64]>>(i%64)&1)cout<<Z[i]<<" ";
        cout<<endl;
        exit(1);
    }
    auto &v=ps[j];
    visits[v.p]++;
    auto &z=v.a.front();
    if(!A.hit(z.z)){solve(j+1,D,d,A);return;}
    if(v.a[1].cost==0){
        for(auto &c:v.a){
            if(c.cost)break;
            if(!A.hit(c.z)){solve(j+1,D,d,A);return;}
        }
    }
    int cap=min(R,A.n());
    for(auto &c:v.a) {
        if(c.cost>cap)break;
        if(c.required)continue;
        int n=d+c.diff(D);
        if(n>cap)continue;
        Add a=A.minus(c.z);
        if(a.n()<n)continue;
        branches++;
        if(branches>3000000){cout<<"branch budget reached"<<endl;exit(2);}
        if(n==d)solve(j+1,D,d,a);
        else solve(j+1,c.more(D),n,a);
        if(n==d&&!A.hit(c.z))return;
    }
}
int mod(int x,int p){return (x%p+p)%p;}
int main(int argc,char**argv){
    assert(argc==2);
    R=atoi(argv[1]);assert(R>=1&&R<=42);
    ifstream f("support/engelsma.txt");
    int x;
    while(f>>x)P.push_back(x);
    assert(P.size()==343&&P.front()==0&&P.back()==2340&&is_sorted(P.begin(),P.end())&&adjacent_find(P.begin(),P.end())==P.end());
    vector<int> primes;
    for(int p=2;p<=343;p++){
        bool prime=true;
        for(int q:primes)if(p%q==0)prime=false;
        if(prime)primes.push_back(p);
    }
    vector<pair<int,int>> fixed;
    for(int p:primes){
        vector<int> m(p);
        for(int y:P)m[y%p]++;
        auto sorted=m;sort(sorted.begin(),sorted.end());
        assert(sorted.front()==0);
        if(sorted[1]>R)fixed.push_back({p,int(find(m.begin(),m.end(),0)-m.begin())});
    }
    assert(fixed.front().first==2);
    for(x=P[342-R]-2338;x<=P[R]+2338;x+=2){
        if(binary_search(P.begin(),P.end(),x))continue;
        bool ok=true;
        for(auto pr:fixed)if(mod(x,pr.first)==pr.second)ok=false;
        if(ok)Z.push_back(x);
    }
    for(int p:primes){
        if(find_if(fixed.begin(),fixed.end(),[p](auto pr){return pr.first==p;})!=fixed.end())continue;
        Prime v{p,vector<Cl>(p)};
        for(int i=0;i<343;i++){
            auto &c=v.a[P[i]%p];
            c.t.put(i); assert(c.cost<64); c.where[c.cost++]=i;
        }
        for(int i=0;i<(int)Z.size();i++)v.a[mod(Z[i],p)].z.put(i);
        for(int i=0;i<p;i++)v.a[i].r=i;
        stable_sort(v.a.begin(),v.a.end(),[](const Cl&a,const Cl&b){return a.cost<b.cost;});
        bool automatic=false;
        for(auto &c:v.a)if(!c.cost&&!c.z.n())automatic=true;
        if(!automatic)ps.push_back(v);
    }
    cout<<"radius "<<R<<" outside "<<Z.size()<<" constraints";
    for(auto &v:ps)cout<<" "<<v.p;
    cout<<endl;
    for(int W:{2334,2336,2338}){
        int tested=0;
        branches=0;
        for(int l=P[342-R]-W;l<=P[R];l+=2)
        for(int g=2;g<W-2328;g+=2)for(int h=2;h<W-2328;h+=2){
            int u=l+W;
            int must[]={l,l+g,u-h,u};
            bool possible=true;
            for(int y:must)for(auto pr:fixed)if(mod(y,pr.first)==pr.second)possible=false;
            if(!possible)continue;
            auto okay=[&](int y){return y==l||y==u||(y>=l+g&&y<=u-h);};
            Bits D; int d=0;
            for(int i=0;i<343;i++)if(!okay(P[i])){D.put(i);d++;}
            if(d>R)continue;
            Add A;
            for(int i=0;i<(int)Z.size();i++)if(okay(Z[i]))A.put(i);
            for(auto &v:ps)for(auto &c:v.a){
                c.required=false;
                for(int y:must)if(mod(y,v.p)==c.r)c.required=true;
            }
            sort(ps.begin(),ps.end(),[](const Prime&a,const Prime&b){
                if(a.a[0].required!=b.a[0].required)return a.a[0].required;
                return a.p<b.p;
            });
            cout<<"tested "<<W<<" "<<l<<" "<<g<<" "<<h<<" after "<<branches<<endl;
            tested++;
            solve(0,D,d,A);
        }
        cout<<"EXCLUDED "<<W<<" radius "<<R<<" initial cases "<<tested<<" branches "<<branches<<" time "<<now()<<endl;
    }
}
