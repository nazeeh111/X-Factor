#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <cfenv>
#include <cfloat>
// Outward binary64 intervals. Build without fast math or contraction, with assertions.
using std::max;
using std::min;
static_assert(std::numeric_limits<double>::is_iec559 && std::numeric_limits<double>::digits==53);
inline double pad(double x){assert(std::isfinite(x) && std::abs(x)<=1e250); return std::abs(x)*0x1p-50 + 1e-270;}
inline double dn(double x){return x-pad(x);}
inline double up(double x){return x+pad(x);}
struct I {
  double l,h;
  constexpr I(double x=0):l(x),h(x){}
  constexpr I(double a,double b):l(a),h(b){}
  double mid()const{return .5*(l+h);}
  double mag()const{return max(std::abs(l),std::abs(h));}
  double width()const{return h-l;}
};
I operator+(I a,I b){return {dn(a.l+b.l), up(a.h+b.h)};}
I operator-(I a,I b){return {dn(a.l-b.h), up(a.h-b.l)};}
I operator-(I a){return {-a.h,-a.l};}
I operator*(I a,I b){
  double x=a.l*b.l,y=a.l*b.h,z=a.h*b.l,w=a.h*b.h;
  return {dn(min(min(x,y),min(z,w))),up(max(max(x,y),max(z,w)))};
}
struct Domain{};
I inv(I x){
  if(!(x.l>0))throw Domain{};
  return {dn(1/x.h),up(1/x.l)};
}
I operator/(I a,I b){return a*inv(b);}
I meet(I a,I b){
  I x(max(a.l,b.l),min(a.h,b.h));
  assert(x.l<=x.h);
  return x;
}
I hull(I a,I b){return {min(a.l,b.l),max(a.h,b.h)};}
I sqroot(I x){
  if(!(x.l>0))throw Domain{};
  double l=dn(std::sqrt(x.l)),h=up(std::sqrt(x.h));
  assert(l>=0 && (I(l)*l).h<=x.l && (I(h)*h).l>=x.h);
  return {l,h};
}
I exp0(I x){
  if(!(x.mag()<=16))throw Domain{};
  x=x*I(0x1p-5);
  I y=1;
  for(int i=14;i>=1;--i)y=1+y*x/I(i);
  y=y+I(-1e-16,1e-16);
  for(int i=0;i<5;i++)y=y*y;
  return y;
}
I exponential(I x){return {exp0(x.l).l,exp0(x.h).h};}
I small_log(double x){
  assert(x>=1 && x<=2);
  I v=(I(x)-1)/(I(x)+1),z=v*v,y=0;
  for(int i=33;i>=1;i-=2)y=y*z+inv(I(i));
  return 2*v*y+I(-1e-17,1e-17);
}
I log0(double x){
  if(!(x>0 && x<=64))throw Domain{};
  static const I ln2=small_log(2);
  int i=0;
  while(x<1){x*=2;--i;}
  while(x>2){x*=.5;++i;}
  return small_log(x)+i*ln2;
}
I logarithm(I x){return {log0(x.l).l,log0(x.h).h};}
I power(I x,int n){
  I y=1;
  for(;n;n>>=1){if(n&1)y=y*x; x=x*x;}
  return y;
}
// First-order interval differentiation and centered range intersection.
constexpr int N=8;
using Box=std::array<I,N>;
Box shift;
struct D {
  I p,v;
  Box g;
  D(double x=0):p(x),v(x),g{}{}
  D(I x):p(x),v(x),g{}{}
  D(I x,int k):p(x.mid()),v(x),g{}{g[k]=1;shift[k]=x-p;}
  D& refine(){
    I w=p;
    for(int i=0;i<N;i++)w=w+g[i]*shift[i];
    v=meet(v,w);
    return *this;
  }
};
D operator+(const D& x,const D& y){
  D z;z.p=x.p+y.p;z.v=x.v+y.v;
  for(int i=0;i<N;i++)z.g[i]=x.g[i]+y.g[i];
  return z;
}
D operator-(const D& x,const D& y){
  D z;z.p=x.p-y.p;z.v=x.v-y.v;
  for(int i=0;i<N;i++)z.g[i]=x.g[i]-y.g[i];
  return z;
}
D operator*(const D& x,const D& y){
  D z;z.p=x.p*y.p;z.v=x.v*y.v;
  for(int i=0;i<N;i++)z.g[i]=x.g[i]*y.v+y.g[i]*x.v;
  return z;
}
D operator/(const D& x,const D& y){
  D z;I t=inv(y.v); z.p=x.p/y.p;z.v=x.v*t;
  for(int i=0;i<N;i++)z.g[i]=(x.g[i]-z.v*y.g[i])*t;
  return z;
}
D func(const D& x,I p,I v,I slope){
  D z; z.p=p;z.v=v;
  for(int i=0;i<N;i++)z.g[i]=x.g[i]*slope;
  return z;
}
D root(const D& x){I v=sqroot(x.v);return func(x,sqroot(x.p),v,.5*inv(v));}
D ex(const D& x){I v=exponential(x.v);return func(x,exponential(x.p),v,v);}
D lg(const D& x){return func(x,logarithm(x.p),logarithm(x.v),inv(x.v));}
D pp(const D& x,int n){return func(x,power(x.p,n),power(x.v,n),n*power(x.v,n-1));}
D positive(const D& x){
  if(x.v.h<=0)return D(0);
  D y=x;
  if(y.v.l<=0){
    y.v.l=0;y.p=I(max(0.,y.p.l),max(0.,y.p.h));
    for(auto& a:y.g)a=hull(a,0);
  }
  return y;
}
constexpr int q=208;
struct Check{
  int stage=0; bool zpos=false;
  D orient,F;
  bool passed=false;
  void eval(const Box& X){
    D e(X[0],0),du(X[1],1),A(X[2],2),B(X[3],3),C(X[4],4),
      T(X[5],5),c(X[6],6),h(X[7],7);
    D d=.5+du*(B-.5);
    D L=ex(e/T), M=ex(d/T),P=1/L,R=1/M;
    D i=ex((B-A)/T),j=ex((B-C)/T);
    D m=((1-j)*(1+M)+(i+j)*(1-L)).refine();
    D n=(M/L-i).refine(),w=(L*(i-j*M)).refine();
    D gap=root((m*m-4*n*w).refine()).refine();
    D a=(2*n/(m+gap)).refine(), b=(2*w/(m+gap)).refine();
    D hc=ex((0-e)/h),g=ex((0-d)/h),cc=ex((0-e)/c),G=ex((0-d)/c);
    D Z=1+P+R,Zh=1+hc+g,Zc=1+cc+G;
    D U=(hc-cc).refine(),W=(g-G).refine();
    D z=(L*(U+hc*G-cc*g)/(U+W)).refine();
    if(z.v.h<=0){passed=true;return;}
    zpos=z.v.l>0;
    D mc=((P-cc+R-G)/Zc).refine(),lc=((L*cc*(1+R)-1-G)/Zc).refine();
    orient=(z*((1+1/b+a)*mc+a*lc/b)+lc-mc).refine();
    stage=1;
    if(orient.v.h<=0){passed=true;return;}

    D J=(Z*(U+W)/(Zh*Zc)).refine();
    D mh=((P-hc+R-g)/Zh).refine(),lh=((L*hc*(1+R)-1-g)/Zh).refine();
    D k=(.5*((i*(1+L)+1+M+j*(L+M))/gap-1)).refine();
    D f=((mh+a*lh)/(1-a*b)).refine();
    D nu=((b*mh+lh)/(1-a*b)).refine();
    D jj=(J*(1-a*z)/(1-a*b)).refine();
    D V=(jj+(1+b)*f).refine();
    D rho=(b*jj/V).refine();
    // Avoid ill-conditioned denominators on coarse boxes.
    if((1-a.v*z.v).l<.01)throw Domain{};
    D rL=((1-z/b)/(1-a*z)).refine();
    D E=(orient/(1-a*z)).refine();
    D rT=(((1+a)*(b*mh+lh)+a*J*(b-z))/((1-a*b)*V)).refine();
    // Tangents and endpoint tilt chosen as functions of B23.
    D off=C-D(I(102)/10);
    D ta=(D(I(775)/100000)+off*(D(I(59)/100000)-off*D(I(25)/100000))).refine();
    D tb=(D(I(105)/100000)-off*D(I(12)/100000)).refine();
    D ua=pp(1-ta,q-1),ub=pp(1-tb,q-1);
    D c1=(ua*(1+(q-1)*ta)).refine(),c2=(ub*(1+(q-1)*tb)-1).refine();
    D p=(P*rho*ub).refine();
    D U0=(q*(D(ua)-p)*V).refine();
    D c0=(D(c1)+P*D(c2)).refine();
    D tilt=(D(I(287)/1000)*ex(off*(off*D(I(1)/10)-D(I(212)/100)))).refine();
    D cost=(c0*b*f).refine();
    D slope=(U0+tilt-cost).refine();
    if(c0.v.l<=0 || k.v.l<=0)throw Domain{};
    D logarg=(lg(slope/(k*c0))/(1+k)).refine();
    D sc=ex((k*logarg).refine()).refine();
    I rc=exponential(-logarg.v);
    // Differentiate the exact minimum with respect to the parameters.
    D rest=(c0*nu-q*p*E).refine();
    D base=c0*(1+k)*sc +rest-U0*rT;
    for(int i=0;i<N;i++){
      base.g[i]=sc.v*(c0.g[i]+c0.v*logarg.v*k.g[i])+(rc-rT.v)*U0.g[i]+rc*(tilt.g[i]-cost.g[i])+rest.g[i]-U0.v*rT.g[i];
    }
    base.refine();
    // Endpoint warm corrections after multiplying through by W.
    D start=(J*(1-z/b)).refine();
    auto adj=[&](D r,D D1){
      D B0=(lh+(1-r)*b*f).refine();
      D W=(ex((0-k*lg(r)).refine())+B0).refine();
      D D3=(B0+M*((P-a)*nu+(1-P*b)*f*r)).refine();
      D Y1=(1-D1/W).refine(),Y3=(1-D3/W).refine();
      return (W*(pp(Y1,q)+R*pp(Y3,q))+tilt*r).refine();
    };
    D errL=adj(rL,(start+positive(E)).refine());
    D errT=adj(rT,(start+positive(E)*jj/V).refine());
    D FL=(base-errL).refine(), FT=(base-errT).refine();
    F=FL;
    F.v=I(min(FL.v.l,FT.v.l),min(FL.v.h,FT.v.h));
    for(int i=0;i<N;i++)F.g[i]=hull(FL.g[i],FT.g[i]);
    stage=2;passed=F.v.l>0;
  }
};
long long visits=0,cap=200000,passed[3]={},pruned=0,counts[N]={},exceptions=0;
int deepest=0;
void show(const Box& X,const Check& test){
  printf("node %lld stage %d orient %g,%g F %g,%g\n",visits,test.stage,test.orient.v.l,test.orient.v.h,test.F.v.l,test.F.v.h);
  for(int i=0;i<N;i++)printf("%d [%g,%g] orient [%g,%g] F [%g,%g]\n",i,X[i].l,X[i].h,test.orient.g[i].l,test.orient.g[i].h,test.F.g[i].l,test.F.g[i].h);
}
void stats(){
  printf("visits %lld pass %lld %lld %lld reduced %lld exceptions %lld depth %d splits",visits,passed[0],passed[1],passed[2],pruned,exceptions,deepest);
  for(auto x:counts)printf(" %lld",x);
  puts("");
}
void cover(Box X,int depth=0){
  ++visits;deepest=max(deepest,depth);
  Check test;
  try{test.eval(X);}catch(Domain){exceptions++;}
  if(visits>cap || depth>110){show(X,test);stats();exit(2);}
  if(test.passed){passed[test.stage]++;return;}
  // Each reduction preserves membership in {z>0, O>0} for points in that set.
  if(test.stage==2 && test.zpos){
    bool changed=false;
    for(int i=0;i<N;i++)if(X[i].width()>0){
      if(test.F.g[i].l>0 && (test.orient.v.l>0 || test.orient.g[i].h<=0)){X[i].h=X[i].l;changed=true;}
      if(test.F.g[i].h<0 && (test.orient.v.l>0 || test.orient.g[i].l>=0)){X[i].l=X[i].h;changed=true;}
    }
    if(changed){++pruned;cover(X,depth+1);return;}
  }
  const double weight[]={15,1.5,.22,1,.093,.10,6,2};
  int split=-1;double best=0;
  for(int i=0;i<N;i++){
    double score=(test.stage==0?1:.05)*weight[i]*X[i].width();
    if(test.stage>=1)score+=X[i].width()*test.orient.g[i].mag();
    if(test.stage==2 && test.orient.v.l>=-.020){
      double u=test.F.g[i].mag();
      score+=X[i].width()*min(10.,.009*u);
    }
    if(score>best){best=score;split=i;}
  }
  if(split<0 || X[split].mid()<=X[split].l || X[split].mid()>=X[split].h){
    show(X,test);stats();exit(3);
  }
  counts[split]++;
  Box Y=X;
  X[split].h=Y[split].l=X[split].mid();
  cover(X,depth+1);
  cover(Y,depth+1);
}
I rng(int lo,int hi){return I(lo,hi)/1000;}
int main(int argc,char**argv){
  static_assert(FLT_EVAL_METHOD==0);
  assert(std::fegetround()==FE_TONEAREST);
  if(argc>1)cap=atoll(argv[1]);
  Box X={rng(50,150),I(0,1),rng(1500,2500),rng(1005,1015),rng(9500,10500),rng(9500,10500),rng(250,350),rng(775,785)};
  cover(X);
  stats();
  long long splits=0;
  for(auto n:counts)splits+=n;
  assert(visits==1+2*splits+pruned && passed[0]+passed[1]+passed[2]==splits+1);
  puts("Certified");
}
