#define main anneal_main
#include "solve.cpp"
#undef main
#include <deque>
using Mask = uint64_t;
struct Arc{ int dst, reverse; array<Mask,49> support{}; };
using Domains = array<Mask,64>;
int main(int argc,char**argv){
 auto in=ints("instance.json"),ans=ints("answer.json");
 int side=in[0],n=in[1],target=argc>1?atoi(argv[1]):ans[0]+1;
 int radius=argc>2?atoi(argv[2]):2;
 int limit=argc>3?atoi(argv[3]):80000;
 vector<vector<P>> options(n);
 vector<vector<Arc>> links(n);
 Domains initial{};
 for(int i=0;i<n;i++){
   P a={ans[2*i+1],ans[2*i+2]};
   for(int x=max(0,a.x-radius);x<=min(side-1,a.x+radius);x++)
   for(int y=max(0,a.y-radius);y<=min(side-1,a.y+radius);y++){
      bool ok=true;
      for(size_t k=2;k<in.size();k+=3) if(ds({x,y},{in[k],in[k+1]})<=in[k+2]*in[k+2])ok=false;
      if(ok)options[i].push_back({x,y});
   }
   stable_sort(options[i].begin(),options[i].end(),[&](P p,P q){return ds(p,a)<ds(q,a);});
   initial[i]=(Mask(1)<<options[i].size())-1;
 }
 for(int i=0;i<n;i++)for(int j=0;j<i;j++){
   Arc ij{j,int(links[j].size())}, ji{i,int(links[i].size())};
   bool constrained=false;
   for(size_t a=0;a<options[i].size();a++)for(size_t b=0;b<options[j].size();b++){
      if(ds(options[i][a],options[j][b])>=target){ij.support[a]|=Mask(1)<<b;ji.support[b]|=Mask(1)<<a;}
      else constrained=true;
   }
   if(constrained){links[i].push_back(ij);links[j].push_back(ji);}
 }
 auto propagate=[&](Domains &dom,deque<int> pending){
   while(!pending.empty()){
     int i=pending.front();pending.pop_front();
     for(const Arc &arc:links[i]){
       int j=arc.dst; Mask allowed=0;
       for(Mask a=dom[i];a;a&=a-1){
         allowed|=arc.support[__builtin_ctzll(a)];
         if((allowed&dom[j])==dom[j])break;
       }
       if((allowed&dom[j])==dom[j])continue;
       if(!(dom[j]&=allowed))return false;
       pending.push_back(j);
     }
   }
   return true;
 };
 int nodes=0;
 auto search=[&](auto&& self, Domains cur)->bool{
    if(++nodes>limit)return false;
    int i=-1,smallest=100;
    for(int j=0;j<n;j++){
       int count=__builtin_popcountll(cur[j]);
       if(count>1 && (count<smallest || (count==smallest && links[j].size()>links[i].size()))){i=j;smallest=count;}
    }
    if(i<0){initial=cur;return true;}
    for(Mask a=cur[i];a&&nodes<limit;a&=a-1){
       Domains next=cur;next[i]=a&-a;
       if(propagate(next,{i}) && self(self,next))return true;
    }
    return false;
 };
 deque<int> all;
 for(int i=0;i<n;i++)all.push_back(i);
 if(!propagate(initial,all) || !search(search,initial)){
    fprintf(stderr,"No witness for target %d radius %d after %d nodes\n",target,radius,nodes);
    return 1;
 }
 vector<P> p(n);
 int score=1000000;
 for(int i=0;i<n;i++){
   p[i]=options[i][__builtin_ctzll(initial[i])];
   for(int j=0;j<i;j++)score=min(score,ds(p[i],p[j]));
 }
 if(score<=ans[0])return 0;
 FILE*f=fopen("answer.tmp","w");fprintf(f,"{\"score\":%d,\"points\":[",score);
 for(int i=0;i<n;i++)fprintf(f,"%s[%d,%d]",i?",":"",p[i].x,p[i].y);
 fprintf(f,"]}\n");fclose(f);rename("answer.tmp","answer.json");
 fprintf(stderr,"Score %d after %d nodes\n",score,nodes);
}
