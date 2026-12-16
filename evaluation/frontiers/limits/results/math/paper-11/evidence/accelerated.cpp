// Search for an admissible subset containing both prescribed terminal pairs.
// Usage: accelerated B seconds. See report.md for bounds and proof.
// Input indices 0..342 correspond to the original (halved) record, in order.
// Other candidate values in this interval occupy indices starting at 343.
// Decreasing budgets enforce both the overlap and the total cardinality.
// All count reductions inspect current points only.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
using namespace std;
using Word = unsigned long long;
const int W=8,R=6;
struct Set {
 Word bits[W]={};
 int size()const{int n=0;for(Word x:bits)n+=__builtin_popcountll(x);return n;}
 int hits(const Set& b)const{int n=0;for(int i=0;i<W;i++)n+=__builtin_popcountll(bits[i]&b.bits[i]);return n;}
 int matches(const Set& b)const{
  int n=0;for(int i=0;i<R-1;i++)n+=__builtin_popcountll(bits[i]&b.bits[i]);
  n+=__builtin_popcountll(bits[R-1]&b.bits[R-1]&((1ULL<<23)-1));return n;
 }
 Set minus(const Set& b)const{Set s;for(int i=0;i<W;i++)s.bits[i]=bits[i]&~b.bits[i];return s;}
 void set(int i){bits[i/64]|=1ULL<<(i%64);}
 bool at(int i)const{return (bits[i/64]>>(i%64))&1;}
};
struct Prime{
 int p,n,cheap;
 Set mask[344];
 Word visits;
};
Prime Q[70];
vector<int> P, primes;
int x[W*64],N,nq,B,timeLimit;
Word nodes,tests;
// Incremental version of the same child test as fallback(), used only for
// q in [59,127] inside a subtree with initial slack and record budget <=26.
// base is the root set for this subtree. del[0..initialU-slack) is base minus
// the current set, in deletion order. Prime-specific data are prepared lazily.
// No nested subtree can reset base until this entire traversal has returned.
constexpr int SWITCH = 59, MAXDELS = 26;
using Pair = unsigned long long;
struct Mask {
    Pair w[2]{};
    void add(int i){w[i/64] |= 1ULL<<(i%64);}
};
struct Late {
    bool ready,skippable;
    Mask affordable[MAXDELS+1], small[MAXDELS+1];
    unsigned char id[W*64];
    int value[129];
    // Encode costs relative to base as 256*(record count) + total count.
    // The class size is at most 20. Build cumulative masks from exact costs.
    void prepare(const Set &s, const Prime &q, int b, int u){
        ready=true;skippable=false;
        for(int j=0;j<=b;j++)affordable[j]=Mask{};
        for(int j=0;j<=u;j++)small[j]=Mask{};
        for(int i=0;i<q.n;i++){
            int c=s.matches(q.mask[i]), z=s.hits(q.mask[i]);
            if(!z){skippable=true;return;}
            value[i]=256*c+z;
            if(c<=b)affordable[c].add(i);
            if(z<=u)small[z].add(i);
        }
        for(int a=0;a<2;a++){
            for(int i=1;i<=b;i++)affordable[i].w[a]|=affordable[i-1].w[a];
            for(int i=1;i<=u;i++)small[i].w[a]|=small[i-1].w[a];
        }
    }
} table[70];
int del[MAXDELS], initialB,initialU;
Set base;
void fallback(const Set &s,int k,int budget,int slack);
inline void tick(){
    nodes++;
    if((nodes&1048575)==0 && double(clock())>CLOCKS_PER_SEC*double(timeLimit)){
        printf("ABORT %llu\n",nodes);exit(2);
    }
}
void late(const Set &s,int k,int budget,int slack){
    tick();
    for(;k<nq;k++){
        auto &q=Q[k];
        if(q.p>127){fallback(s,k,budget,slack);return;}
        auto &t=table[k];
        if(!t.ready)t.prepare(base,q,initialB,initialU);
        if(t.skippable)continue;
        Mask candidates;
        // Start with classes affordable even at base cost. Only classes
        // hit by a deletion can have become newly affordable. Update just
        // those, undoing the temporary cost changes before leaving this q.
        // Index 128 maps to a class which was never an allowed choice.
        for(int a=0;a<2;a++)candidates.w[a]=t.affordable[budget].w[a]&t.small[slack].w[a];
        int len=initialU-slack;
        bool skip=false;
        for(int j=0;j<len;j++){
            int v=del[j],i=t.id[v];
            if(i==128)continue;
            int y=(t.value[i]-=1+256*(v<343));
            if((y&255)==0)skip=true;
            else if(y/256<=budget && (y&255)<=slack)candidates.add(i);
        }
        if(!skip){
            for(int a=0;a<2;a++){
                for(auto ww=candidates.w[a];ww;ww&=ww-1){
                    int i=64*a+__builtin_ctzll(ww);
                    int tail=len;
                    auto &m=q.mask[i];
                    for(int j=0;j<W;j++){
                        for(auto w=s.bits[j]&m.bits[j];w;w&=w-1)
                            del[tail++]=64*j+__builtin_ctzll(w);
                    }
                    assert(tail==len+(t.value[i]&255));
                    late(s.minus(m),k+1,budget-t.value[i]/256,slack-(t.value[i]&255));
                }
            }
        }
        for(int j=0;j<len;j++){
            int v=del[j],i=t.id[v];
            if(i!=128)t.value[i]+=1+256*(v<343);
        }
        if(!skip)return;
    }
    fallback(s,k,budget,slack);
}
void dfs(const Set &s,int k,int budget,int slack);
void fallback(const Set &s,int k,int budget,int slack){
    for(;k<nq;k++){
        Prime &q=Q[k];
        int r=0;
        int cost[344],loss[344];
        for(;r<q.n;r++){
            auto& block=q.mask[r];
            int b=s.matches(block);cost[r]=b;
            if(b>budget)continue;
            int z=s.hits(block);loss[r]=z;
            if(z==0)break;
        }
        if(r<q.n)continue;
        for(int a=0;a<q.n;a++){
            if(cost[a]>budget||loss[a]>slack)continue;
            dfs(s.minus(q.mask[a]),k+1,budget-cost[a],slack-loss[a]);
        }
        return;
    }
    puts("CANDIDATE");for(int i=0;i<N;i++)if(s.at(i))printf("%d ",x[i]*2);puts("");exit(1);
}
void dfs(const Set &s,int k,int budget,int slack){
    if(k<nq && Q[k].p>=SWITCH && Q[k].p<=127 && budget<=MAXDELS && slack<=MAXDELS){
        for(int j=k;j<nq&&Q[j].p<=127;j++)table[j].ready=false;
        base=s;initialB=budget;initialU=slack;
        late(s,k,budget,slack);
    }else{
        tick();fallback(s,k,budget,slack);
    }
}
inline int mod(int v,int p){return (v%p+p)%p;}
// l, a, b, r are the exact first two and last two points in half units.
// Test each prime first against the whole record, then against the record
// remaining in the protected interval. Simultaneously sieve forced omissions,
// removing their union. Count a removed record bit just once.
void run(int l,int a,int b,int r){
 int M[4]={l,a,b,r};
 for(int p:primes){
  int freq[344]={};
  for(int v:P)freq[v%p]++;
  for(int v:M)freq[mod(v,p)]=1000;
  if(*min_element(freq,freq+p)>B)return;
 }
 Set s; N=343;
 for(int i=0;i<343;i++){
  x[i]=P[i];
  if(l<=x[i]&&x[i]<=r&&(x[i]==l||x[i]==r||(x[i]>=a&&x[i]<=b)))s.set(i);
 }
 int budget=B+s.size()-343;
 if(budget<0)return;
 vector<pair<int,int>> fixed;
 vector<int>todo;
 for(int p:primes){
  int freq[344]={};for(int i=0;i<343;i++)if(s.at(i))freq[x[i]%p]++;
  for(int v:M)freq[mod(v,p)]=1000;
  int n=0,m=-1;
  for(int z=0;z<p;z++)if(freq[z]<=budget){n++;m=z;}
  if(!n)return;
  if(n==1)fixed.emplace_back(p,m);else todo.push_back(p);
 }
 for(int v=l;v<=r;v++){
  if((v>l&&v<a)||(v>b&&v<r))continue;
  bool ok=true;for(auto [p,t]:fixed)if(mod(v,p)==t)ok=false;
  bool in=binary_search(P.begin(),P.end(),v);
  if(!ok){
   if(in){int i=lower_bound(P.begin(),P.end(),v)-P.begin();s.bits[i/64]&=~(1ULL<<(i%64));budget--;}
   continue;
  }
  if(in)continue;
  assert(N<W*64);x[N]=v;s.set(N++);
 }
 if(budget<0||s.size()<343)return;
 nq=0;
 for(int p:todo){
  Prime &q=Q[nq];q.p=p;q.n=0;q.visits=0;
  bool omit[344]={};for(int v:M)omit[mod(v,p)]=true;
  int idx[344];for(int m=0;m<p;m++)if(!omit[m]){idx[m]=q.n;q.mask[q.n++]=Set{};}
  for(int i=0;i<N;i++)if(s.at(i)&&!omit[mod(x[i],p)])q.mask[idx[mod(x[i],p)]].set(i);
  int mn=1000,n=0;
  for(int j=0;j<q.n;j++){
   Set t=q.mask[j];
   if(!t.size()){mn=-1;break;}
   int c=s.matches(t);
   if(c<=budget){mn=min(mn,c);q.mask[n++]=t;}
  }
  if(mn<0)continue;
  if(mn>budget)return;
  q.n=n;q.cheap=mn;nq++;
 }
 auto start=nodes;
 for(int j=0;j<nq;j++){
    auto &q=Q[j];
    if(q.p<SWITCH||q.p>127)continue;
    auto &t=table[j];assert(q.n<=128);
    fill(t.id,t.id+W*64,128);
    for(int i=0;i<q.n;i++)for(int v=0;v<N;v++)if(q.mask[i].at(v))t.id[v]=i;
 }
 printf("root %d %d %d %d n=%d budget=%d slack=%d ",l,a,b,r,N,budget,s.size()-343);fflush(stdout);
 dfs(s,0,budget,s.size()-343);
 printf("nodes=%llu cpu=%.3f\n",nodes-start,double(clock())/CLOCKS_PER_SEC);fflush(stdout);
}
int main(int argc,char**argv){
// The 342-term premises plus failed extensions force the three d values
// and strict terminal-gap bounds. The order statistics bound both ends of l.
 B=atoi(argv[1]);timeLimit=atoi(argv[2]);
 auto f=fopen("support/engelsma.txt","r");assert(f);
 int v;while(fscanf(f,"%d",&v)==1){assert(v%2==0);P.push_back(v/2);}
 assert(P.size()==343&&is_sorted(P.begin(),P.end()));
 for(int p=3;p<=343;p++){
  bool prime=true;for(int i=2;i<p;i++)if(p%i==0)prime=false;
  if(prime)primes.push_back(p);
 }
 for(int d=1167;d<=1169;d++)
  for(int l=P[342-B]-d;l<=P[B];l++)
   for(int i=1;i<d-1164;i++)
    for(int j=1;j<d-1164;j++)
     run(l,l+i,l+d-j,l+d);
 printf("DONE %llu\n",nodes);
}
