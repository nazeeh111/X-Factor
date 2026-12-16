#include <iostream>
#include <fstream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <cstdlib>
#include <cstdint>
using namespace std;
constexpr int K=343;
int P[K];
bool isprime(int p){
for(int q=2;q*q<=p;++q)if(p%q==0)return false;
return p>=2;
}
int mod(int x,int p){return ((x%p)+p)%p;}
struct Mask{
 unsigned long long w[2];
 bool empty()const{return !(w[0]|w[1]);}
 int pop()const{return __builtin_popcountll(w[0])+__builtin_popcountll(w[1]);}
 void add(int x){w[x/64]|=1ULL<<(x%64);}
 Mask without(Mask m)const{return {w[0]&~m.w[0],w[1]&~m.w[1]};}
 bool subset(Mask m)const{return !(w[0]&~m.w[0])&&!(w[1]&~m.w[1]);}
};
struct Move{
 vector<int> lost;
 Mask kill{};
 int r;
};
struct Level{
 int p;
 vector<Move> moves;
};
int B,lo;
vector<Level> L;
vector<int> U;
bool removed[K];
unsigned long long counts[90],nodes=0;
double limit;
void dfs(int i,int d,Mask y){
 if((++nodes&1048575ULL)==0&&double(clock())/CLOCKS_PER_SEC>limit){cerr<<"Time exceeded, nodes "<<nodes<<endl;for(int i=0;i<L.size();++i)cerr<<L[i].p<<":"<<counts[i]<<" ";cerr<<endl;exit(2);}
 int n=y.pop();
 if(n<d||n<lo)return;
 if(i==L.size()){
 cerr<<"leaf "<<d<<" "<<n<<endl;
 for(int j=0;j<K;++j)if(!removed[j])cerr<<P[j]<<" ";
 for(int j=0;j<U.size();++j)if((y.w[j/64]>>(j%64))&1)cerr<<U[j]<<" ";
 cerr<<endl;exit(1);}
 ++counts[i];
 for(auto &m:L[i].moves){
 int nd=d;
 int temp[60];
 Mask yy=y.without(m.kill);
 int mx=min(B,yy.pop());
 if(mx<d||yy.pop()<lo)continue;
 for(int j:m.lost)if(!removed[j]){
 if(nd==mx){nd=mx+1;break;}
 temp[nd++]=j;
 }
 if(nd>mx)continue;
 for(int a=d;a<nd;++a)removed[temp[a]]=true;
 dfs(i+1,nd,yy);
 for(int a=d;a<nd;++a)removed[temp[a]]=false;
 if(nd==d&&yy.pop()==n) break;
 }
}
int main(int argc,char**argv){
 ifstream f("support/engelsma.txt"); for(int &x:P){f>>x;x/=2;}
 B=atoi(argv[1]);lo=atoi(argv[2]);limit=atof(argv[3]);
 vector<int> ps; vector<pair<int,int>> fixed;
 for(int p=3;p<=K;++p)if(isprime(p)){
 vector<int> cnt(p);for(int x:P)++cnt[x%p];
 if(count(cnt.begin(),cnt.end(),0)>1)continue;
 int r=find(cnt.begin(),cnt.end(),0)-cnt.begin();assert(r<p);
 cnt[r]=999;
 if(*min_element(cnt.begin(),cnt.end())>B)fixed.emplace_back(p,r);
 else ps.push_back(p);
 }
 auto allowed=[&](int x){for(auto [p,r]:fixed)if(mod(x,p)==r)return false;return true;};
 for(int s=P[K-1-B]-1169;s<=P[B];++s)if(allowed(s)){
 L.clear();U.clear();int d=0;
 for(int j=0;j<K;++j){removed[j]=P[j]<s||P[j]>s+1169;d+=removed[j];}
 for(int x=s;x<=s+1169;++x)if(allowed(x)&&!binary_search(P,P+K,x))U.push_back(x);
 assert(U.size()<=128);
 Mask y{};for(int j=0;j<U.size();++j)y.add(j);
 for(int p:ps){
 vector<Move> A(p);
 for(int r=0;r<p;++r) A[r].r=r;
 for(int j=0;j<K;++j)if(!removed[j])A[P[j]%p].lost.push_back(j);
 for(int j=0;j<U.size();++j)A[mod(U[j],p)].kill.add(j);
 if(any_of(A.begin(),A.end(),[](auto &m){return m.lost.empty()&&m.kill.empty();}))continue;
 A.erase(remove_if(A.begin(),A.end(),[&](auto &m){return m.r==mod(s,p)||m.lost.size()+d>B;}),A.end());
 sort(A.begin(),A.end(),[](auto &m,auto &n){return m.lost.size()<n.lost.size();});
 L.push_back({p,A});
 }
 auto n0=nodes;
 dfs(0,d,y);
 cout<<s<<" "<<d<<" "<<U.size()<<" "<<nodes-n0<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
 cout<<"total "<<nodes<<endl;
}
