#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <fstream>
#include <cstdint>
#include <cstdlib>
using namespace std;
using M=uint64_t;
constexpr M bit(int a){return M(1)<<a;}
constexpr M OLD=bit(41)-1, ALL=bit(42)-1, X=bit(41);
int pop(M a){return __builtin_popcountll(a);}
int low(M a){return __builtin_ctzll(a);}
struct Witness {M exclude,target;};
struct Side {int p,q; Witness w[3]; int n=0;};
struct Edge {M ends; Side s,t;};
M orig[42], two[42];
Edge edge[82];
long long counts[10]{};
int sel[12];
int k;
M expand(M a,M* g){
  M ans=0;
  for(;a;a&=a-1) ans |= g[low(a)];
  return ans;
}
Side prepare(int p,int q){
  Side s{p,q,{},0};
  for(M us=orig[p]&~bit(q);us;us&=us-1){
    int u=low(us);
    // Mark vertices reachable in three without using pq as middle edge.
    M viaOther=two[u] | expand(expand(orig[u]&~bit(p),orig),orig) | expand(orig[p]&~bit(q),orig);
    M target=orig[q]&~viaOther;
    if(target) s.w[s.n++]={(orig[u]|bit(u))&~bit(p),target};
  }
  return s;
}
bool privateOK(const Side& s,M T,M multi,M &canX){
  if(multi&bit(s.p))return true;
  M required=0;
  for(int i=0;i<s.n;i++)if(!(T&s.w[i].exclude))required|=s.w[i].target;
  if((required&=~T)==0)return true;
  canX&=~bit(s.p);
  M domain=T&~(orig[s.p]|bit(s.p));
  for(;required;required&=required-1){
    domain&=orig[low(required)];
    if(!domain)return false;
  }
  return true;
}
// MATCHING
M h[42], allow[42];
int need[42];
struct Link { M a,b; };
Link rules[1000];
int nr;

bool impose(M a,M b){
  if(!a||!b)return false;
  if((a&(a-1))==0 && need[low(a)]==1)
    return (allow[low(a)] &= b)!=0;
  if((b&(b-1))==0 && need[low(b)]==1)
    return (allow[low(b)] &= a)!=0;
  rules[nr++]={a,b};
  return true;
}
void search(M open){
  counts[5]++;
  if(!open){
    counts[6]++;
    for(int i=41;i>=0;i--){
      M t=h[i]|expand(h[i],h);
      if((t|expand(t,h))!=ALL)return;
    }
    counts[7]++;
    cout<<"WITNESS"<<endl;
    for(int i=0;i<42;i++)for(int j=i+1;j<42;j++)
      if(h[i]&bit(j))cout<<i<<" "<<j<<endl;
    return;
  }
  int p=-1,best=43;
  for(M t=open;t;t&=t-1){
    int u=low(t),r=pop(open&allow[u])-need[u];
    if(r<0)return;
    if(r<best)best=r,p=u;
  }
  for(int i=0;i<nr;i++){
    M b=rules[i].b;
    if(expand(rules[i].a,h)&b)continue;
    if(!(expand(rules[i].a&open,allow)&b&open))return;
  }
  M candidates=open&allow[p], save=allow[p];
  if(--need[p]==0)open^=bit(p);
  for(;candidates;candidates&=candidates-1){
    int q=low(candidates);
    // Keep the new neighbors chosen for p in increasing order.
    allow[p]^=bit(q);
    if(!(allow[q]&bit(p)))continue;
    M saveq=allow[q];
    allow[q]^=bit(p);
    h[p]|=bit(q); h[q]|=bit(p);
    --need[q];
    search(need[q]==0 ? open^bit(q) : open);
    ++need[q];
    h[p]^=bit(q); h[q]^=bit(p);
    allow[q]=saveq;
  }
  allow[p]=save;
  ++need[p];
}
void exact(M T,M canX){
  M open=T|X;
  copy(orig,orig+42,h);
  for(int i=0;i<k;i++){
    auto &e=edge[sel[i]];
    h[e.s.p]^=bit(e.s.q);
    h[e.s.q]^=bit(e.s.p);
  }
  nr=0;
  for(M tt=open;tt;tt&=tt-1){
    int v=low(tt);
    need[v]=4-pop(h[v]); allow[v]=open&~(orig[v]|bit(v));
  }
  allow[41]=canX;
  for(M t=OLD^T;t;t&=t-1){
    int u=low(t);
    M a=T&orig[u], b=a ? (orig[u]|expand(orig[u],h)) : two[u];
    M missing=ALL&~(b|expand(b,h));
    if(!a){
      for(;missing;missing&=missing-1)
        if(!impose(bit(low(missing)),b&T))return;
    }else{
      for(missing&=t;missing;missing&=missing-1)
        if(!impose(a,orig[low(missing)]&T))return;
    }
  }
  counts[3]++;
  for(M tt=open;tt;tt&=tt-1){
    int p=low(tt);
    for(M qs=allow[p];qs;qs&=qs-1){
      int q=low(qs);
      if(!(allow[q]&bit(p)))allow[p]^=bit(q);
    }
    if(pop(allow[p])<need[p])return;
  }
  counts[4]++;
  search(open);
}
void test(M T,M multi){
  counts[0]++;
  M canX=T;
  for(int i=0;i<k;i++){
    auto &e=edge[sel[i]];
    if(!privateOK(e.s,T,multi,canX)||!privateOK(e.t,T,multi,canX))return;
  }
  counts[1]++;
  if(pop(canX)<4)return;
  counts[2]++;
  exact(T,canX);
}
void go(int d,int start,M T,M multi){
  for(int i=start;i<=82-(k-d);i++){
    sel[d]=i;
    M e=edge[i].ends;
    if(d+1==k)test(T|e,multi|(T&e));
    else go(d+1,i+1,T|e,multi|(T&e));
  }
}
int main(int argc,char**argv){
  ifstream in("support/ports.txt");
  int a,b,m=0;
  while(in>>a>>b){
    orig[a]|=bit(b); orig[b]|=bit(a);
    edge[m++].ends=bit(a)|bit(b);
  }
  assert(m==82);
  for(int i=0;i<41;i++)two[i]=orig[i]|expand(orig[i],orig);
  for(auto &e:edge){
    int p=low(e.ends),q=low(e.ends&(e.ends-1));
    e.s=prepare(p,q);e.t=prepare(q,p);
    if(e.s.n<e.t.n)swap(e.s,e.t);
  }
  k=atoi(argv[1]);
  for(int i=atoi(argv[2]);i<atoi(argv[3]);i++){
    sel[0]=i;go(1,i+1,edge[i].ends,0);
  }
  for(auto a:counts)cout<<a<<" ";
  cout<<endl;
}
