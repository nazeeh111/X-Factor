// Accelerate the part with primes from 37 to 83 only.
// For each such q keep a bit mask per size s, indicating residues mod q
// which have exactly s active sites. Forbidden endpoint classes are omitted.
#include <cstdint>
#include <cstring>
namespace fast {
using Word=uint64_t;
constexpr int MaxJ=24, MaxS=32;
int last;
struct Row {
    Word mask[MaxS+1][2];
    int size[83];
    int low;
    void init(int j){
        memset(mask,0,sizeof(mask));
        low=MaxS+1;
        int p=primes[j];
        for(int a=0;a<p;a++){
            if(tab[j][a].mandatory){size[a]=-1;continue;}
            int s=0;
            for(int i:tab[j][a].sites) s+=sites[i].alive;
            assert(s<=MaxS);
            size[a]=s;
            low=min(low,s);
            mask[s][a>>6]|=Word(1)<<(a&63);
        }
        assert(low<=MaxS);
    }
    template<int delta> void change(int a){
        int s=size[a];
        if(s<0) return;
        int h=a>>6;
        Word bit=Word(1)<<(a&63);
        mask[s][h]^=bit;
        size[a]=s+delta;
        mask[s+delta][h]^=bit;
        if(delta==-1){
            low=min(low,s-1);
        }else{
            if(s==low && !(mask[s][0]|mask[s][1])) ++low;
        }
    }
} row[MaxJ];
unsigned char residues[1170][MaxJ];
template<int delta> inline void mark(int site,int j){
    sites[site].alive=(delta==1);
    for(int t=j+1;t<=last;t++){
        row[t].change<delta>(residues[site][t]);
    }
}
void dfs(int j,int n,int k){
    while(j<=last && row[j].low==0) ++j;
    if(j>last){search(j,n,k);return;}
    if(limit && visits>=limit){cout<<"ABORTED on node limit\n";exit(2);}
    ++visits; ++nodes[j];
    int u=n-K;
    // Classes at any two of these primes intersect at most once.
    // Account for future compulsory deletions disjoint from the class at j.
    int rank=0;
    for(int t=j+1;t<=last;t++){
        int m=row[t].low;
        if(m>rank+1){
            ++rank;
            u-=m-rank;
        }
    }
    Row& r=row[j];
    u=min(u,MaxS);
    for(int s=r.low;s<=u;s++) for(int h=0;h<2;h++){
        Word choices=r.mask[s][h];
        while(choices){
            int a=64*h+__builtin_ctzll(choices);
            choices &= choices-1;
            int count=0,pk=0,undo[MaxS];
            for(int i:tab[j][a].sites) if(sites[i].alive){
                undo[count++]=i;
                pk+=sites[i].inP;
            }
            assert(s==count);
            if(pk>k-K+B) continue;
            for(int l=0;l<count;l++) mark<-1>(undo[l],j);
            if(gapok(lowergap) && gapok(uppergap)) dfs(j+1,n-count,k-pk);
            for(int l=0;l<count;l++) mark<1>(undo[l],j);
        }
    }
}
void enter(int j,int n,int k){
    last=j;
    while(primes.at(last+1)<=83) ++last;
    assert(last<MaxJ);
    for(int t=j;t<=last;t++){
        row[t].init(t);
        for(int i=0;i<(int)sites.size();i++){
            residues[i][t]=rem(sites[i].x,primes[t]);
        }
    }
    dfs(j,n,k);
}
}
