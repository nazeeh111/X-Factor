// Order 50, girth >= 6. Read the reduction in report.md before replay.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
using namespace std;

using M=uint64_t;
using Count=unsigned long long;
constexpr M bit(int i){return M(1)<<i;}
constexpr M FULL=bit(50)-1, BASE=bit(24)-1, W=bit(48)-bit(24);
int take(M& m){int i=__builtin_ctzll(m);m&=m-1;return i;}
int pc(M m){return __builtin_popcountll(m);}
int kind; // 0: three cross edges; 1: separate endpoints; 2: isolated vertex
Count matrices,marked,skels,started,paths,finished,full;
M K[50],E1[50],E2[50],miss[50],legal[50];
int seq[24],succ[50];
void add(M* g,int a,int b){
    assert(a!=b && !(g[a]&bit(b)));
    g[a]|=bit(b);g[b]|=bit(a);
}
M expand(const M* g,M s){
    M t=s;while(s)t|=g[take(s)];return t;
}
void final_check(){
    ++full;
    M g[50];
    copy(K,K+50,g);
    for(int w=24;w<48;w++)if(succ[w]>=0)add(g,w,succ[w]);
    for(int i=0;i<50;i++){
        assert(pc(g[i])==4);
        if(expand(g,expand(g,bit(i)|g[i]))!=FULL)return;
    }
    puts("DIAMETER AT MOST THREE");
    for(int i=0;i<50;i++)for(int j=0;j<i;j++)if(g[i]&bit(j))printf("%d %d\n",i,j);
    exit(1);
}
void cycles(int lo,M unused);
void close_component(int lo,int hi,M unused,bool path){
    // Check the 24 fixed targets for each vertex of this component.
    for(int i=lo;i<hi;i++){
        int w=seq[i];
        M need=miss[w];
        for(int s:{-1,1})for(int t:{1,2}){
            int j=i+s*t;
            if(path && (j<lo || j>=hi))continue;
            if(j<lo)j+=hi-lo;
            if(j>=hi)j-=hi-lo;
            need &= ~(t==1 ? E2[seq[j]] : E1[seq[j]]);
        }
        if(need)return;
        succ[w]=i+1<hi ? seq[i+1] : path ? -1 : seq[lo];
    }
    ++finished;
    cycles(hi,unused);
}
void extend(int lo,int hi,M unused,bool path){
    ++paths;
    int n=hi-lo, d=seq[hi-1];
    if(path && d==25){
        close_component(lo,hi,unused,true);
        return;
    }
    if(!path && n>=6 && (legal[d]&bit(seq[lo])) && seq[lo+1]<d)
        close_component(lo,hi,unused,false);
    M cand=unused&legal[d];
    if(!cand)return;
    // After appending z, vertex c two places before z has its entire
    // two-step window available (unless it is early in an open cycle).
    M need=0;
    if(n>=4 || (path && n>=2)){
        need=miss[seq[hi-2]] & ~E2[d];
        if(n>=3)need &= ~E2[seq[hi-3]];
        if(n>=4)need &= ~E1[seq[hi-4]];
    }
    // Distance-three targets in the six branch vertices cannot be
    // supplied via a second step inside W.
    M branch=0;
    if(path || n>=2){
        branch=miss[d] & (bit(24)-bit(18));
        if(n>=2)branch &= ~E2[seq[hi-2]];
    }
    while(cand){
        int z=take(cand);
        if((need & ~E1[z]) || (branch & ~E2[z]))continue;
        seq[hi]=z;
        extend(lo,hi+1,unused^bit(z),path);
    }
}
void cycles(int lo,M unused){
    if(!unused){final_check();return;}
    if(pc(unused)<6)return;
    seq[lo]=take(unused);
    extend(lo,lo+1,unused,false);
}

