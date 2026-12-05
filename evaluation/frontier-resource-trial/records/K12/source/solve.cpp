#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct P{ int x,y; };
int ds(P a,P b){int x=a.x-b.x,y=a.y-b.y;return x*x+y*y;}
vector<int> ints(const char* path){
 ifstream f(path); string s((istreambuf_iterator<char>(f)),{}); vector<int> o;
 for(size_t i=0;i<s.size();){if(s[i]>='0'&&s[i]<='9'){size_t j=i;while(j<s.size()&&s[j]>='0'&&s[j]<='9')j++;o.push_back(stoi(s.substr(i,j-i)));i=j;}else i++;}return o;
}
uint64_t rng=907031;
unsigned rnd(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng>>32;}
double u(){return (rnd()+0.5)/4294967296.;}
int main(int argc,char**argv){
 if(argc>1)rng=strtoull(argv[1],nullptr,10);
 int cycles=argc>2?atoi(argv[2]):10000;
 int strategy=argc>4?atoi(argv[4]):0;
 int stop_score=argc>3?atoi(argv[3]):1000000;
 const char* answer_path=argc>5?argv[5]:"answer.json";
 const string temp_path=string(answer_path)+".tmp";
 auto in=ints("instance.json"),ans=ints(answer_path);
 int side=in[0],n=in[1],best=ans[0]; vector<P> elite(n),p;
 for(int i=0;i<n;i++)elite[i]={ans[2*i+1],ans[2*i+2]};
 vector<unsigned char> ok(side*side,1);
 vector<P> options;
 for(int x=0;x<side;x++)for(int y=0;y<side;y++){
    for(size_t k=2;k<in.size();k+=3)if(ds({x,y},{in[k],in[k+1]})<=in[k+2]*in[k+2])ok[x*side+y]=0;
    if(ok[x*side+y])options.push_back({x,y});
 }
 auto save=[&](int score){FILE*f=fopen(temp_path.c_str(),"w");fprintf(f,"{\"score\":%d,\"points\":[",score);
 for(int i=0;i<n;i++)fprintf(f,"%s[%d,%d]",i?",":"",p[i].x,p[i].y);
 fprintf(f,"]}\n");fclose(f);rename(temp_path.c_str(),answer_path);fprintf(stderr,"score %d\n",score);};
 auto baseline=ints("incumbent.json");
 vector<P> guide=elite;
 double guide_energy=1.e99;
 const int initial_best=best;
 for(int cycle=0;cycle<cycles;cycle++){
   p=elite;
   if(strategy==2){
      int phase=cycle%36;
      if(phase==0){
         if(cycle%72==0)
            for(int i=0;i<n;i++)p[i]={baseline[2*i+1],baseline[2*i+2]};
         guide=p;guide_energy=1.e99;
      }else p=guide;
   }
   if(strategy==1 && cycle%11==5)
     for(int i=0;i<n;i++)p[i]={baseline[2*i+1],baseline[2*i+2]};
   if(strategy==1 && cycle%11==6)
     for(int i=0;i<n;i++)if(rnd()%4==0){
       P a=p[i],b={clamp(a.x+int(rnd()%17)-8,0,side-1),clamp(a.y+int(rnd()%17)-8,0,side-1)};
       if(ok[b.x*side+b.y])p[i]=b;
     }
   const int target=strategy==2? initial_best+3+(cycle/36%4)*4 : best+1+(strategy?int((cycle%7)*4):(cycle%8==7?8:0));
   double cost[2000]={};
   for(int j=0;j<target;j++){double v=sqrt(target)-sqrt(j);cost[j]=v*v+(strategy && cycle%3==0?.014:0);}
   auto pen=[&](int d){return d<target?cost[d]:0.;};
   int length=cycle<8?500000:1800000;
   double start=cycle==0?.27: (cycle%4==0?1.8:cycle%4==1?.45:cycle%4==2?.8:.25);
   if(strategy==1 && (cycle%11==5 || cycle%11==6))start=2.5;
   if(strategy==2)start=cycle%36==0?4.0:((cycle%3==0)?1.5:((cycle%3==1)?.4:.15));
   double end=strategy?.002:.007;
   double temp=start;
   double energy=0;
   if(strategy==2)for(int i=0;i<n;i++)for(int j=0;j<i;j++)energy+=pen(ds(p[i],p[j]));
   for(int it=0;it<length;it++){
     if(it%512==0)temp=start*pow(end/start,double(it)/length);
     int k=rnd()%n; P a=p[k],b;
     unsigned mode=rnd()%100;
     if(mode<2)b=options[rnd()%options.size()];
     else{
       int rad=mode<80?1:mode<93?2:mode<98?4:8;
       b={clamp(a.x+int(rnd()%(2*rad+1))-rad,0,side-1),clamp(a.y+int(rnd()%(2*rad+1))-rad,0,side-1)};
       if((a.x==b.x&&a.y==b.y)||!ok[b.x*side+b.y])continue;
     }
     double delta=0;int closest=1000000;
     for(int j=0;j<n;j++)if(j!=k){int d=ds(b,p[j]);closest=min(closest,d);delta+=pen(d)-pen(ds(a,p[j]));}
     if(delta>0&&u()>=exp(-delta/temp))continue;
     p[k]=b;
     if(strategy==2){
       energy+=delta;
       if(energy<guide_energy-1.e-7){guide_energy=energy;guide=p;}
     }
     if(closest>best){
       int score=closest;
       for(int i=0;i<n&&score>best;i++)for(int j=0;j<i&&score>best;j++)score=min(score,ds(p[i],p[j]));
       if(score>best){best=score;elite=p;save(score);if(best>=stop_score)return 0;if(best>=target)break;}
     }
   }
 }
 return 0;
}
