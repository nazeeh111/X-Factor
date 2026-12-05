#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <fstream>
#include <regex>
#include <string>
#include <vector>
using namespace std;
struct P { int x,y; };
int d(P a,P b) { int x=a.x-b.x,y=a.y-b.y; return x*x+y*y; }
uint64_t state;
unsigned rnd(){state^=state<<13;state^=state>>7;state^=state<<17;return state>>12;}
double u(){return (rnd()+0.5)*0x1p-32;}
vector<int> read(const char* f) {
 ifstream in(f); string s((istreambuf_iterator<char>(in)),{}); regex pattern("[0-9]+"); vector<int> a;
 for(sregex_iterator i(s.begin(),s.end(),pattern), e;i!=e;++i)a.push_back(stoi(i->str()));
 return a;
}
constexpr int N=46,S=96;
bool ok[S][S];
vector<P> allowed;
using Set=array<P,N>;
int score(const Set& a){int q=100000;for(int i=0;i<N;++i)for(int j=0;j<i;++j)q=min(q,d(a[i],a[j]));return q;}
void write(const Set& a, int sc) {
 FILE* f=fopen("candidate.tmp","w");
 fprintf(f,"{\"score\":%d,\"points\":[",sc);
 for(int i=0;i<N;i++)fprintf(f,"%s[%d,%d]",i?",":"",a[i].x,a[i].y);
 fprintf(f,"]}\n");fclose(f);
 rename("candidate.tmp","candidate.json");
 printf("%d\n",sc);fflush(stdout);
}
int main(int argc,char**argv){
 state=argc>1?strtoull(argv[1],nullptr,10):20261205;
 int rounds=argc>2?atoi(argv[2]):10000;
 auto ins=read("instance.json");
 for(int y=0;y<S;++y)for(int x=0;x<S;++x){
   P p={x,y};bool valid=true;
   for(size_t i=2;i<ins.size();i+=3) if(d(p,{ins[i],ins[i+1]})<=ins[i+2]*ins[i+2]) valid=false;
   if(valid){ok[x][y]=1;allowed.push_back(p);}
 }
 auto inc=read(argc>3?argv[3]:"incumbent.json");
 Set best;
 for(int i=0;i<N;++i) best[i]={inc[2*i+1],inc[2*i+2]};
 int record=score(best),target=record+1, fail=0;
 Set warm=best;
 long warmEnergy=1000000000;
 for(int round=0;round<rounds;++round){
  Set a=round%5==4?best:warm;
  if(round%19==18){for(int i=0;i<N;++i){int bd=0;for(int t=0;t<50;++t){P p=allowed[rnd()%allowed.size()];int dm=100000;for(int j=0;j<i;++j)dm=min(dm,d(p,a[j]));if(dm>bd){a[i]=p;bd=dm;}}}}
  int goal=target+(fail/12)%4;
  if(round%7==6) goal=target;
  auto pen=[&](int v){int z=max(0,goal-v);return z*z;};
  long energy=0; int local[N]={};
  for(int i=0;i<N;++i)for(int j=0;j<i;++j){int c=pen(d(a[i],a[j])); local[i]+=c;local[j]+=c;energy+=c;}
  Set least=a;long leastEnergy=energy;
  int steps=150000+(round%5)*65000;
  double top= round%9==8?1400: (round%3==2?500:180);
  if (fail<3) top=90;
  double T=top, cooling=pow(0.6/top,1.0/steps);
  for(int t=0;t<steps;++t){
   T*=cooling;
   int i=rnd()%N;
   if(local[i]==0&& (rnd()&3)) continue;
   P p=a[i];
   unsigned r=rnd()%100;
   int rad= r<62?1:(r<88?2:(r<96?5:18));
   p.x=clamp(p.x+int(rnd()%(2*rad+1))-rad,0,S-1);
   p.y=clamp(p.y+int(rnd()%(2*rad+1))-rad,0,S-1);
   if(r==99) p=allowed[rnd()%allowed.size()];
   if(!ok[p.x][p.y]||(p.x==a[i].x&&p.y==a[i].y)) continue;
   int vals[N]; int sum=0;
   for(int j=0;j<N;++j) {vals[j]=pen(d(p,a[j]));sum+=vals[j];}
   sum-=vals[i];
   int delta=sum-local[i];
   if(delta>0&&u()>exp(-delta/T)) continue;
   for(int j=0;j<N;++j) if(j!=i) local[j]+=vals[j]-pen(d(a[i],a[j]));
   local[i]=sum;a[i]=p;energy+=delta;
   if(energy<leastEnergy){leastEnergy=energy;least=a;}
   if(energy<1600 && (energy==0 || t%19==0 || delta<0)){
      int sc=score(a);
      if(sc>record){record=sc;best=a;write(a,sc);fail=-1;target=record+1;warm=a;warmEnergy=1000000000;break;}
   }
  }
  if(fail!=-1 && goal==target && (leastEnergy<warmEnergy||round%23==22)){warm=least;warmEnergy=leastEnergy;}
  ++fail;
 }
 return 0;
}
