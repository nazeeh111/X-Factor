#define main anneal_main
#include "search.cpp"
#undef main
#include <numeric>
#include <sstream>
using Mask=__uint128_t;
using Domains=array<Mask,N>;
int cnt(Mask m){return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(m>>64));}
int low(Mask m){return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));}
struct Arc { int j; vector<Mask> support; };
array<vector<Arc>,N> arcs;
array<vector<int>,N> loc;
int work, limit;
bool revise(Domains& d, uint64_t touched){
  while(touched){
    int j=__builtin_ctzll(touched);
    touched &= touched-1;
    for(auto& a:arcs[j]){
      int k=a.j;
      Mask supported=0;
      for(Mask t=d[j]; t; t&=t-1){
        supported |= a.support[low(t)];
        if((supported&d[k])==d[k])break;
      }
      Mask reduced=d[k]&supported;
      if(!reduced)return false;
      if(reduced!=d[k]){d[k]=reduced;touched|=1ull<<k;}
    }
  }
  return true;
}
bool solve(Domains& d){
  if(++work>limit)return false;
  int index=-1, minCount=128;
  unsigned tie=0;
  for(int i=0;i<N;i++){
    int c=cnt(d[i]);
    if(c<=1||c>minCount)continue;
    unsigned r=rnd();
    if(c<minCount || r>tie){index=i;minCount=c;tie=r;}
  }
  if(index<0){for(int i=0;i<N;i++)p[i]=loc[i][low(d[i])];return true;}
  Mask remaining=d[index];
  while(remaining&&work<=limit){
    int c=low(remaining);
    if((rnd()&3)==0){
      int skip=rnd()%cnt(remaining);
      Mask t=remaining;
      while(skip--)t&=t-1;
      c=low(t);
    }
    Mask singleton=Mask(1)<<c;
    remaining^=singleton;
    Domains next=d;
    next[index]=singleton;
    if(revise(next,1ull<<index)&&solve(next))return true;
  }
  return false;
}
int distance(int a,int b){return sq(a%S-b%S)+sq(a/S-b/S);}
int main(int argc,char** argv){
  if(argc>1)state=strtoull(argv[1],nullptr,10);
  auto obs=readInts("instance.json");
  auto start=readInts("answer.json");
  for(int j=0;j<M;j++){
    valid[j]=true;
    for(unsigned i=2;i<obs.size();i+=3)
      if(sq(j%S-obs[i])+sq(j/S-obs[i+1])<=sq(obs[i+2]))valid[j]=false;
  }
  for(int i=0;i<N;i++)best[i]=start[1+i*2]+S*start[2+i*2];
  int record=score(best);
  vector<array<int,N>> variants{best};
  ifstream in("near.jsonl");
  string line;
  vector<pair<float,array<int,N>>> ranked;
  while(getline(in,line)){
    replace(line.begin(),line.end(),',',' ');
    line[0]=' ';
    istringstream ss(line);
    int actual; float penalty;
    ss>>actual>>penalty;
    array<int,N> variant;
    for(int &p:variant)ss>>p;
    sort(variant.begin(),variant.end());
    if(none_of(ranked.begin(),ranked.end(),[&](auto& row){return row.second==variant;}))
      ranked.push_back({penalty,variant});
  }
  sort(ranked.begin(),ranked.end());
  for(auto &row:ranked)variants.push_back(row.second);
  vector<int> radii;
  for(int i=0;i<S;i++)for(int j=0;j<S;j++)radii.push_back(i*i+j*j);
  sort(radii.begin(),radii.end());
  for(int run=0;argc<3||run<atoi(argv[2]);run++){
    int radius=3+(run/variants.size())%3;
    array<int,N> center=variants[run%variants.size()];
    if(run>int(3*variants.size()))center=best;
    int target=*upper_bound(radii.begin(),radii.end(),record);
    if(run%4==3)target=*upper_bound(radii.begin(),radii.end(),target+2);
    Domains d{};
    for(int i=0;i<N;i++){
      loc[i].clear();arcs[i].clear();
      int px=center[i]%S,py=center[i]/S;
      for(int y=max(0,py-radius);y<min(S,py+radius+1);y++)for(int x=max(0,px-radius);x<min(S,px+radius+1);x++)
        if(valid[x+S*y])loc[i].push_back(x+S*y);
      sort(loc[i].begin(),loc[i].end(),[&](int a,int b){return distance(a,center[i])<distance(b,center[i]);});
      d[i]=(Mask(1)<<loc[i].size())-1;
    }
    for(int i=0;i<N;i++)for(int j=0;j<i;j++){
      if(distance(center[i],center[j])>sq(int(sqrt(target))+4*radius+2))continue;
      Arc a{j,vector<Mask>(loc[i].size())},b{i,vector<Mask>(loc[j].size())};
      bool interact=false;
      for(unsigned k=0;k<loc[i].size();k++)for(unsigned l=0;l<loc[j].size();l++)
        if(distance(loc[i][k],loc[j][l])>=target){a.support[k]|=Mask(1)<<l;b.support[l]|=Mask(1)<<k;}
        else interact=true;
      if(interact){arcs[i].push_back(move(a));arcs[j].push_back(move(b));}
    }
    work=0;limit= run%4==2?180000:35000;
    if(revise(d,(1ull<<N)-1)&&solve(d)){
      int actual=score(p);
      if(actual>record){best=p;variants[0]=best;record=actual;save(actual);}
    }
    fprintf(stderr,"repair %d radius %d target %d nodes %d\n",run,radius,target,work);
  }
}
