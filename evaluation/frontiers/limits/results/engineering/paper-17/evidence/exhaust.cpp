#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
using W=uint64_t;
using Pair=pair<int,int>;
constexpr int z=41;
constexpr W old=(W(1)<<z)-1, full=(W(1)<<(z+1))-1;
inline W bit(int i){return W(1)<<i;}
inline int low(W s){return __builtin_ctzll(s);}
inline bool single(W s){return !(s&(s-1));}
inline int pop(W s){return __builtin_popcountll(s);}
W b[42],a[42],blocked[42],star[82],points[82];
int d[42],ind[41][41],perm[82],p[41]={0,2,1,36,27,11,16,23,17,13,10,5,20,9,30,24,6,8,34,40,12,31,37,7,15,35,26,4,39,32,14,21,29,38,18,25,3,22,33,28,19};
Pair e[82];
W ball(W start,int k){
    for(int i=0;i<k;i++)
        for(W todo=start;todo;todo&=todo-1) start|=a[low(todo)];
    return start;
}
W gates[82][16]; int ng[82];
long long nsets, tested, passed,after,leaves, checked, nodes[12],nf[12];
int k, lo, hi;
void init(){
    ifstream f("support/ports.txt");
    for(int i=0;i<82;i++){
        int x,y; f>>x>>y; assert(f&&0<=x&&x<y&&y<41&&!(b[x]&bit(y)));
        b[x]|=bit(y); b[y]|=bit(x);
        ind[x][y]=ind[y][x]=i; e[i]={x,y}; points[i]=bit(x)|bit(y);
    }
    int extra; assert(!(f>>extra));
    for(int i=0;i<=41;i++){
        a[i]=b[i]; blocked[i]=b[i]|bit(i);
        if(i<41) assert(pop(b[i])==4&&p[p[i]]==i);
    }
    d[z]=4;
    for(int i=0;i<82;i++){
        auto [x,y]=e[i]; assert(b[p[x]]&bit(p[y]));
        perm[i]=ind[p[x]][p[y]];
        star[i]=b[x]|b[y];
        assert(ball(bit(x),3)==old);
        a[x]^=bit(y); a[y]^=bit(x);
        for(W u=a[x];u;u&=u-1) for(W v=a[y]&~ball(bit(low(u)),3);v;v&=v-1){
            int s=low(u),t=low(v);
            // If neither s nor t is deficient they require a new
            // edge between N(s) and N(t). The edge xy is forbidden.
            gates[i][ng[i]++]=((bit(s)|b[s]|bit(t)|b[t])&~points[i]);
        }
        a[x]^=bit(y); a[y]^=bit(x);
    }
}
// Recursively add edges on deficient vertices. R contains vertices
// with at least two residual slots and U all residual vertices.
void solve(W U,W R,int count);
inline void insert_edge(int x,int y,W U,W R,int count){
    a[x]|=bit(y); a[y]|=bit(x);
    if(--d[x]==0) U^=bit(x);
    else if(d[x]==1) R^=bit(x);
    if(--d[y]==0) U^=bit(y);
    else if(d[y]==1) R^=bit(y);
    solve(U,R,count-1);
    d[x]++; d[y]++; a[x]^=bit(y); a[y]^=bit(x);
}
inline W partners(int x,W U){return U&~(blocked[x]|a[x]);}
void solve(W U,W R,int count){
    nodes[count]++;
    if(!count){
        leaves++;
        for(int i=z;i>=0;--i) if(ball(bit(i),3)!=full) return;
        checked++;
        for(int i=0;i<=z;i++) for(int j=i+1;j<=z;j++)
            if(a[i]&bit(j)) cout<<i<<" "<<j<<"\n";
        cout<<"success"<<endl;
        exit(0);
    }
    // Pairs with both ends saturated.
    W left=full&~U;
    int first=-1;
    W choices=0;
    int opt=99;
    while(left){
        int i=low(left); left&=left-1;
        W N=a[i]&U;
        W missing=left&~ball(bit(i),3);
        if(!missing) continue;
        if(!N) return;
        if(single(N)&&!(N&R)){
            int x=low(N);
            W options=partners(x,U);
            do {
                options&=a[low(missing)];
                if(!options) return;
                missing&=missing-1;
            }while(missing);
            if(single(options)){
                nf[count]++;
                insert_edge(x,low(options),U,R,count); return;
            }
            if(pop(options)<opt){first=x; choices=options; opt=pop(options);}
        }
        else{
            do {
                int j=low(missing); missing&=missing-1;
                W M=a[j]&U;
                if(!M) return;
                if(single(M)&&!(M&R)){
                    int x=low(M);
                    W options=partners(x,N);
                    if(!options) return;
                    if(single(options)){
                        nf[count]++;
                        insert_edge(x,low(options),U,R,count); return;
                    }
                    if(pop(options)<opt){first=x; choices=options; opt=pop(options);}
                }
                else{
                    bool possible=false;
                    for(W w=M;w;w&=w-1) if(partners(low(w),N)){possible=true;break;}
                    if(!possible)return;
                }
            }while(missing);
        }
    }
    for(W w=U;w;w&=w-1){
        int x=low(w);
        W t=partners(x,U); int m=pop(t);
        if(m<d[x])return;
        if(m<opt){first=x;choices=t;opt=m;}
    }
    for(W w=choices;w;w&=w-1) insert_edge(first,low(w),U,R,count);
}
int chosen[8];
void consider(W U,W R){
    tested++;
    for(int i=0;i<k;i++){
        int t=chosen[i];
        for(int j=0;j<ng[t];j++) if(!(U&gates[t][j]))return;
    }
    passed++;
    solve(U|bit(z),R|bit(z),k+2);
}
// sym = smallest index in the symmetric difference so far
void del(int m,int start,W U,W R,W chosenLo,W chosenHi,int sym){
    int stop=min(82-(k-m)+1,(m==0?hi:82));
    for(int i=start;i<stop;i++){
        int j=perm[i];
        if(j<i&&!(j<64?(chosenLo&bit(j)):(chosenHi&bit(j-64)))&&j<sym)continue;
        int next=(j>i?min(i,sym):sym);
        if(j<i&&j==sym){
            next=82;
            for(int l=0;l<m;l++){
                int q=chosen[l],r=perm[q];
                if(r>q&&r!=i&&!(r<64?(chosenLo&bit(r)):(chosenHi&bit(r-64)))){
                    next=q;break;
                }
            }
        }
        // The lexicographic criterion is checked at the leaf below.
        auto [x,y]=e[i];
        chosen[m]=i;
        a[x]^=bit(y);a[y]^=bit(x);
        d[x]++;d[y]++;
        W ux=U|points[i],rx=R|(U&points[i]);
        W cl=chosenLo,ch=chosenHi;
        if(i<64)cl|=bit(i); else ch|=bit(i-64);
        if(m+1==k){
            nsets++;
            bool ok=true;
            int s=82;
            for(int l=0;l<k;l++){
                int q=chosen[l],r=perm[q];
                if(!(r<64?(cl&bit(r)):(ch&bit(r-64)))&&min(q,r)<s){
                    s=min(q,r); ok=q<r;
                }
            }
            if(ok)consider(ux,rx);
        }else del(m+1,i+1,ux,rx,cl,ch,next);
        d[x]--;d[y]--;
        a[x]^=bit(y);a[y]^=bit(x);
    }
}
int main(int argc,char** argv){
    assert(argc==4); k=atoi(argv[1]);lo=atoi(argv[2]);hi=atoi(argv[3]);
    assert(k>=2&&k<=7&&lo>=0&&hi<=82&&lo<=hi);
    init();del(0,lo,0,0,0,0,82);
    cout<<k<<" "<<lo<<" "<<hi<<" sets "<<nsets<<" tested "<<tested<<" gated "<<passed<<" leaves "<<leaves<<" solutions "<<checked<<endl;
    for(int i=k+2;i>=0;--i)cout<<i<<" "<<nodes[i]<<" forced "<<nf[i]<<endl;
    cout<<"CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
