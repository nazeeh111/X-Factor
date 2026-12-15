// Read ports.txt on stdin. No pruning besides simplicity, exact loss count
// and testing the radius from the new vertex before other radius tests.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;
using U = uint64_t;
constexpr U bit(int i) {return U(1)<<i;}
constexpr U all = bit(42)-1;
U base[42], g[42];
int a[82],b[82],s[8];
U cuts,raw,legal,fullNew,fullAll;
bool radius(int v, U target) {
    U seen = bit(v), fresh = seen;
    for (int i=0;i<3;++i) {
        U next=0;
        for (U m=fresh;m;m&=m-1) next|=g[__builtin_ctzll(m)];
        fresh=next&~seen;
        seen|=fresh;
    }
    return seen==target;
}
void flip(int u,int v){g[u]^=bit(v);g[v]^=bit(u);}

void candidate(U C,int u=-1,int v=-1,int x=-1,int y=-1){
    ++raw;
    if(__builtin_popcountll(C)!=4) return;
    if(u>=0 && (u==v || (base[u]&bit(v)))) return;
    if(x>=0 && (x==y || (base[x]&bit(y)) ||
              (x==u&&y==v) || (x==v&&y==u))) return;
    ++legal;
    if(u>=0) flip(u,v);
    if(x>=0) flip(x,y);
    for(U m=C;m;m&=m-1) flip(41,__builtin_ctzll(m));
    if(radius(41,all)){
        ++fullNew;
        int i=0;
        while(i<41 && radius(i,all)) ++i;
        fullAll+=i==41;
    }
    for(U m=C;m;m&=m-1) flip(41,__builtin_ctzll(m));
    if(x>=0) flip(x,y);
    if(u>=0) flip(u,v);
}

template<int k>
void choose(int i=0,int j=0){
    if(j<k){
        for(int h=i;h<=82-(k-j);++h){
            s[2*j]=a[h]; s[2*j+1]=b[h];
            flip(a[h],b[h]); choose<k>(h+1,j+1); flip(a[h],b[h]);
        }
        return;
    }
    ++cuts;
    for(int p=0;p<2*k;++p)for(int q=p+1;q<2*k;++q)
    for(int r=q+1;r<2*k;++r)for(int t=r+1;t<2*k;++t){
        U C=bit(s[p])|bit(s[q])|bit(s[r])|bit(s[t]);
        int rest[4],l=0;
        for(int i=0;i<2*k;++i)if(i!=p&&i!=q&&i!=r&&i!=t)rest[l++]=s[i];
        if constexpr(k==2)candidate(C);
        if constexpr(k==3)candidate(C,rest[0],rest[1]);
        if constexpr(k==4) {
            candidate(C,rest[0],rest[1],rest[2],rest[3]);
            candidate(C,rest[0],rest[2],rest[1],rest[3]);
            candidate(C,rest[0],rest[3],rest[1],rest[2]);
        }
    }
}
template<int k>
void test(){
    cuts=raw=legal=fullNew=fullAll=0;
    choose<k>();
    cout<<"k="<<k<<" cuts="<<cuts<<" labelled="<<raw
        <<" simple_exact="<<legal<<" radius_new="<<fullNew
        <<" diameter_all="<<fullAll<<endl;
}
int main(){
    for(int i=0;i<82;++i){
        if(!(cin>>a[i]>>b[i])) abort();
        assert(0<=a[i]&&a[i]<b[i]&&b[i]<41&&!(g[a[i]]&bit(b[i])));
        flip(a[i],b[i]);
    }
    int extra;
    assert(!(cin>>extra));
    for(int i=0;i<41;++i){
        assert(__builtin_popcountll(g[i])==4 && radius(i,bit(41)-1));
        base[i]=g[i];
    }
    test<2>(); test<3>(); test<4>();
}
