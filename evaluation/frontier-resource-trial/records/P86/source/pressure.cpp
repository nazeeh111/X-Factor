#include <algorithm>
#include <cmath>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct P {int x,y;};
int d(P a,P b){int x=a.x-b.x,y=a.y-b.y;return x*x+y*y;}
vector<int> readnums(const string& path){
 ifstream f(path);
 string s((istreambuf_iterator<char>(f)),{});vector<int> r;
 for(size_t i=0;i<s.size();i++) if(isdigit(s[i])){
   size_t j=i;while(j<s.size()&&isdigit(s[j]))j++;
   r.push_back(stoi(s.substr(i,j-i)));i=j-1;
 }return r;
}
int main(int argc,char**argv){
 auto begin=chrono::steady_clock::now();
 int seconds=argc>1?atoi(argv[1]):120;
 mt19937 rng(argc>2?atoi(argv[2]):86);
 auto fixture=readnums("instance.json");auto input=readnums(argc>3?argv[3]:"incumbent.json");
 int S=fixture[0],N=fixture[1],best=input[0];
 vector<P> points,allowed;
 vector<vector<bool>> ok(S,vector<bool>(S,true));
 for(int x=0;x<S;x++)for(int y=0;y<S;y++){
  for(size_t i=2;i<fixture.size();i+=3)if(d({x,y},{fixture[i],fixture[i+1]})<=fixture[i+2]*fixture[i+2])ok[x][y]=false;
  if(ok[x][y])allowed.push_back({x,y});
 }
 for(int i=0;i<N;i++)points.push_back({input[2*i+1],input[2*i+2]});
 vector<P> bestp=points,near=points;
 vector<double> cost(2*S*S);double record=1e99;int attempts=0;int pressure=0;
 auto reset=[&](){
   double radius=sqrt(best+1+pressure),step=radius;
   for(int i=0;i<(int)cost.size();i++){
    double g=max(0.,step-sqrt(i));cost[i]=g*g;
   }
 };
 auto save=[&](){
  ofstream f("answer.tmp");
  f<<"{\"score\":"<<best<<",\"points\":[";
  for(int i=0;i<N;i++)f<<(i?",":"")<<"["<<bestp[i].x<<","<<bestp[i].y<<"]";
  f<<"]}\n";f.close();rename("answer.tmp","answer.json");
  cerr<<best<<" after "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"s\n";
  system("python3 clock.py seal");
 };
 reset();
 while(chrono::duration<double>(chrono::steady_clock::now()-begin).count()<seconds){
  int mode=attempts++%12;
  pressure=mode<3?0:mode<6?12:mode<9?25:40;
  reset();record=1e99;
  points=mode<7?near:bestp;
  if(mode==11){
   points.clear();
   for(int i=0;i<N;i++){
    int md=-1;P pick{};
    for(int k=0;k<250;k++){
     P p=allowed[rng()%allowed.size()];int dist=99999;
     for(P a:points)dist=min(dist,d(a,p));
     if(dist>md){md=dist;pick=p;}
    }points.push_back(pick);
   }
  }else if(mode>=7){
   for(int i=0;i<3+(mode-7)*3;i++)points[rng()%N]=allowed[rng()%allowed.size()];
  }
  double energy=0;
  for(int i=0;i<N;i++)for(int j=0;j<i;j++)energy+=cost[d(points[i],points[j])];
  int moves=(mode>=7?1700000:850000);
  double start=mode>=7?1.4:(mode==0?.015:mode==1?.13:mode==2?.25:mode==3?.5:mode==4?1.2:mode==5?.3:.85);
  double t=start;
  for(int m=0;m<moves;m++){
   if(!(m&1023)){
    t=start*pow(.0014/start,(double)m/moves);
    if(chrono::duration<double>(chrono::steady_clock::now()-begin).count()>=seconds)return 0;
   }
   int i=rng()%N;
   P from=points[i],to;
   unsigned roll=rng()%100;
   int k=roll<43?1:roll<74?2:roll<87?4:roll<96?8:17;
   if(roll>=98 && t>.13)to=allowed[rng()%allowed.size()];
   else{
    to={clamp(from.x+int(rng()%(2*k+1))-k,0,S-1),clamp(from.y+int(rng()%(2*k+1))-k,0,S-1)};
    if(!ok[to.x][to.y]||(to.x==from.x&&to.y==from.y))continue;
   }
   double delta=0;
   for(int j=0;j<N;j++)if(i!=j)delta+=cost[d(to,points[j])]-cost[d(from,points[j])];
   if(delta<=0 || (delta<30*t && double(rng())/4294967296.0<exp(-delta/t))){
    points[i]=to;energy+=delta;
    bool newrecord=energy<record-1e-8;
    if(newrecord){record=energy;near=points;}
    if(newrecord || (m&511)==0 || energy<1e-7){
     int obtained=2*S*S;
     for(int a=0;a<N;a++)for(int b=0;b<a;b++)obtained=min(obtained,d(points[a],points[b]));
     if(obtained>best){
      best=obtained;bestp=near=points;save();reset();record=1e99;break;
     }
    }
   }
  }
 }
}
