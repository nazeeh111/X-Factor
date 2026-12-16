#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
const int N=343, K=2048, M=72;
vector<int> primes, P;
int B;
double limit;
uint64_t nodes=0, steps=0;
uint64_t freq[344];
struct Cell {
  vector<int> indices;
  int old=0;
  bool blocked=false;
};
struct Group {
  int p;
  vector<Cell> c;
};
vector<int> X;
vector<Group> groups;
bool alive[K];
int positive(int x,int p) { return (x%p+p)%p; }
double seconds(){ return double(clock())/CLOCKS_PER_SEC; }
void search(int level,int drop,int slack) {
  ++nodes;
  if((nodes&65535)==0 && seconds()>limit) {
    cout<<"INTERRUPTED "<<nodes<<" "<<steps<<" "<<seconds()<<"\n";
    for(int p:primes) if(freq[p]) cout<<p<<"="<<freq[p]<<" ";
    cout<<endl;
    exit(2);
  }
  if (level==int(groups.size())) {
    cout<<"FOUND surviving set\n";
    for(int i=0;i<int(X.size());i++) if(alive[i])cout<<X[i]<<" ";
    cout<<endl;
    exit(3);
  }
  const auto &g=groups[level];
  ++freq[g.p];
  // A currently empty class makes all other options redundant.
  for(const auto &c:g.c) {
    if(c.blocked) continue;
    bool nonempty=false;
    for(int i:c.indices) if(alive[i]) { nonempty=true;break; }
    if(!nonempty) {search(level+1,drop,slack);return;}
  }
  for(const auto &c:g.c){
    if(c.blocked) continue;
    ++steps;
    int lost=0, cost=0, trimmed[64];
    for(int i:c.indices) if(alive[i]) {
      trimmed[lost++]=i;
      cost+=i<N;
      if(cost+drop>B || lost>slack)break;
    }
    if(cost+drop>B || lost>slack)continue;
    for(int j=0;j<lost;j++) alive[trimmed[j]]=false;
    search(level+1,drop+cost,slack-lost);
    for(int j=0;j<lost;j++) alive[trimmed[j]]=true;
  }
}
bool inP(int x){return binary_search(P.begin(),P.end(),x);}
int main(int argc,char**argv){
  assert(argc==3);
  B=atoi(argv[1]);limit=atof(argv[2]);
  assert(B>=0 && B<=30);
  for(int p=2;p<=N;p++){
    bool prime=true;
    for(int i=2;i<p;i++) if(p%i==0)prime=false;
    if(prime)primes.push_back(p);
  }
  ifstream input("support/engelsma.txt");
  int z;while(input>>z)P.push_back(z);
  assert(P.size()==N && P.front()==0 && P.back()==2340);
  for(int i=1;i<N;i++)assert(P[i]>P[i-1]);
  vector<pair<int,int>> required;
  for(int p:primes){
    vector<int> c(p); for(int x:P)c[x%p]++;
    assert(count(c.begin(),c.end(),0)>=1);
    if(count_if(c.begin(),c.end(),[](int n){return n<=B;})==1)
      required.emplace_back(p,int(find(c.begin(),c.end(),0)-c.begin()));
  }
  vector<int> F;
  for(int x=P[N-1-B]-2338;x<=P[B]+2338;x++){
    bool ok=true;
    for(auto [p,r]:required)if(positive(x,p)==r)ok=false;
    if(ok)F.push_back(x);
  }
  cout<<"Budget "<<B<<" forced";
  for(auto [p,r]:required)cout<<" "<<p<<"."<<r;
  cout<<" candidates "<<F.size()-N<<endl;
  int placements=0;
  for(int d:{2334,2336,2338})for(int x:F){
    int y=x+d;
    if(!binary_search(F.begin(),F.end(),y))continue;
    for(int a:F)if(x<a && y-a>2328)for(int b:F)if(b<y && b-x>2328) {
      auto keep=[&](int t){return t==x || t==y || (t>=a && t<=b);};
      X=P;
      for(int t:F) if(keep(t) && !inP(t)) X.push_back(t);
      assert(X.size()<K);
      int drop=0;
      for(int i=0;i<int(X.size());i++){
        alive[i]=keep(X[i]);
        drop+=!alive[i];
      }
      int slack=int(X.size())-drop-N;
      if(drop>B || slack<0)continue;
      groups.clear();
      for(int p:primes){
        Group g{p,vector<Cell>(p)};
        for(int i=0;i<int(X.size());i++)if(alive[i]){
          int v=X[i]; Cell &c=g.c[positive(v,p)];
          c.indices.push_back(i);
          c.old+=i<N;
          c.blocked|=(v==x||v==a||v==b||v==y);
        }
        if(any_of(g.c.begin(),g.c.end(),[](const Cell&c){return c.indices.empty();}))continue;
        for(auto &c:g.c)assert(c.indices.size()<=64);
        stable_sort(g.c.begin(),g.c.end(),[](const Cell&l,const Cell&r){return l.old<r.old;});
        groups.push_back(move(g));
      }
      ++placements;
      uint64_t before=nodes;
      cout<<x<<" "<<a<<" "<<b<<" "<<y<<" drop "<<drop<<" slack "<<slack<<" : "<<flush;
      search(0,drop,slack);
      cout<<nodes-before<<" nodes / "<<seconds()<<"s"<<endl;
    }
  }
  cout<<"COMPLETE "<<placements<<" placements "<<nodes<<" nodes "<<steps<<" class probes "<<seconds()<<"s\n";
  for(int p:primes)if(freq[p])cout<<p<<"="<<freq[p]<<" ";
  cout<<endl;
}
