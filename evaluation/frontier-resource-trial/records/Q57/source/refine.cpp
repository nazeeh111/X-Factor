#define main annealing_main
#include "search.cpp"
#undef main
using V=array<double,2*N>;
vector<int> obstacles;
double goal;
double objective(const V& v,V& g){
 g.fill(0);double e=0;
 for(int i=0;i<2*N;++i){
   double t=v[i]-clamp(v[i],0.0,95.0);e+=4*t*t;g[i]+=8*t;
 }
 for(int i=0;i<N;++i){
  for(int j=0;j<i;++j){
   double x=v[2*i]-v[2*j],y=v[2*i+1]-v[2*j+1],s=x*x+y*y;
   if(s>=goal*goal)continue;
   double r=sqrt(s+1e-20),t=r-goal;
   e+=t*t;double c=2*t/r;
   g[2*i]+=c*x;g[2*i+1]+=c*y;g[2*j]-=c*x;g[2*j+1]-=c*y;
  }
  for(size_t j=2;j<obstacles.size();j+=3) {
   double x=v[2*i]-obstacles[j],y=v[2*i+1]-obstacles[j+1],s=x*x+y*y;
   double lim=obstacles[j+2]+.06;
   if(s>=lim*lim)continue;
   double r=sqrt(s+1e-20),t=r-lim;
   e+=3*t*t;double c=6*t/r;
   g[2*i]+=c*x;g[2*i+1]+=c*y;
  }
 }
 return e;
}
double dot(const V& a,const V& b){double z=0;for(size_t j=0;j<a.size();++j)z+=a[j]*b[j];return z;}
double optimize(V& p){
 constexpr int M=8;
 V g;double e=objective(p,g);
 V sv[M],yv[M];double inv[M],alpha[M];
 int filled=0,slot=0;
 for(int k=0;k<440 && e>1e-12;++k){
  V d=g;
  for(int j=0;j<filled;++j){
    int t=(slot+M-1-j)%M;
    alpha[t]=dot(sv[t],d)*inv[t];
    for(size_t i=0;i<d.size();++i)d[i]-=alpha[t]*yv[t][i];
  }
  if(filled){int t=(slot+M-1)%M;double scale=1/(inv[t]*dot(yv[t],yv[t]));for(auto& x:d)x*=scale;}
  for(int j=filled-1;j>=0;--j){
    int t=(slot+M-1-j)%M;double b=dot(yv[t],d)*inv[t];
    for(size_t i=0;i<d.size();++i)d[i]+=(alpha[t]-b)*sv[t][i];
  }
  double gd=dot(g,d),step=1,ne;V next,ng;
  if(gd<1e-15)break;
  for(;;){
   for(size_t i=0;i<d.size();++i)next[i]=p[i]-step*d[i];
   ne=objective(next,ng);
   if(ne<=e-1e-4*step*gd || step<1e-8)break;
   step*=.5;
  }
  if(ne>=e)break;
  for(size_t i=0;i<d.size();++i){sv[slot][i]=next[i]-p[i];yv[slot][i]=ng[i]-g[i];}
  double sy=dot(sv[slot],yv[slot]);
  if(sy>1e-16){inv[slot]=1/sy;slot=(slot+1)%M;filled=min(M,filled+1);}
  p=next;g=ng;e=ne;
 }
 return e;
}
int main(int argc,char**argv){
 state=argc>1?strtoull(argv[1],nullptr,10):983471;
 int rounds=argc>2?atoi(argv[2]):2400;
 obstacles=read("instance.json");
 for(int y=0;y<S;++y)for(int x=0;x<S;++x){
  P p={x,y};bool valid=true;
  for(size_t i=2;i<obstacles.size();i+=3)if(d(p,{obstacles[i],obstacles[i+1]})<=obstacles[i+2]*obstacles[i+2])valid=false;
  if(valid){ok[x][y]=true;allowed.push_back(p);}
 }
 auto inc=read(argc>3?argv[3]:"answer.json");
 Set best;
 V origin;
 for(int i=0;i<N;++i){
  best[i]={inc[2*i+1],inc[2*i+2]};
  origin[2*i]=best[i].x;origin[2*i+1]=best[i].y;
 }
 int record=score(best);
 V warm=origin;double warmE=1e8;
 for(int round=0;round<rounds;++round){
  V p=round%9==8?origin:warm;
  goal=sqrt(record+1.0)+.10+(round%4)*.12;
  if(round>0){
    double jitter= round%7==6?7:(round%3==2?3:1.4);
    for(auto& x:p)x+=(u()-.5)*2*jitter;
    if(round%13==12){
      int i=rnd()%N;P t=allowed[rnd()%allowed.size()];p[2*i]=t.x;p[2*i+1]=t.y;
    }
  }
  double e=optimize(p);
  if(round%4==0 && (e<warmE || round%64==60)){warmE=e;warm=p;}
  auto target=record+1;
  auto pen=[&](int v){int z=max(0,target-v);return z*z;};
  for(int attempt=0;attempt<3;++attempt){
   Set a;
   for(int i=0;i<N;++i){
    double x=p[2*i]+(attempt?(u()-.5)*1.3:0),y=p[2*i+1]+(attempt?(u()-.5)*1.3:0);
    int ix=clamp((int)lround(x),0,S-1),iy=clamp((int)lround(y),0,S-1);
    double dd=1e9;
    for(int xx=max(0,ix-2);xx<=min(S-1,ix+2);++xx)for(int yy=max(0,iy-2);yy<=min(S-1,iy+2);++yy)if(ok[xx][yy]){
       double z=(x-xx)*(x-xx)+(y-yy)*(y-yy);
       if(z<dd){dd=z;a[i]={xx,yy};}
    }
    if(dd==1e9) a[i]=*min_element(allowed.begin(),allowed.end(),[&](P b,P c){return d(b,{ix,iy})<d(c,{ix,iy});});
   }
   int energy=0,local[N]={};
   for(int i=0;i<N;++i)for(int j=0;j<i;++j){int c=pen(d(a[i],a[j]));local[i]+=c;local[j]+=c;energy+=c;}
   int steps=12000;
   double T=100,cooling=pow(.6/T,1.0/steps);
   for(int t=0;t<steps&&energy;++t){
    T*=cooling;
    int i=rnd()%N;
    if(local[i]==0 && (rnd()&7))continue;
    int rad= (rnd()%6)==0?3:1;
    P q={clamp(a[i].x+int(rnd()%(2*rad+1))-rad,0,S-1),clamp(a[i].y+int(rnd()%(2*rad+1))-rad,0,S-1)};
    if(!ok[q.x][q.y]||d(a[i],q)==0)continue;
    int vals[N],sum=0;
    for(int j=0;j<N;++j){vals[j]=pen(d(q,a[j]));sum+=vals[j];}
    sum-=vals[i];
    int delta=sum-local[i];
    if(delta>0&&u()>exp(-delta/T))continue;
    for(int j=0;j<N;++j)if(j!=i)local[j]+=vals[j]-pen(d(a[i],a[j]));
    local[i]=sum;a[i]=q;energy+=delta;
   }
   if(!energy){
    record=score(a);write(a,record);
    for(int i=0;i<N;++i){origin[2*i]=a[i].x;origin[2*i+1]=a[i].y;}
    warm=origin;warmE=1e8;
    break;
   }
  }
 }
}
