// Second test for k=5. Enumerate the new node's contacts via labelled
// stubs first. Use conservative radius bounds before trying pairings.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Mask=uint64_t;
constexpr Mask bit(int u){return Mask(1)<<u;}
constexpr Mask Z=bit(41), OLD=Z-1;
int count(Mask m){return __builtin_popcountll(m);}
int first(Mask m){return __builtin_ctzll(m);}
Mask base[42],h[42],masks[82];
int U[82],V[82];
vector<Mask> hit[82];
long long cuts,screened,stars,tried,valid;
int stubs[10],deletions[5];
struct Star{int pick[4],rest[6];};
vector<Star> sets;
void toggle(int x,int y){h[x]^=bit(y);h[y]^=bit(x);}
Mask expand(Mask set) {
    Mask out=set;
    for(;set;set&=set-1)out|=h[first(set)];
    return out;
}
bool allclose(){
    for(int v=41;v>=0;--v){
        Mask s=h[v]|bit(v);
        if(expand(expand(s))!=OLD+Z)return false;
    }
    return true;
}
void pairup(int *p,int n){
    if(!n){
        ++tried;
        valid+=allclose();
        return;
    }
    int a=p[n-1];
    for(int i=0;i<n-1;++i){
        int b=p[i];
        if(a==b || ((base[a]|h[a])&bit(b))) continue;
        swap(p[i],p[n-2]);
        toggle(a,b);
        pairup(p,n-2);
        toggle(a,b);
        swap(p[i],p[n-2]);
    }
}
void inspect(Mask S) {
    ++cuts;
    for(int e:deletions)for(Mask m:hit[e])if(!(S&m))return;
    ++screened;
    Mask multi=0,seen=0,ball[10];
    for(int i=0;i<5;++i){
        int e=deletions[i];
        toggle(U[e],V[e]);
        stubs[2*i]=U[e]; stubs[2*i+1]=V[e];
        multi|=seen&masks[e]; seen|=masks[e];
    }
    for(int i=0;i<10;++i)ball[i]=expand(h[stubs[i]]|bit(stubs[i]));
    for(const Star &s:sets){
        Mask C=0,R=0;
        for(int i:s.pick){C|=bit(stubs[i]);R|=ball[i];}
        if(count(C)<4)continue;
        Mask B=OLD^R;
        if(!(C&multi)){
            // No star contact can receive a rewire. At most 3 more
            // vertices, all at rewire endpoints, could enter the ball.
            if((B&~S)||count(B)>3)continue;
        }else {
            int extras=0;
            for(int i:s.rest)extras+=bool(C&bit(stubs[i]));
            // Each rewire touching C can add at most 4 vertices, each
            // other rewire at most one not also covered by those 4.
            if(count(B)>3+3*min(extras,3))continue;
            if(B&~expand(S))continue;
        }
        ++stars;
        int p[6];
        for(int i=0;i<6;++i)p[i]=stubs[s.rest[i]];
        for(int i:s.pick)toggle(41,stubs[i]);
        pairup(p,6);
        for(int i:s.pick)toggle(41,stubs[i]);
    }
    for(int e:deletions)toggle(U[e],V[e]);
}
int main(){
    for(int e=0;e<82;++e){
        if(!(cin>>U[e]>>V[e]))return 2;
        assert(0<=U[e]&&U[e]<V[e]&&V[e]<41&&!(h[U[e]]&bit(V[e])));
        masks[e]=bit(U[e])|bit(V[e]);
        toggle(U[e],V[e]);
    }
    copy(h,h+42,base);
    for(int x=0;x<41;++x){
        assert(count(h[x])==4);
        for(int y=x+1;y<41;++y){
            if((h[x]&h[y]) || (h[x]&bit(y)))continue;
            int cross=0,id=-1;
            for(int e=0;e<82;++e){
                if((h[x]&masks[e])&&(h[y]&masks[e])){++cross;id=e;}
            }
            assert(cross>0);
            // A unique middle edge between the two neighbourhoods is
            // lost. If x,y stay untouched and the only cut endpoints
            // adjacent to them are the lost pair, repair is impossible.
            if(cross==1)hit[id].push_back((bit(x)|bit(y)|h[x]|h[y])&~masks[id]);
        }
    }
    for(int m=0;m<1024;++m)if(count(m)==4){
        Star s;int a=0,b=0;
        for(int i=0;i<10;++i)if(m&bit(i))s.pick[a++]=i;else s.rest[b++]=i;
        sets.push_back(s);
    }
    assert(sets.size()==210);
    for(int a=4;a<82;++a)for(int b=3;b<a;++b)for(int c=2;c<b;++c)
    for(int d=1;d<c;++d)for(int e=0;e<d;++e){
        deletions[0]=a;deletions[1]=b;deletions[2]=c;
        deletions[3]=d;deletions[4]=e;
        inspect(masks[a]|masks[b]|masks[c]|masks[d]|masks[e]);
    }
    cout<<"k=5 cuts="<<cuts<<" screened="<<screened<<" stars="<<stars
        <<" tested="<<tried<<" successes="<<valid<<endl;
}
