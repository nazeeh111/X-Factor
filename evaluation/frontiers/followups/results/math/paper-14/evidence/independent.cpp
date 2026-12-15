// A check by direct additive closure and pair sums, independent of finite.cpp.
// Cross-checks residue counts and several intermediate identities.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <numeric>
using namespace std;
namespace {
constexpr int B=256;
struct Result { bool ok; int L,D,E; };
struct Input { int m,a,b,c; };
[[noreturn]] void fail(const char *msg, Input t) {
    cerr<<msg<<" at "<<t.m<<" "<<t.a<<" "<<t.b<<" "<<t.c<<'\n';
    exit(1);
}

Result direct(Input t) {
    const auto [m,a,b,c]=t;
    bitset<2*B> left,sums;
    left[0]=1;
    for(int z=1;z<c;++z)
        left[z]=(z>=m && left[z-m]) || (z>=a && left[z-a]) || (z>=b && left[z-b]);
    if(left[c-1]) return {};
    const int L=int(left.count());
    left[0]=0;
    for(int z=m;z<c;++z) if(left[z]) sums|=left<<z;
    bitset<2*B> primitives=left & ~sums;
    if(primitives.count()!=3 || !primitives[m] || !primitives[a] || !primitives[b]) return {};
    int D=0;
    for(int z=c;z<c+m;++z) D+=sums[z];
    const int q=(c+m-1)/m;
    return {true,L,D,3*L-q*D+q*m-c};
}

void verify(Input t, Result value) {
    const auto [m,a,b,c]=t;
    const int q=(c+m-1)/m, r=q*m-c, d=a-m;
    // Direct residue enumeration with least-i tie breaking.
    array<int,B> least,first{},second{},N{},n{},last{};
    least.fill(c+m);
    int K=0;
    for(int i=0;i*a<c+m;++i) for(int j=0;i*a+j*b<c+m;++j) {
        int z=i*a+j*b,v=z%m;
        if(z<least[v]) { least[v]=z; first[v]=i; second[v]=j; }
        ++N[j];
        K=max(K,j+1);
    }
    bool valid=least[(c-1)%m]>=c && a%m!=0;
    for(int i=0;i*a<=b;++i) if((b-i*a)%m==0) valid=false;
    if(valid!=value.ok) fail("Eligibility mismatch",t);
    if(!valid) return;
    int L=0,D=0,sum_i=0;
    for(int v=0;v<m;++v) if(least[v]<c+m) {
        int i=first[v],j=second[v];
        ++D; L+=q-(r+least[v])/m;
        ++n[j]; last[i]=max(last[i],j); sum_i+=i;
    }
    if(L!=value.L || D!=value.D || value.E!=3*L-q*D+r) fail("Count mismatch",t);
    const int I=n[0]-1,H=L-sum_i;
    int top=0,extra=0;
    for(int i=0;i<=I;++i) {
        int end=r+i*a+last[i]*b;
        top+=(last[i]+1)*(q-end/m);
        for(int j=0;j<=last[i];++j) {
            int z=i*a+j*b;
            if(least[z%m]!=z || first[z%m]!=i) fail("Downset error",t);
            int f=r+d*i+(end%m)-(r+z)%m;
            extra+=(f<0?-1:f/m);
        }
    }
    if(value.E!=r+H+top-extra || extra>r+d*I) fail("Column identity",t);
    int F=0,full=0,correction=0;
    for(int j=0;j<K;++j) {
        int u=N[j]-n[j];
        F+=n[j]*(6*N[j]-3-2*q-3*n[j])/2;
        full+=N[j]*(3*N[j]-3-2*q)/2;
        correction+=u*(2*q-3*(u-1))/2;
        if(H+top<d*I && d<=6) {
            if(j==0 && n[0]*u>=d*I) fail("First row bound",t);
            if(j>0 && u*(2*N[j]+2*j-u-1)>=2*d*I) fail("Row bound",t);
        }
    }
    if(F>value.E-r || F!=full+correction) fail("Row formula",t);
    if(r+d*(q+1)<=a) {
        // Formula (8), calculated from all ordered pairs.
        auto f=[u=b-a,v=r+d*(q+1),w=b](int k) { return (u*k+v)/w; };
        int pairs=0;
        for(int u=1;u<=q;++u)
            for(int v=1;u+v<=q+1;++v) pairs+=f(u+v)-f(u)-f(v);
        if(pairs!=full) fail("Skipped rows",t);
    }
}
}

int main() {
    for(Input t:{Input{6,7,13,30}, Input{6,12,13,24}, Input{9,11,13,34}}) {
        Result v=direct(t);
        if(v.ok) fail("Accepted invalid input",t);
        verify(t,v);
    }
    for(Input t:{Input{19,26,27,90},Input{14,16,20,66}}) {
        Result v=direct(t);
        if(!v.ok) fail("Rejected valid control",t);
        verify(t,v);
        if(t.m==19 && (v.L!=23 || v.D!=15 || v.E!=-1)) fail("Gap-seven control",t);
        cout<<"control "<<t.m<<" "<<t.a<<" "<<t.b<<" "<<t.c
            <<" L "<<v.L<<" D "<<v.D<<" E "<<v.E<<'\n';
    }
    long long attempts=0,valid=0,deep=0,noncoprime=0,unaligned=0;
    int per_gap[7]={},min_deep=numeric_limits<int>::max();
    for(int c=1;c<=B;++c) {
        for(int m=2;m<c;++m) for(int a=m+1;a<=m+6 && a<c;++a) for(int b=a+1;b<c;++b) {
            Input t{m,a,b,c};
            Result v=direct(t);
            verify(t,v);
            ++attempts;
            if(!v.ok) continue;
            ++valid;
            ++per_gap[a-m];
            if(c>3*m) { ++deep; min_deep=min(min_deep,v.E); }
            if(gcd(gcd(m,a),b)>1) ++noncoprime;
            if(c%m) ++unaligned;
            if(v.E<0) fail("Negative eligible tuple",t);
        }
        if(c==80 || c==128 || c==200 || c==B) {
            cout<<"through "<<c<<" attempted "<<attempts<<" eligible "<<valid
                <<" depth_ge_4 "<<deep<<" min_deep "<<min_deep
                <<" gcd_gt_1 "<<noncoprime<<" c_mod_m_nonzero "<<unaligned<<'\n';
            cout<<"by gap";
            for(int d=1;d<=6;++d) cout<<" "<<per_gap[d];
            cout<<'\n';
        }
    }
    cout<<"All comparisons passed.\n";
}
