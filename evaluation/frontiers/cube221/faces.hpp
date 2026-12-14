#pragma once
#include "small.hpp"

// A parallel five-face has four Q3 parts A, B, C, D in that order.
// The next two label bits correspond to the inner and outer cuts.
// In a table index, a single base-six digit records the local state
//   2 * [A] + [B allowed] + 2 * [C requested on A].
// Membership in B on A is fixed. Other B positions may be dropped.
// Dropping a requested C position costs three score units.
namespace prism {
constexpr int count=1679616; // 6^8
int16_t M[count];
int g[256];
void setup(){
    int edge[256]={};
    for(int v=1;v<256;v++)g[v]=6*g[v>>1]+(v&1);
    for(int v=0;v<256;v++)for(int i=0;i<3;i++)edge[v]+=edges(U(v),i);
    std::fill(M,M+count,int16_t(-9999));
    U found=0;
    for(auto &ll:four)for(auto l:ll)for(auto &rr:four)for(auto r:rr){
        if((l.s&r.inner)|(r.s&l.inner))continue;
        U inner=0;
        if(!forest(U(l.s)|(U(r.s)<<16),adj[5],inner))continue;
        ++found;
        int a=l.s&255,b=l.s>>8,c=r.s&255,d=r.s>>8;
        int y=size(U(c&d)),w=edge[b]+edge[c]+edge[d],k=size(U(l.s&r.s));
        int code=2*g[a]+g[b]+2*g[a&c];
        int value=2*(y+w-k)+4*size(U(b));
        M[code]=max<int>(M[code],value);
    }
    // Independent choices at successive base-six places.
    for(int z=1;z<count;z*=6)for(int x=0;x<count;x+=6*z)for(int y=x;y<x+z;y++){
        M[y+z]=max(M[y],M[y+z]);
        for(int u:{4,5})M[y+u*z]=max<int>(M[y+u*z],M[y+(u-2)*z]-3);
    }
    cout<<"Q5 all forests="<<found<<" weighted entries="<<count
        <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
}
}
