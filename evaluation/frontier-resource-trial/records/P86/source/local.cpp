#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct P{int x,y;};
int d(P a,P b){int x=a.x-b.x,y=a.y-b.y;return x*x+y*y;}
vector<int> nums(const string& path) {
 ifstream f(path);string s((istreambuf_iterator<char>(f)),{});vector<int> out;
 for(size_t i=0;i<s.size();i++)if(isdigit(s[i])) {
  size_t j=i;while(j<s.size()&&isdigit(s[j]))j++;
  out.push_back(stoi(s.substr(i,j-i))); i=j-1;
 }return out;
}
using Bits=__uint128_t;
int count(Bits s){return __builtin_popcountll(uint64_t(s))+__builtin_popcountll(uint64_t(s>>64));}
int first(Bits s){return uint64_t(s)?__builtin_ctzll(uint64_t(s)):64+__builtin_ctzll(uint64_t(s>>64));}
Bits bit(int j){return Bits(1)<<j;}
constexpr int Max=64;
struct Arc{int to;vector<Bits> fit;};
vector<Arc> arcs[Max];
vector<P> choices[Max];
int N;
long remaining;
chrono::steady_clock::time_point deadline;
using Domains=array<Bits,Max>;
bool prune(Domains& domains,deque<int> todo){
 array<bool,Max> queued{};
 for(int i:todo)queued[i]=true;
 while(!todo.empty()){
  int i=todo.front();todo.pop_front();queued[i]=false;
  for(const Arc& a:arcs[i]){
   int j=a.to;Bits old=domains[j],next=0;
   for(Bits s=domains[i];s;s&=s-1)next|=a.fit[first(s)];
   next&=old;
   if(!next)return false;
   if(next!=old){
    domains[j]=next;
    if(!queued[j]){todo.push_back(j);queued[j]=true;}
   }
  }
 }return true;
}
bool solve(Domains& domains){
 if(--remaining<0 || (!(remaining&127)&&chrono::steady_clock::now()>=deadline))return false;
 int i=-1,small=128;
 for(int j=0;j<N;j++){
  int n=count(domains[j]);
  if(n>1&&(n<small||(n==small&&arcs[j].size()>arcs[i].size()))){small=n;i=j;}
 }
 if(i<0)return true;
 for(Bits s=domains[i];s;s&=s-1){
  auto child=domains;
  child[i]=s&-s;
  if(prune(child,{i})&&solve(child)){domains=child;return true;}
  if(remaining<0 || chrono::steady_clock::now()>=deadline)return false;
 }return false;
}
int main(int argc,char**argv){
 deadline=chrono::steady_clock::now()+chrono::seconds(atoi(argv[1]));
 auto f=nums("instance.json"),w=nums(argc>3?argv[3]:"answer.json");
 int side=f[0],best=w[0];N=f[1];mt19937 rng(atoi(argv[2]));
 vector<P> initial;
 for(int i=0;i<N;i++)initial.push_back({w[1+2*i],w[2+2*i]});
 for(int a=0;chrono::steady_clock::now()<deadline;a++){
  int r=4+(a%3);int target=best+1;
  Domains domains{};
  for(int i=0;i<N;i++){
   auto p=initial[i];auto& c=choices[i];c.clear();arcs[i].clear();
   for(int x=max(0,p.x-r);x<min(side,p.x+r+1);x++)
    for(int y=max(0,p.y-r);y<min(side,p.y+r+1);y++){
     P q{x,y};if(d(p,q)>r*r)continue;
     bool allowed=true;
     for(size_t k=2;k<f.size();k+=3)if(d(q,{f[k],f[k+1]})<=f[k+2]*f[k+2])allowed=false;
     if(allowed)c.push_back(q);
    }
   shuffle(c.begin(),c.end(),rng);
   if(a<3)stable_sort(c.begin(),c.end(),[p](P b,P c){return d(p,b)<d(p,c);});
   domains[i]=bit(c.size())-1;
  }
  for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j&&d(initial[i],initial[j])<pow(sqrt(target)+2*r,2)){
   Arc arc{j,vector<Bits>(choices[i].size())};bool binds=false;
   for(size_t p=0;p<choices[i].size();p++)for(size_t q=0;q<choices[j].size();q++){
    if(d(choices[i][p],choices[j][q])>=target)arc.fit[p]|=bit(q);else binds=true;
   }
   if(binds)arcs[i].push_back(move(arc));
  }
  deque<int> start;for(int i=0;i<N;i++)start.push_back(i);
  remaining=12000;
  if(prune(domains,start)&&solve(domains)){
   for(int i=0;i<N;i++)initial[i]=choices[i][first(domains[i])];
   best=2*side*side;
   for(int i=0;i<N;i++)for(int j=0;j<i;j++)best=min(best,d(initial[i],initial[j]));
   ofstream out("answer.tmp");out<<"{\"score\":"<<best<<",\"points\":[";
   for(int i=0;i<N;i++)out<<(i?",":"")<<"["<<initial[i].x<<","<<initial[i].y<<"]";
   out<<"]}\n";out.close();rename("answer.tmp","answer.json");
   system("python3 clock.py seal");
  }
 }
}
