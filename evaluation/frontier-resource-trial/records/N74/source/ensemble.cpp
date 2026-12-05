#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>
using namespace std;
constexpr int N=46, S=96, M=S*S;
array<bool,M> valid;
array<int, N> p, best;
array<float, 2*M> cost;
uint64_t state=483921;
unsigned rnd(){state^=state<<13;state^=state>>7;state^=state<<17;return state>>20;}
vector<int> readInts(const char *file){
  ifstream in(file);
  string s((istreambuf_iterator<char>(in)), {});
  vector<int> a;
  for(size_t i=0;i<s.size();++i) if(isdigit(s[i])){
    int v=0;while(i<s.size()&&isdigit(s[i]))v=v*10+s[i++]-'0';a.push_back(v);
  }
  return a;
}
int sq(int a){return a*a;}
int score(const array<int,N>& a){
  int s=2*M;
  for(int i=0;i<N;i++)for(int j=0;j<i;j++)
    s=min(s,sq(a[i]%S-a[j]%S)+sq(a[i]/S-a[j]/S));
  return s;
}
void save(int s){
  FILE *f=fopen("witness.tmp","w");
  fprintf(f,"{\"score\":%d,\"points\":[",s);
  for(int i=0;i<N;i++)fprintf(f,"%s[%d,%d]",i?",":"",p[i]%S,p[i]/S);
  fprintf(f,"]}\n");fclose(f);rename("witness.tmp","answer.json");
  fprintf(stderr,"found %d\n",s);
  system("python3 check.py answer.json && python3 clock.py seal");
}

struct Branch {array<int,N> points; int quality=0, age=100; float energy=1e20f;};
int main(int argc,char **argv){
  if(argc>1)state=strtoull(argv[1],nullptr,10);
  auto obs=readInts("instance.json"), start=readInts("answer.json");
  for(int j=0;j<M;j++){
    valid[j]=true;
    for(unsigned i=2;i<obs.size();i+=3)
      if(sq(j%S-obs[i])+sq(j/S-obs[i+1])<=sq(obs[i+2]))valid[j]=false;
  }
  for(int i=0;i<N;i++)best[i]=start[1+i*2]+S*start[2+i*2];
  int record=score(best);
  auto reset=[&](){
    for(int i=0;i<N;i++){
      int opt=0, sep=-1;
      for(int r=0;r<120;r++){
        int q=rnd()%M;
        if(!valid[q])continue;
        int s=2*M;
        for(int j=0;j<i;j++)s=min(s,sq(q%S-p[j]%S)+sq(q/S-p[j]/S));
        if(s>sep){sep=s;opt=q;}
      }
      p[i]=opt;
    }
  };
  float edge[256];
  for(int i=0;i<256;i++)edge[i]=exp(-i/15.f);
  constexpr int B=10;
  Branch branches[B];
  for(int run=0;argc<3||run<atoi(argv[2]);run++){
    int k=run%B;
    auto &b=branches[k];
    bool fresh=b.age>24;
    if(fresh){
      if(k%3){
        reset();
      }else{
        p=best;
        int cx=rnd()%S,cy=rnd()%S;
        for(int i=0;i<N;i++)if(sq(p[i]%S-cx)+sq(p[i]/S-cy)<sq(35)){
          int q=rnd()%M;
          if(valid[q])p[i]=q;
        }
      }
      b={p,score(p),0,1e20f};
    }
    p=b.points;
    int target=max(245,b.quality+5);
    if(k%3==0)target=max(target,record+5);
    if(k%3==2)target=max(target,record+8);
    if(b.age%6==4)target+=5;
    float root=sqrtf(target);
    for(int d=0;d<2*M;d++){
      float diff=max(0.f,root-sqrtf(d));
      cost[d]=diff*diff;
    }
    int x[N],y[N];
    float weights[N][N];
    for(int i=0;i<N;i++){
      x[i]=p[i]%S;y[i]=p[i]/S;
      for(int j=0;j<=i;j++)weights[i][j]=weights[j][i]=1.f+(rnd()%101)*.005f;
    }
    const int steps=fresh?2200000:(k%2?520000:1400000);
    float high=fresh?1.8f:.06f+(rnd()%601)*.001f;
    float temperature=high, decay=powf(.007f/high,2048.f/steps);
    float energy=0;
    for(int i=0;i<N;i++)for(int j=0;j<i;j++)energy+=cost[sq(x[i]-x[j])+sq(y[i]-y[j])];
    float lowest=energy;
    auto local=p;
    for(int s=0;s<steps;s++){
      if((s&2047)==2047)temperature*=decay;
      unsigned a=rnd();
      int i=a%N, r=((a>>16)&15)<11?1:(((a>>16)&15)<14?3:9);
      int nx,ny;
      if(((a>>20)&127)==0){nx=rnd()%S;ny=rnd()%S;}
      else{
        int w=2*r+1;
        nx=clamp(x[i]+int(rnd()%w)-r,0,S-1);
        ny=clamp(y[i]+int(rnd()%w)-r,0,S-1);
      }
      int q=nx+S*ny;
      if(q==p[i]||!valid[q])continue;
      float delta=0,weighted=0;
      for(int j=0;j<N;j++)if(j!=i){
        float de=cost[sq(nx-x[j])+sq(ny-y[j])]-cost[sq(x[i]-x[j])+sq(y[i]-y[j])];
        delta+=de;
        weighted+=de*weights[i][j];
      }
      if(weighted<=0 || (weighted<temperature*17.f && rnd()<4294967295.f*edge[int(weighted/temperature*15)])){
        x[i]=nx;y[i]=ny;p[i]=q;energy+=delta;
        if(energy<lowest){local=p;lowest=energy;}
        if(energy<.035f||(s&8191)==0){
          energy=0;
          for(int m=0;m<N;m++)for(int j=0;j<m;j++)energy+=cost[sq(x[m]-x[j])+sq(y[m]-y[j])];
          int actual=score(p);
          if(actual>record){best=p;record=actual;save(actual);break;}
          if(actual>=target)break;
        }
      }
    }
    int actual=score(local);
    if(actual>b.quality || lowest<b.energy || b.age%6==4){
      b.points=local;b.energy=lowest;b.quality=actual;
    }
    if(lowest<0.15f && target>=250 && actual>=235){
      FILE *f=fopen("near.jsonl","a");
      fprintf(f,"[%d,%.6f",actual,lowest);
      for(int q:local)fprintf(f,",%d",q);
      fprintf(f,"]\n");
      fclose(f);
    }
    if(run%10==0)fprintf(stderr,"ensemble %d target %d min penalty %.5f score %d\n",run,target,lowest,actual);
    b.age++;
  }
}
