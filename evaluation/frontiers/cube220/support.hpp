#pragma once
#include "small.hpp"

// Bounds using the first three axes of a seven-face and their
// complementary four axes. The two tables use all 4-cube masks.
namespace supplement {
namespace three {
constexpr int n=6;
constexpr int wt[n]={1,2,1,1,1,0};
constexpr int cost[n]={0,1,1,2,4,1};
using Score=array<int16_t,n>;
Score best[65536];
void setup(){
    for(int z=0;z<65536;z++){
        int a=z&255,b=z>>8,j=a&b,h=b&~a;
        auto &dest=best[z];dest.fill(-9000);
        U inside;
        if(forest(U(z),adj[4],inside)){
            int e=0;for(int i=0;i<3;i++)e+=edges(U(h),i);
            U near=0;for(int m=j;m;m&=m-1)near|=adj[3][first(U(m))];
            int free=size(U(h)&~near);
            for(int i=0;i<n;i++)dest[i]=wt[i]*e+cost[i]*free;
        }
        for(int rest=h;rest;rest&=rest-1){
            auto &row=best[z^((rest&-rest)<<8)];
            for(int i=0;i<n;i++)dest[i]=max(dest[i],row[i]);
        }
    }
}
struct Bound {
    // Each free vertex has an optional coefficient. Keep the strongest
    // of the five edge upper bounds throughout the current branch.
    int mode=0,index[16],need,shift,room;
    bool reset(W A,W U,W single,W J,int budget,const array<int,7>& counts,int v){
        int sum=0,s[n]={},t=size(J);
        W touch=0;
        need=0;
        for(int i=0;i<3;i++){
            touch|=flip(J,i);sum+=counts[i];need+=max(0,t-counts[i]);
        }
        need-=t;
        shift=2*t+sum+2*(128-v)/3;
        // Contacts paid for by high-direction crossings may be
        // omitted when charging at most t low edges separately.
        W pool=U|J|(single&touch);
        for(int j=0;j<16;j++){
            index[j]=int((A>>(8*j))&255)+(int((pool>>(8*j))&255)<<8);
            for(int i=0;i<n;i++)s[i]+=best[index[j]][i];
        }
        int freeMin=size(U)-budget;
        for(int i=0;i<n;i++)s[i]-=cost[i]*freeMin;
        if(s[n-1]<0)return false;
        mode=0;room=s[0];
        for(int i=1;i<n-1;i++)if(s[i]*wt[mode]<room*wt[i]){
            mode=i;room=s[i];
        }
        return room>=need*wt[mode];
    }
    bool passes(int k)const{return room>=max(need,k-shift)*wt[mode];}
    inline int drop(int p){
        int& key=index[p>>3];int old=key;
        key^=1<<(8+(p&7));
        int delta=best[key][mode]-best[old][mode];
        room+=delta;
        return delta;
    }
    inline void restore(int p,int delta){
        room-=delta;index[p>>3]^=1<<(8+(p&7));
    }
};
}

// In each high 4-face the free mask can retain at most its maximum
// induced linear-forest cardinality, independent of the other faces.
int cardinality[65536];
void setup(){
    three::setup();
    for(int m=0;m<65536;m++){
        U inner;
        if(forest(U(m),adj[4],inner))cardinality[m]=size(U(m));
        else for(int z=m;z;z&=z-1)cardinality[m]=max(cardinality[m],cardinality[m^(z&-z)]);
    }
}
struct Frame{
    int code[8],delta;
    void choose(W s,int target){
        // Move the three low bits into positions 4, 5 and 6.
        for(int i=0;i<3;i++)s=first_layer::interchange(s,i,i+4);
        delta=-target;
        for(int j=0;j<8;j++){
            code[j]=int((s>>(16*j))&65535);
            delta+=cardinality[code[j]];
        }
    }
    int drop(int p){
        int& word=code[p&7];int old=word;
        int position=(p&8)|(p>>4);
        word^=1<<position;
        int change=cardinality[word]-cardinality[old];
        delta+=change;
        return change;
    }
    void restore(int p,int change){
        code[p&7]^=1<<((p&8)|(p>>4));delta-=change;
    }
};

}
