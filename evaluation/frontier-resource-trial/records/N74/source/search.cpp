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
int main(int argc,char**argv){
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
  vector<int> radii;
  for(int i=0;i<S;i++)for(int j=0;j<S;j++)radii.push_back(i*i+j*j);
  sort(radii.begin(),radii.end());
  float edge[256];
  for(int i=0;i<256;i++)edge[i]=exp(-i/15.f);
  for(int run=0;argc<3||run<atoi(argv[2]);run++){
    int target=*upper_bound(radii.begin(),radii.end(),record);
    if(run%7==3) target=*upper_bound(radii.begin(),radii.end(),target+8);
    if(run%7==4) target=*upper_bound(radii.begin(),radii.end(),target+17);
    if(run%7==5) target=*upper_bound(radii.begin(),radii.end(),target+25);
    p=best;
    if(run%7==6){
      for(int i=0;i<N;i++){
        int opt=0, sep=-1;
        for(int r=0;r<200;r++){
          int q=rnd()%M;
          if(!valid[q])continue;
          int s=2*M;
          for(int j=0;j<i;j++)s=min(s,sq(q%S-p[j]%S)+sq(q/S-p[j]/S));
          if(s>sep){sep=s;opt=q;}
        }
        p[i]=opt;
      }
    }
    for(int d=0;d<2*M;d++){
      float diff=max(0.f,sqrtf(target)-sqrtf(d));
      cost[d]=diff*diff;
    }
    int x[N], y[N];
    for(int i=0;i<N;i++){x[i]=p[i]%S;y[i]=p[i]/S;}
    int steps= run%7==6? 2200000 : (run<12?480000:1600000);
    float high = run%7==6?1.7f: (run<6?0.27f: 0.15f + (rnd()%1000)*.0009f);
    float temperature=high;
    float decay=powf(.008f/high, 2048.f/steps);
    float e=0;
    for(int i=0;i<N;i++)for(int j=0;j<i;j++)e+=cost[sq(x[i]-x[j])+sq(y[i]-y[j])];
    for(int s=0;s<steps;s++){
      if((s&2047)==2047){temperature*=decay;}
      unsigned a=rnd();
      int i=a%N, range=((a>>16)&15)<11?1:(((a>>16)&15)<14?3:8);
      int nx,ny;
      if(((a>>20)&511)==0){nx=rnd()%S;ny=rnd()%S;}
      else{
        int w=2*range+1;
        nx=clamp(x[i]+int(rnd()%w)-range,0,S-1);
        ny=clamp(y[i]+int(rnd()%w)-range,0,S-1);
      }
      int q=nx+S*ny;
      if(q==p[i]||!valid[q])continue;
      float de=0;
      for(int j=0;j<N;j++)if(j!=i)
        de+=cost[sq(nx-x[j])+sq(ny-y[j])]-cost[sq(x[i]-x[j])+sq(y[i]-y[j])];
      if(de<=0 || ((de<temperature*17.f) && rnd()<4294967295.f*edge[int(de/temperature*15)])){
        x[i]=nx;y[i]=ny;p[i]=q;e+=de;
        if(e<0.008f || (s&4095)==0){
          int actual=score(p);
          if(actual>record){best=p;record=actual;save(actual);break;}
          if(e<0.008f){
            e=0;
            for(int k=0;k<N;k++)for(int j=0;j<k;j++)e+=cost[sq(x[k]-x[j])+sq(y[k]-y[j])];
          }
        }
      }
    }
    if(run%10==0)fprintf(stderr,"run %d, target %d, energy %.4f\n",run,target,e);
  }
}