// A projected entry joins a left label 0..8 and right label 9..17.
using Pair=pair<int,int>;
Pair entries[30];
int total;
M extra[2]; // label sets of special W vertices
void skeleton(int x,int y,int z){
    ++skels;
    for(int i=0;i<18;i++)K[i]=bit(18+i/3);
    int w=24;
    auto attach=[&](M m){
        K[w]=m;
        while(m)K[take(m)]|=bit(w);
        w++;
    };
    if(kind>0)attach(extra[0]);
    if(kind==1)attach(extra[1]);
    for(int i=0;i<total;i++){
        int a=entries[i].first,b=entries[i].second;
        if(i==x || i==y || i==z)add(K,a,b);
        else attach(bit(a)|bit(b));
    }
    assert(w==48);
    M usable=kind==2? W^bit(24) : W;
    for(w=24;w<48;w++){
        M b1=bit(w)|K[w];
        M b2=expand(K,b1), b3=expand(K,b2);
        E1[w]=b1&BASE;E2[w]=b2&BASE;miss[w]=BASE&~b3;
        if(!(usable&bit(w))){
            if(miss[w])return;
            continue;
        }
        legal[w]=usable&~expand(K,b3);
        if(pc(legal[w])<4-pc(K[w]))return;
    }
    ++started;
    if(kind==1){
        seq[0]=24;
        extend(0,1,W^bit(24),true);
    }else{
        succ[24]=-1;
        cycles(0,usable);
    }
}
using Matrix=array<M,9>; // binary incidence rows, using right bits 9..17
void assign_cross(const Matrix &A){
    ++marked;
    total=0;
    for(int i=0;i<9;i++){
        M row=A[i];
        while(row)entries[total++]={i,take(row)};
    }
    assert(total==(kind==0?27:kind==1?24:25));
    for(int i=0;i<total;i++)for(int j=0;j<i;j++){
        if(!kind){
            for(int k=0;k<j;k++)skeleton(i,j,k);
        }else skeleton(i,j,-1);
    }
}
void mark(Matrix A){
    ++matrices;
    if(kind==0){assign_cross(A);return;}
    if(kind==2){
        extra[0]=bit(0)|bit(3)|bit(9)|bit(12);
        for(int a:{0,3})A[a]^=bit(9)|bit(12);
        assign_cross(A);
        return;
    }
    // W vertex 24 meets two left labels and right label 9.
    // W vertex 25 meets left label 0 and two right labels.
    for(int a=0;a<9;a++)if(A[a]&bit(9))
    for(int b=0;b<a;b++)if((A[b]&bit(9)) && a/3!=b/3){
        Matrix B=A;
        B[a]^=bit(9);B[b]^=bit(9);
        extra[0]=bit(a)|bit(b)|bit(9);
        for(int c=9;c<18;c++)if(B[0]&bit(c))
        for(int d=9;d<c;d++)if((B[0]&bit(d)) && c/3!=d/3){
            extra[1]=bit(0)|bit(c)|bit(d);
            B[0]^=bit(c)|bit(d);
            assign_cross(B);
            B[0]^=bit(c)|bit(d);
        }
    }
}
int perm[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
void block(Matrix &A,int i,int j,int p){
    int x=3*i,y=9+3*j;
    if(p<6){
        for(int t=0;t<3;t++)A[x+t]|=bit(y+perm[p][t]);
    }else if(p==6){ // two disjoint stars
        A[x]|=bit(y+1)|bit(y+2);
        A[x+1]|=bit(y);A[x+2]|=bit(y);
    }else{ // stars sharing the central entry, plus one edge
        A[x]|=bit(y)|bit(y+1);
        A[x+1]|=bit(y);A[x+2]|=bit(y+2);
    }
}
bool canonical(const Matrix& A){
    // Swapping groups 1,2 on either side or transposition
    // preserves the normalized matrix family in cases 0 and 1.
    for(int r=0;r<2;r++)for(int s=0;s<2;s++)for(int t=0;t<2;t++){
        Matrix B{};
        for(int i=0;i<9;i++){
            M row=A[i];
            while(row){
                int j=take(row)-9;
                int u=r && i>=3 ? 9-3*(i/3)+i%3 : i;
                int v=s && j>=3 ? 9-3*(j/3)+j%3 : j;
                if(t)B[v]|=bit(9+u);else B[u]|=bit(9+v);
            }
        }
        if(B<A)return false;
    }
    return true;
}
void run(){
    matrices=marked=skels=started=paths=finished=full=0;
    if(kind<2){
        for(int q=0;q< (kind?2:1);q++)for(int k=0;k<1296;k++){
            Matrix A{};
            block(A,0,0,kind?6+q:0);
            for(int i:{1,2}){block(A,0,i,0);block(A,i,0,0);}
            int n=k;
            for(int i:{1,2})for(int j:{1,2}){block(A,i,j,n%6);n/=6;}
            if(canonical(A))mark(A);
        }
    }else{
        for(int p=0;p<2;p++)for(int q=0;q<2;q++)for(int k=0;k<216;k++){
            Matrix A{};
            block(A,0,0,7);block(A,1,1,7);
            block(A,0,1,p);block(A,1,0,q);
            block(A,0,2,0);block(A,2,0,0);
            block(A,1,2,k%6);block(A,2,1,k/6%6);block(A,2,2,k/36);
            mark(A);
        }
    }
    printf("case %d matrices %llu marked %llu skeletons %llu started %llu extensions %llu components %llu full %llu\n",kind,matrices,marked,skels,started,paths,finished,full);
    fflush(stdout);
}
int main(){
    add(K,48,49);
    for(int j=0;j<6;j++)add(K,48+j/3,18+j);
    for(int i=0;i<18;i++)add(K,i,18+i/3);
    for(kind=0;kind<3;kind++)run();
}
