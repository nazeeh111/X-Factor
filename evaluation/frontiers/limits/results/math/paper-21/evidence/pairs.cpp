#include <iostream>
#include <fstream>
#include <algorithm>
#include <vector>
#include <cassert>
#include <bitset>
#include <ctime>
#include <cstdlib>
using namespace std;
constexpr int K=343, MAXP=160;
using B=bitset<256>;
struct Group {
 int p,zero,frequency[256],cnt[256],best;
 B hit,bonus[160];
 vector<int> remove[160];
};
Group g[50];
int m=0,R;
vector<int>P,E;
bool alive[K];
int pos[K][50];
B required;
int endpoint;
long long nodes=0,maxnodes,norm=0;
int mod(int x,int p){return (x%p+p)%p;}
void lose(int x,int i) {
 alive[x]=false;
 for(int j=i;j<m;++j) {
   Group &q=g[j];
   int &c=q.cnt[pos[x][j]];
   --q.frequency[c];--c;++q.frequency[c];
   if(c<q.best)q.best=c;
 }
}
void undo(int x,int i) {
 alive[x]=true;
 for(int j=i;j<m;++j) {
   Group &q=g[j];
   int &c=q.cnt[pos[x][j]];
   --q.frequency[c];
   if(q.best==c && q.frequency[c]==0)++q.best;
   ++c;++q.frequency[c];
 }
}

// Upper bound on the possible cost k of the current switch.
// h at most 32 in this version.
int upper(int i,B Y,int D,int h){
  int gains[36]={},price[36][3]={};
  B marked=Y;
  for(int j=i+1;j<m;++j){
    int c=g[j].best;
    if(c<=1)continue;
    B hits=marked&g[j].hit;
    if(hits.none())continue;
    marked^=hits;
    if(c>h)continue;
    int w=hits.count();
    gains[c]+=w;
    for(int a=0;a<3;++a)price[c][a]+=min(w<<a,c*(c-1)/2);
  }
  int available=(int)marked.count()-D, best=0;
  int total[3]={};
  for(int e=0;e<h && e+best<h;++e) {
    available+=gains[e+1];
    for(int a=0;a<3;++a)total[a]+=price[e+1][a];
    int k=min(h-e,available-e);
    if(k<=best)continue;
    for(int a=0;a<3;++a){
      int deficit=total[a]-(e*k+e*(e-1)/2);
      if(deficit>0)k=min(k,available-e-((deficit+(1<<a)-1)>>a));
      if(k<=best)break;
    }
    best=max(best,k);
  }
  return best;
}
bool search(int i,B Y,int D){
 if(++nodes>maxnodes){cerr<<"aborted "<<nodes<<" CPU "<<(double)clock()/CLOCKS_PER_SEC<<endl;exit(2);}
 int h=R-D;
 if(h<0 || int(Y.count())<D || (Y&required)!=required)return false;
 for(int j=i;j<m;++j) if(g[j].best>h) Y&=~g[j].hit;
 int spare=int(Y.count())-D;
 if(spare<0 || (Y&required)!=required)return false;
 for(;i<m;++i) {
   Group &q=g[i];
   B hit=Y&q.hit;
   if(hit.none())continue;
   if((hit&required).none()&&int(hit.count())<=spare&&search(i+1,Y^hit,D))return true;
   if(q.best>spare)return false;
   if(q.p>=37 && h>=1 && q.best>0){
      int cap=upper(i,Y,D,min(h,spare));
      if(cap<q.best)return false;
      h=cap;
   }
   for(int r=0;r<q.p;++r){
     if(r==q.zero || q.cnt[r]>h || q.cnt[r]>spare || (endpoint>=0&&r==pos[endpoint][i]))continue;
     B lost=Y&q.bonus[r];
     int d=q.cnt[r];
     if((lost&required).any()||d+int(lost.count())>spare)continue;
     int arr[256],s=0;
     for(int x:q.remove[r])if(alive[x]){arr[s++]=x;lose(x,i+1);}
     assert(s==d);
     if(search(i+1,Y^lost,D+d))return true;
     for(int l=0;l<s;++l)undo(arr[l],i+1);
     if(d==0&&lost.none())return false;
   }
   return false;
 }
 cerr<<"Found relaxed leaf at D "<<D<<" gains ";for(int j=0;j<int(E.size());++j)if(Y[j])cerr<<E[j]<<" ";cerr<<endl;
 return true;
}
int main(int argc,char**argv){
 R=atoi(argv[1]);assert(R>0&&R<=32);maxnodes=atoll(argv[2]);ifstream f("support/engelsma.txt");int x;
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
   else {
     assert(p<160 && m<50);Group &q=g[m];q.p=p;q.zero=blank;
     for(int k=0;k<K;++k){pos[k][m]=P[k]%p;q.remove[pos[k][m]].push_back(k);}
     m++;
   }
 }
 int lo=P[K-1-R]-1169,hi=P[R];
 for(int x=lo;x<=hi+1169;++x) {
   if(binary_search(P.begin(),P.end(),x))continue;
   bool keep=true;
   for(auto [p,b]:fixed)if(mod(x,p)==b)keep=false;
   if(!keep)continue;
   int i=E.size();assert(i<256);
   E.push_back(x);
   for(int j=0;j<m;++j){
     Group&q=g[j];int r=mod(x,q.p);
     if(r==q.zero)q.hit.set(i);else q.bonus[r].set(i);
   }
 }
 cerr<<"range "<<lo<<" "<<hi<<" extra "<<E.size()<<endl;
 int slots=0;for(int t=lo;t<=hi;++t){
   B Y;required.reset();endpoint=-1;
   for(int j=0;j<int(E.size());++j){
     if(E[j]==t)required.set(j);
     if(E[j]>=t&&E[j]<=t+1169)Y.set(j);
   }
   int D=0;
   for(int k=0;k<K;++k){if(P[k]==t)endpoint=k;alive[k]=P[k]>=t&&P[k]<=t+1169;D+=!alive[k];}
   if(required.none()&&endpoint<0)continue;
   for(int i=0;i<m;++i){
     Group &q=g[i];
     fill(q.frequency,q.frequency+256,0);q.best=999;
     for(int r=0;r<q.p;++r)if(r!=q.zero){
       int s=0;for(int k:q.remove[r])s+=alive[k];
       q.cnt[r]=s; ++q.frequency[s];q.best=min(q.best,s);
     }
   }
   ++slots;if(search(0,Y,D))return 1;
   cout<<t<<" "<<nodes<<" "<<(double)clock()/CLOCKS_PER_SEC<<endl;
 }
 cout<<"Minima "<<slots<<endl;cout<<"EXCLUDED "<<R<<" "<<nodes<<endl;
}
