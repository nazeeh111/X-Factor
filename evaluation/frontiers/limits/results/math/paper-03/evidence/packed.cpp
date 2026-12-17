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
    U l=0,h=0;
    void put(int j) {assert(j<128); (j<64?l:h)|=U(1)<<(j%64);}
    int n() const {return __builtin_popcountll(l)+__builtin_popcountll(h);}
    bool hit(Add b) const {return (l&b.l)||(h&b.h);}
    Add minus(Add b) const {return {l&~b.l,h&~b.h};}
};
struct Cl {
    Bits t;
    Add z;
    int cost=0;
    int where[32]={};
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
// The points of D occupy the first d entries of used.
// Each byte in base holds the P count of a residue.
// Each byte of a child histogram counts P entries outside D.
// Subtracting one for a deleted member cannot borrow from another byte.
struct Packed {
    U base[43]={};
    unsigned char word[343]={};
    U decrement[343]={};
    int words;
};
Packed pk[344];
int used[343];
int nextpoint(int d,const Cl &c){
    for(int k=0;k<c.cost;k++){
        int y=c.where[k],i=0;
        for(;i<d;i++)if(used[i]==y)break;
        if(i==d)used[d++]=y;
    }
    return d;
}
void prepare(){
    for(auto &v:ps){
        auto &b=pk[v.p]; b.words=(v.p+7)/8;
        for(int r=0;r<b.words*8;r++) {
            int shift=8*(r%8);
            if(r>=v.p){b.base[r/8]|=U(100)<<shift;continue;}
            auto &c=v.a[r];
            b.base[r/8]|=U(c.cost)<<shift;
            for(int i=0;i<c.cost;i++){
                int y=c.where[i];
                b.word[y]=r/8;b.decrement[y]=U(1)<<shift;
            }
        }
    }
}
void solve(int j,int d,Add A) {
    if(A.n()<d)return;
    if(j==(int)ps.size()){
        cout<<"SURVIVING BRANCH at "<<d<<" available "<<A.n()<<endl;
        for(int i=0;i<d;i++)cout<<P[used[i]]<<" ";
        cout<<"\n";
        for(int i=0;i<(int)Z.size();i++)if((i<64?A.l:A.h)>>(i%64)&1)cout<<Z[i]<<" ";
        cout<<endl;
        exit(1);
    }
    auto &v=ps[j];
    visits[v.p]++;
    if(!A.hit(v.a.front().z)){solve(j+1,d,A);return;}
    if(v.a[1].cost==0){
        for(auto &c:v.a){
            if(c.cost)break;
            if(!A.hit(c.z)){solve(j+1,d,A);return;}
        }
    }
    const auto &b=pk[v.p];
    int cap=min(R,A.n());
    U x[43];copy_n(b.base,b.words,x);
    for(int i=0;i<d;i++){int y=used[i];x[b.word[y]]-=b.decrement[y];}
    // Byte high bit is clear after subtraction iff count <= cap-d.
    U offset=U(0x0101010101010101)*(127-(cap-d));
    for(int w=0;w<b.words;w++){
        U z=~(x[w]+offset)&U(0x8080808080808080);
        while(z){
            int k=__builtin_ctzll(z)/8;
            z&=z-1;
            auto &c=v.a[8*w+k];
            int n=d+int((x[w]>>(8*k))&255);
            Add a=A.minus(c.z);
            if(a.n()<n)continue;
            branches++;
            if(n==d)solve(j+1,d,a);
            else {
                int end=nextpoint(d,c);
                assert(end==n);
                solve(j+1,n,a);
            }
            if(n==d&&!A.hit(c.z))return;
        }
    }
}
int mod(int x,int p){return (x%p+p)%p;}
int main(int argc,char**argv){
    assert(argc==2);
    R=atoi(argv[1]);assert(R>=1&&R<=19);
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
            c.t.put(i); assert(c.cost<32); c.where[c.cost++]=i;
        }
        for(int i=0;i<(int)Z.size();i++)v.a[mod(Z[i],p)].z.put(i);
        stable_sort(v.a.begin(),v.a.end(),[](const Cl&a,const Cl&b){return a.cost<b.cost;});
        bool automatic=false;
        for(auto &c:v.a)if(!c.cost&&!c.z.n())automatic=true;
        if(!automatic)ps.push_back(v);
    }
    cout<<"radius "<<R<<" outside "<<Z.size()<<" constraints";
    for(auto &v:ps)cout<<" "<<v.p;
    cout<<endl;
    prepare();
    for(int s:{-1,1})for(int t=1;t<=R;t++){
        Bits D;
        for(int i=0;i<t;i++)used[i]=s<0?342-i:i;
        int lo=s<0?P[342-t]-2338:P[t-1]+2;
        int hi=s<0?P[343-t]-2:P[t]+2338;
        Add A;
        for(int i=0;i<(int)Z.size();i++)if(Z[i]>=lo&&Z[i]<=hi)A.put(i);
        solve(0,t,A);
        cout<<s*t<<" "<<lo<<" "<<hi<<" "<<A.n()<<" time "<<now()<<" branches "<<branches<<endl;
    }
    for(auto&v:ps)cout<<v.p<<" "<<visits[v.p]<<"\n";
    cout<<"EXCLUDED through "<<R<<endl;
}
