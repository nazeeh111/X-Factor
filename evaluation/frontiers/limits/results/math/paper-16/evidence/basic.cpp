#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <array>
#include <algorithm>
#include <vector>
#include <ctime>
using namespace std;
constexpr int L=8;
struct Bits{
 unsigned long long a[L]={};
 int pop()const{int n=0; for (auto v:a)n+=__builtin_popcountll(v); return n;}
 Bits minus(const Bits& b)const{Bits v;for(int j=0;j<L;j++)v.a[j]=a[j]&~b.a[j];return v;}
 int intersect(const Bits& b)const{int n=0; for (int j=0;j<L;j++)n+=__builtin_popcountll(a[j]&b.a[j]);return n;}
 void add(int i){a[i/64]|=1ull<<(i%64);}
 bool test(int i)const{return a[i/64]>>(i%64)&1;}
};
struct Prime{
 int p,fixed;
 Bits mask[344];
 long long visited;
};
Prime pr[70];
int P[343],B,npr,cut,low,high;
vector<int> X;
Bits record;
unsigned long long nodes;
int mp(int x,int p){return (x%p+p)%p;}
void search(const Bits &s,int i,int left,int excess){
 nodes++;
 if((nodes & 262143)==0 && double(clock())/CLOCKS_PER_SEC>cut) {
  printf("ABORT %llu\n",nodes);for(int j=0;j<npr;j++)if(pr[j].visited)printf("%d %lld\n",pr[j].p,pr[j].visited);exit(2);
 }
 for(;i<npr;i++){
  Prime &q=pr[i];q.visited++;
  int nr=0;
  int choices[344],cost[344],loss[344];bool ok=false;
  for(int r=0;r<q.p;r++){
   Bits &m=q.mask[r];int k=m.intersect(s);
   if(!k){ok=true;break;}
   if(k>excess||r==q.fixed)continue;
   int c=0;for(int j=0;j<6;j++)c+=__builtin_popcountll(m.a[j]&s.a[j]&record.a[j]);
   if(c<=left){choices[nr]=r;cost[nr]=c;loss[nr]=k;nr++;}
  }
  if(ok)continue;
  for(int l=0;l<nr;l++)search(s.minus(q.mask[choices[l]]),i+1,left-cost[l],excess-loss[l]);
  return;
 }
 printf("CANDIDATE %d %d\n",left,excess);for(int j=0;j<int(X.size());j++)if(s.test(j))printf("%d ",2*X[j]);puts("");exit(1);
}
int main(int argc,char**argv){
 B=atoi(argv[1]);cut=atoi(argv[2]);
 auto f=fopen("support/engelsma.txt","r");
 for(int&x:P){int t=fscanf(f,"%d",&x);assert(t==1&&x%2==0);x/=2;record.add(X.size());X.push_back(x);}
 low=P[342-B]-1169;high=P[B]+1169;
 for(int p=3;p<=343;p++){
  bool prime=true; for(int d=2;d<p;d++)if(p%d==0)prime=false;
  if(!prime)continue;
  int c[344]={};for(int x:P)c[x%p]++;
  int ways=0,fr=-1;
  for(int r=0;r<p;r++)if(c[r]<=B){ways++;fr=r;}
  auto &q=pr[npr++];q.p=p;q.fixed=ways==1?fr:-1;
 }
 for(int x=low;x<=high;x++){
  if(binary_search(P,P+343,x))continue;
  bool ok=true;for(int j=0;j<npr;j++)if(mp(x,pr[j].p)==pr[j].fixed)ok=false;
  if(ok)X.push_back(x);
 }
 printf("range %d %d n=%zu\n",low,high,X.size());assert(X.size()<=L*64);
 for(int i=0;i<npr;i++){
  auto&q=pr[i];for(int j=0;j<(int)X.size();j++)q.mask[mp(X[j],q.p)].add(j);
 }
 for(int anchor:X)if(anchor<=0||anchor>=1170){
  int l=anchor<=0?anchor:anchor-1169;
  Bits s;
  for(int j=0;j<(int)X.size();j++)if(X[j]>=l&&X[j]<=l+1169)s.add(j);
  for(int i=0;i<npr;i++)pr[i].fixed=anchor==0 ? -1 : mp(anchor,pr[i].p);
  int left=s.intersect(record)+B-343;
  if(left<0||s.pop()<343)continue;
  auto start=nodes;
  search(s,0,left,s.pop()-343);
  printf("anchor %d left %d nodes %llu time %.3f\n",anchor,left,nodes-start,double(clock())/CLOCKS_PER_SEC);fflush(stdout);
 }
 printf("DONE %llu\n",nodes);
}
