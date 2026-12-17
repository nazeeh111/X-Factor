#include <iostream>
#include <array>
#include <algorithm>
#include <vector>
using namespace std;
using ll=long long;
struct Stats {
 long long raw=0,good=0,badgen=0,gaps=0,ends=0;
 int maxc=0,maxm=0,maxq=0,minE=1000000000;
};
bool scan(int m,int a,int b,int Q,Stats &stats) {
 int C=Q*m;
 if(a%m==0) {++stats.badgen; return true;}
 for(int v=0;v<=b;v+=a)
   if((b-v)%m==0){++stats.badgen;return true;}
 stats.good++;
 stats.maxm=max(stats.maxm,m);
 vector<int> p(m,Q+1);
 for(int y=0;y<C+m;y+=b)
   for(int v=y;v<C+m;v+=a)p[v%m]=min(p[v%m],v/m);
 vector<array<int,2>> events;
 for(int u=0;u<m;u++)if(p[u]<=Q)events.push_back({u,p[u]});
 int L=0,D=1;
 for(int q=1;q<=Q;q++){
   int base=(q-1)*m, lastGen=-1;
   auto check=[&](int next){
     int c=base+next;
     int count=c-max(b,base+lastGen+1);
     if(count<=0)return true;
     stats.gaps+=count;
     stats.ends++;
     int E=3*L-q*D+m-next;
     stats.minE=min(stats.minE,E);
     stats.maxc=max(stats.maxc,c);
     stats.maxq=max(stats.maxq,q);
     if(E<0)cerr<<"NEGATIVE "<<m<<" "<<a<<" "<<b<<" "<<c<<" E "<<E<<endl;
     return E>=0;
   };
   for(auto [u,k]:events){
     if(k==q)++D;
     if(k<q){
       if(!check(u))return false;
       lastGen=u;
       ++L;
     }
   }
   if(!check(m))return false;
 }
 return true;
}

int main(int argc,char** argv){
for(int d=3;d<=6;d++){
 if(argc>1 && d>argv[1][0]-'0') continue;

 int r=d-1,cap=2*d*d-2*d+1;
 ll loops=0,hit=0, gen=0, ks=0,full=0,distinct=0,jsc=0,air=0,at=0;
 vector<array<int,3>> classes;
 int key[7][64];
 for(int n=1;n<=r;n++)for(int t=1;t<=cap;t++){
    int u=0;
    while((u+1)*(u+2)/2<=d*t+n*r-1)u++;
    key[n][t]=min(r,u-t);
 }
 for(int T=1;T<cap;T++)
 for(int H=1;H<=T;H++)
 for(int e=2-d;e<=d-2;e++) if(e && (H<T || e>0)){
  int K=d*T+e, Q=d*T+d*d+r*r, J=d*H+r*r+d;
  for(int t=T+1;t<=cap;t++)if(key[r][t]+(r-1)*r<=0)continue;else
  for(int delta=1;delta<=r;delta++) if(delta+e>=1 && delta+e<=r && key[r][t]+key[r][t-T]+(r-2)*r>0)
  for(int j=0;j<=J-H;j++){
   ++loops;
   int M=(t+1)*(j+1)+(t-T+1)*H+1;
   int S=(d*t-delta)*H+j*K;
   for(int z=H-(j*T)%H;z*M<=S;z+=H){
    if(S%z)continue;
    int m=S/z,a=m+d;
    if((T*a+e)%H)continue;
    int b=(T*a+e)/H,p=(z+j*T)/H;
    ++hit;
    if(p+t>Q)continue;
    int maxk=min(J-H-j, ((Q+1-p-t)*m-1)/b);
    if(maxk<0)continue;
    ++air;
    int rep[7]={}, cost[7]={};
    for(int y=0;y<=J && y*b<(Q+1)*m;y++){
     for(int s=m-(y*b)%m;s<=d*cap;s+=m){
      int x=s/d+1, u=x*d-s;
      if(u>=d||x>cap)continue;
      int val=x*a+y*b;
      if(val>=(Q+1)*m)continue;
      if(!cost[u]||cost[u]>val)cost[u]=val,rep[u]=x;
     }
    }
    if(rep[delta]!=t||rep[delta+e]!=t-T)continue;
    ++at;
    int cnt=0,sum=0;
    for(int u=1;u<=r;u++)cnt+=rep[u]>0;
    for(int u=1;u<=r;u++)if(rep[u]){
      int gain=key[cnt][rep[u]];
      sum+= (u==delta || u==delta+e)?gain:max(0,gain);
    }
    if(sum<=0)continue;
    ++gen;ks+=maxk+1;
    classes.push_back({m,b,-Q});
    full+= (ll)m*(Q+1-p-t);
    jsc+=(ll)(1+Q)*(1+J);
   }
  }
 }
 sort(classes.begin(),classes.end());

 Stats stats;
 int pm=-1,pb=-1;
 for(auto [m,b,negQ]:classes){
   if(m==pm&&b==pb)continue;
   pm=m;pb=b;
   ++distinct;
   if(!scan(m,m+d,b,-negQ,stats))return 1;
 }
 cout<<d<<" loops "<<loops<<" hit "<<hit<<" air "<<air<<" at "<<at<<" gen "<<gen<<" distinct "<<distinct<<" bad "<<stats.badgen<<" good "<<stats.good<<" gaps "<<stats.gaps<<" ends "<<stats.ends<<" maxm "<<stats.maxm<<" maxq "<<stats.maxq<<" maxc "<<stats.maxc<<" minE "<<stats.minE<<endl;
}
}
