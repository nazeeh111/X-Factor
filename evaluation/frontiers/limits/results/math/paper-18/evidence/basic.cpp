#include <algorithm>
#include <vector>
#include <bitset>
#include <iostream>
#include <fstream>
#include <cassert>
#include <cstdlib>
#include <ctime>
using namespace std;
using B=bitset<512>;
const int K=343;
vector<int>P,Q,nums;
B old,window,required;
int R,rankP;
struct Row {int p,blank; B mask[160];};
vector<Row>A;
long long nodes=0,depths[160]={},maxnodes;
bool search(int i,B alive,int h,int spare) {
  if(++nodes>maxnodes) { cerr<<"stopped "<<nodes<<" CPU "<<(double)clock()/CLOCKS_PER_SEC<<endl; for(auto &a:A) cerr<<a.p<<":"<<depths[a.p]<<" ";cerr<<endl;exit(2); }
  while(i<(int)A.size()){
    Row &a=A[i++];
    ++depths[a.p];
    B hit=alive&a.mask[a.blank];
    if(hit.none())continue;
    int d=hit.count();
    if(d<=spare && (hit&required).none() && search(i,alive^hit,h,spare-d))return true;
    for(int j=0;j<a.p;++j)if(j!=a.blank){
      B loss=alive&a.mask[j];
      int cost=(loss&old).count();
      if(cost>h)continue;
      int d=loss.count();
      if(d>spare||(loss&required).any())continue;
      if(search(i,alive^loss,h-cost,spare-d))return true;
      if(!d)return false;
    }
    return false;
  }
  cerr<<"FOUND "<<h<<" spare "<<spare<<endl;
  for(int i=0;i<(int)nums.size();++i)if(alive[i]&&!old[i])cerr<<nums[i]<<" ";cerr<<endl;
  return true;
}
int mod(int x,int p){return (x%p+p)%p;}
int main(int argc,char**argv){
  R=atoi(argv[1]);maxnodes=atoll(argv[2]);ifstream f("support/engelsma.txt");int x;
  while(f>>x){assert(x%2==0);P.push_back(x/2);}
  assert(P.size()==343&&P.front()==0&&P.back()==1170&&adjacent_find(P.begin(),P.end(),greater_equal<int>())==P.end());
  vector<pair<int,int>>fixed;
  for(int p=3;p<=343;++p){
    bool prime=true; for(int j=2;j<p;++j)if(p%j==0)prime=false;
    if(!prime)continue;
    vector<int>c(p);for(int x:P)c[x%p]++;
    assert(count(c.begin(),c.end(),0)>=1);
    if(count(c.begin(),c.end(),0)>1)continue;
    int blank=find(c.begin(),c.end(),0)-c.begin();
    c[blank]=1000;
    if(*min_element(c.begin(),c.end())>R)fixed.emplace_back(p,blank);
    else { assert(p<160);A.emplace_back();A.back().p=p;A.back().blank=blank; }
  }
  int lo=P[K-1-R]-1169,hi=P[R];
  for(int x=lo;x<=hi+1169;++x) {
    bool keep=true;
    for(auto [p,b]:fixed)if(mod(x,p)==b)keep=false;
    if(!keep)continue;
    int i=nums.size();assert(i<512);
    nums.push_back(x);old[i]=binary_search(P.begin(),P.end(),x);
    for(auto &a:A)a.mask[mod(x,a.p)].set(i);
  }
  assert(old.count()==343);
  cerr<<"range "<<lo<<" "<<hi<<" size "<<nums.size()<<endl;
  for(int t=0;t<(int)nums.size()&&nums[t]<=hi;++t){
    window.reset();required.reset();required[t]=1;
    for(int i=t;i<(int)nums.size()&&nums[i]<=nums[t]+1169;++i)window[i]=1;
    int h=R-K+(int)(window&old).count(),spare=(int)window.count()-K;
    if(h<0||spare<0)continue;
    if(search(0,window,h,spare))return 1;
    cout<<nums[t]<<" "<<nodes<<" "<<(double)clock()/CLOCKS_PER_SEC<<endl;
  }
  for(auto &a:A) cerr<<a.p<<":"<<depths[a.p]<<" ";cerr<<endl;
  cout<<"EXCLUDED "<<R<<" "<<nodes<<endl;
}
