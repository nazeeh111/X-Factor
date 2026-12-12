// Enclosing power comparison by recursive subdivision and first derivative bounds.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <stdexcept>
using std::max;using std::min;using std::array;
struct Split {};
static_assert(std::numeric_limits<double>::is_iec559 && std::numeric_limits<double>::digits==53,"binary64 required");
static constexpr int N=9;
struct I {
 double l,h;
 I()=default;
 I(double v):l(v),h(v){}
 I(double a,double b):l(a),h(b){}
 double mag()const{return max(-l,h);}
 double mid()const{return (l+h)*0.5;}
 double width()const{return h-l;}
};
I wide(double a,double b){
 double e=0x1p-49*(1+max(-a,b));
 
 return {a-e,b+e};
}
I operator+(I a,I b){return wide(a.l+b.l,a.h+b.h);}
I operator-(I a,I b){return wide(a.l-b.h,a.h-b.l);}
I operator-(I a){return {-a.h,-a.l};}
I operator*(I a,I b){
 double x=a.l*b.l,y=a.l*b.h,z=a.h*b.l,w=a.h*b.h;
 return wide(min(min(x,y),min(z,w)),max(max(x,y),max(z,w)));
}
I inv(I a){if (!(a.l>0)) throw Split{};return wide(1/a.h,1/a.l);}
I operator/(I a,I b){return a*inv(b);}
I isqrt(I a){
 if(!(a.l>0)) throw Split{};
 auto r=wide(std::sqrt(a.l),std::sqrt(a.h));
 if(!(r.l>0 && (I(r.l)*r.l).h<=a.l && (I(r.h)*r.h).l>=a.h)) {
  r={max(0.,r.l-1e-10),r.h+1e-10};
  if(!(r.l>0 && (I(r.l)*r.l).h<=a.l && (I(r.h)*r.h).l>=a.h)) throw Split{};
 }
 return r;
}
I iexp1(double x){
 if(!(std::abs(x)<32)) throw Split{};
 double t=x/64,p=1;
 for(int j=16;j>0;j--) p=1+t*p/j;
 I enclosure=wide(p-1e-13,p+1e-13);
 for(int j=0;j<6;j++)enclosure=enclosure*enclosure;
 return enclosure;
}
I iexp(I x){return {iexp1(x.l).l,iexp1(x.h).h};}
I lognear(double x){
 double z=(x-1)/(x+1),t=z*z,p=0;
 for(int j=31;j>=1;j-=2)p=1./j+t*p;
 return I(2*z*p)+I(-1e-12,1e-12);
}
I ilog1(double x){
 if(!(x>=1./64 && x<=1024))throw Split{};
 int k=0;
 while(x>=2){x*=.5;k++;}
 while(x<1){x*=2;k--;}
 static I ln2=lognear(2);
 return lognear(x)+k*ln2;
}
I ilog(I x){return {ilog1(x.l).l,ilog1(x.h).h};}
I ipow(I x,int n){
 if(x.l<0)throw Split{};
 I y(1);
 for(;n;n>>=1){if(n&1)y=y*x;x=x*x;}
 return y;
}
struct J{
 I v,c;
 array<I,N> d;
 J()=default;
 J(double x):v(x),c(x){d.fill(I(0));}
 J(I x):v(x),c(x){d.fill(I(0));}
 J(I x,int i):v(x),c(x.mid()){
  d.fill(I(0));d[i]=1;
 }
};
using Box=array<I,N>;
double rad[N];
void tighten(J& r){
 double sum=0;
 for(int i=0;i<N;i++)sum+=r.d[i].mag()*rad[i];
 sum+=0x1p-46*(1+sum);
 I cover=r.c+I(-sum,sum);
 r.v={max(r.v.l,cover.l),min(r.v.h,cover.h)};
 if(!(r.v.l<=r.v.h && r.c.mag()<1e25 && r.v.mag()<1e25 && sum<1e25))throw Split{};
}
J operator+(const J& x,const J& y){
 J r;r.v=x.v+y.v;r.c=x.c+y.c;
 for(int i=0;i<N;i++)r.d[i]=x.d[i]+y.d[i];
 tighten(r);return r;
}
J operator-(const J& x,const J& y){
 J r;r.v=x.v-y.v;r.c=x.c-y.c;
 for(int i=0;i<N;i++)r.d[i]=x.d[i]-y.d[i];
 tighten(r);return r;
}
J operator*(const J& x,const J& y){
 J r;r.v=x.v*y.v;r.c=x.c*y.c;
 for(int i=0;i<N;i++)r.d[i]=x.d[i]*y.v+y.d[i]*x.v;
 tighten(r);return r;
}
J operator/(const J& x,const J& y){
 J r;I g=inv(y.v);
 r.v=x.v*g;r.c=x.c/y.c;
 for(int i=0;i<N;i++)r.d[i]=(x.d[i]-r.v*y.d[i])*g;
 tighten(r);return r;
}
J unary(const J& x,I v,I c,I factor){
 J r;r.v=v;r.c=c;
 for(int i=0;i<N;i++)r.d[i]=x.d[i]*factor;
 tighten(r);return r;
}
J logj(const J& x){return unary(x,ilog(x.v),ilog(x.c),inv(x.v));}
J expj(const J& x){I e=iexp(x.v);return unary(x,e,iexp(x.c),e);}
J sqrtj(const J& x){I e=isqrt(x.v);return unary(x,e,isqrt(x.c),.5*inv(e));}
J power(const J& x){return unary(x,ipow(x.v,208),ipow(x.c,208),208*ipow(x.v,207));}
long long calls,leaves[8],splits[N],collapses[N],fail;
long long limit=1000000;
int maxdepth;
double weight[N]={.024,.008,.34,.003,.055,.06,.020,.0045,.95};
int choose(const Box& b){
 int id=-1;double best=0;
 for(int i=0;i<N;i++) if(weight[i]*b[i].width()>best){
  best=weight[i]*b[i].width();id=i;
 }
 return id;
}
void printbox(const Box& b){
 for(auto x:b)std::printf(" [%.8g,%.8g]",x.l,x.h);
 std::puts("");
}
bool examine(Box b, bool side, int depth=0){
 if(++calls%25000==0){std::printf("%lld ",calls);printbox(b);std::fflush(stdout);} if(calls>limit) {printbox(b);return false;}
 maxdepth=max(maxdepth,depth);
 if(depth>120){printbox(b);return false;}
 for(int i=0;i<N;i++)rad[i]=(b[i]-I(b[i].mid())).mag();
 int id=choose(b);
 try{
  J e(b[0],0),d(b[1],1),B12(b[2],2),B13(b[3],3),B23(b[4],4),T(b[5],5),Tc(b[6],6),Th(b[7],7),Y(b[8],8);
  e=e/1000;d=d/1000;Tc=Tc/1000;Th=Th/1000;
  if(side) B13=d+(I(1015)/1000-d)*B13;else B13=B13/1000;
  J h=expj((0-e)/Th),g=expj((0-d)/Th),c=expj((0-e)/Tc),f=expj((0-d)/Tc);
  J H=1+h+g,P=1+c+f;
  J dif=h-c+h*f-c*g;
  if(dif.v.h<=0){leaves[0]++;return true;}
  J L=expj(e/T),M=expj(d/T),l=1/L,w=1/M;
  J Z=1+l+w;
  J I12=expj((B13-B12)/T),I23=expj((B13-B23)/T);
  J K=1+M-I12*(L-1)-I23*(L+M);
  J gap=sqrtj(K*K-4*(I12-I23*M)*(M-I12*L));
  J U=2*(I12-I23*M)/(K+gap),D=(M*(1-U)-L*U)/(1+M*(1-U));
  J x=Z/H-1, y=h*Z/H-l, u=Z*(H-P)/(H*P), v=Z*dif/(H*P);
  J n=y+U*x, z=(c+U)*Z/P-(l+U);
  J X=Z*(1/P-L*h/H), W=D*z+L*n;
  J cond=v*W-Y*X*(U*u-v);
  if(cond.v.h<=0){leaves[1]++;return true;}
  if(b[8].l==b[8].h && b[8].l==2)throw Split{};
  J t=Y*X/W;
  J A=(Y-1)*X, B=L*(v-t*(U*u-v)), C=t*(L+D)*n-(x-L*y);
  if(B.v.h<=0){leaves[2]++;return true;}
  J E=L*y+M*(x+y)+t*(L+M*(1-D))*n;
  J k=(1+(I12*(1+L)+1+M+I23*(L+M))/gap)/2;
  J lam=1/(expj(k*logj(1+t*(1-U*D)))+L*(y+t*n));
  J a=1-lam*A, b2=1-lam*B, c1=1-lam*C, e3=1-lam*E;
  J F=L*y+M*(x+u+y-v)+t*(L*n+M*(1-D)*z);
  J G=L*(power(a)-power(c1))+power(b2)-1+L/M*(power(1-lam*F)-power(e3));
  if(G.v.l>0){leaves[3]++;return true;}
  Box small=b;
  bool move=false;
  for(int i=0;i<N;i++)if(b[i].width()>0){
   if(G.d[i].l>=0 || G.d[i].h<=0){
    small[i]=I(G.d[i].l>=0?b[i].l:b[i].h);
    move=true;collapses[i]++;
   }
  }
  // Restriction to faces is allowed only if those faces are tested for G unconditionally.
  if(move)return examine(small,side,depth+1);
 }catch(const Split&){fail++;}
 if(id<0){std::puts("FAIL");printbox(b);return false;}
 splits[id]++;
 Box lo=b,hi=b;
 lo[id].h=hi[id].l=b[id].mid();
 return examine(hi,side,depth+1) && examine(lo,side,depth+1);
}
int main(int argc,char** argv){
 if(argc>1)limit=std::atoll(argv[1]);
 bool ok=true;
 for(int side=0;side>=0 && ok;side--){
  Box b={I(50,150),side?I(1005,1015):I(500,1005),I(1.5,2.5),
    side?I(0,1):I(1005,1015),I(9.5,10.5),I(9.5,10.5),I(250,350),I(775,785),I(2)};
  ok=examine(b,side);
  if(ok){std::printf("tail side=%d nodes=%lld\n",side,calls); b[8]=I(1,2);ok=examine(b,side);}
 }
 std::printf("%s calls %lld exceptions %lld depth %d\n",ok?"OK":"INCOMPLETE",calls,fail,maxdepth);
 for(auto x:leaves)std::printf("%lld ",x);std::puts(" leaves");
 for(auto x:splits)std::printf("%lld ",x);std::puts(" splits");
 for(auto x:collapses)std::printf("%lld ",x);std::puts(" faces");
 return ok?0:1;
}
