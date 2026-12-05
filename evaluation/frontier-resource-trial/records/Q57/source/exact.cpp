#define main annealing_main
#include "search.cpp"
#undef main
using B=uint64_t;
struct Arc {int j; array<B,64> support;};
array<vector<P>,N> candidates;
array<vector<Arc>,N> neighbors;
using Domains=array<B,N>;
int nodes,budget;
bool revise(Domains& sets,int k){
 array<int,N> stack;
 array<bool,N> pending{};
 int n=0;
 if(k<0){for(int i=0;i<N;++i){stack[n++]=i;pending[i]=true;}}
 else {stack[n++]=k;pending[k]=true;}
 while(n){
   int i=stack[--n];pending[i]=false;
   for(const Arc& a:neighbors[i]){
      B old=sets[a.j],cur=old,newSet=0;
      while(cur){int bit=__builtin_ctzll(cur);cur &= cur-1;
         if(a.support[bit]&sets[i])newSet|=B(1)<<bit;
      }
      if(!newSet)return false;
      if(newSet==old)continue;
      sets[a.j]=newSet;
      if(!pending[a.j]){stack[n++]=a.j;pending[a.j]=true;}
   }
 }
 return true;
}
bool solve(Domains& sets,int k){
 if(++nodes>budget || !revise(sets,k))return false;
 int pivot=-1,minCount=65;
 for(int i=0;i<N;++i){
    int n=__builtin_popcountll(sets[i]);
    if(n>1 && (n<minCount || (n==minCount && neighbors[i].size()>neighbors[pivot].size()))){pivot=i;minCount=n;}
 }
 if(pivot<0)return true;
 B remaining=sets[pivot];
 while(remaining && nodes<=budget){
    B selection=remaining&(-remaining);remaining-=selection;
    Domains fresh=sets;fresh[pivot]=selection;
    if(solve(fresh,pivot)){sets=fresh;return true;}
 }
 return false;
}
int main(int argc,char**argv){
 auto obs=read("instance.json");
 for(int y=0;y<S;++y)for(int x=0;x<S;++x){
  P p={x,y};bool valid=true;
  for(size_t i=2;i<obs.size();i+=3)if(d(p,{obs[i],obs[i+1]})<=obs[i+2]*obs[i+2])valid=false;
  if(valid)ok[x][y]=true;
 }
 auto inc=read(argc>1?argv[1]:"answer.json");
 int rounds=argc>2?atoi(argv[2]):500;
 state=argc>3?strtoull(argv[3],nullptr,10):717597;
 Set best;
 for(int i=0;i<N;++i)best[i]={inc[2*i+1],inc[2*i+2]};
 int record=score(best);
 for(int step=0;step<rounds;++step){
   int target=record+1;
   Domains sets;
   for(int i=0;i<N;++i){
     P origin=best[i];int rad=step%6==0?3:4;
     if(step%6>1){origin.x+=int(rnd()%5)-2;origin.y+=int(rnd()%5)-2;}
     vector<P> domain;
     for(int x=max(0,origin.x-rad);x<=min(S-1,origin.x+rad);++x)
       for(int y=max(0,origin.y-rad);y<=min(S-1,origin.y+rad);++y)
         if(ok[x][y] && d(origin,{x,y})<=((step%6==1)?32:rad*rad))domain.push_back({x,y});
     stable_sort(domain.begin(),domain.end(),[&](P a,P b){return d(a,best[i])<d(b,best[i]);});
     if(domain.size()>64)domain.resize(64);
     candidates[i]=domain;
     sets[i]=domain.size()==64?~B(0):(B(1)<<domain.size())-1;
     neighbors[i].clear();
   }
   if(find(sets.begin(),sets.end(),B(0))!=sets.end())continue;
   for(int i=0;i<N;++i)for(int j=0;j<i;++j){
      if(d(best[i],best[j])>1300)continue;
      Arc a{},b{}; a.j=j;b.j=i;bool active=false;
      for(size_t u=0;u<candidates[i].size();++u)for(size_t v=0;v<candidates[j].size();++v)
        if(d(candidates[i][u],candidates[j][v])>=target){a.support[v]|=B(1)<<u;b.support[u]|=B(1)<<v;}
        else active=true;
      if(active){neighbors[i].push_back(a);neighbors[j].push_back(b);}
   }
   nodes=0;budget=step%8==1?220000:45000;
   bool feasible=solve(sets,-1);
   if(step==0)fprintf(stderr,"Local radius 3, target %d: %s (%d nodes)\n",target,
      feasible?"feasible":(nodes>budget?"node budget exhausted":"infeasible"),nodes);
   if(feasible){
      Set attempt=best;
      for(int i=0;i<N;++i)attempt[i]=candidates[i][__builtin_ctzll(sets[i])];
      int sc=score(attempt);
      if(sc>record){record=sc;best=attempt;write(best,record);}
   }
 }
}
