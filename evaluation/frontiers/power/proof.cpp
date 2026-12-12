// Global reduction to a rectangle, followed by a strong-convexity certificate.
// Build as in verify.py. Read proof.md for definitions and analytic enclosures.
// Every accepting leaf certifies positivity or membership of the target face.
// Only strict componentwise descent permits a projection onto a face.
#ifdef __FAST_MATH__
#error "Unsafe floating point optimizations"
#endif
#include <cfenv>
#include <climits>
#include <cfloat>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <limits>
using namespace std;
using U=unsigned long long;
static_assert(CHAR_BIT==8 && sizeof(U)==8 && sizeof(double)==8);
static_assert(numeric_limits<double>::is_iec559 && DBL_MANT_DIG==53 && FLT_EVAL_METHOD==0);
static_assert(numeric_limits<double>::has_denorm==denorm_present);

// Outward rounding after every endpoint operation. In the second build,
// nextafter supplies a separate implementation of the same primitive.
inline double up(double x){
    if(!isfinite(x)||abs(x)>=0x1p990){fprintf(stderr,"arithmetic range\n");exit(2);}
#ifdef PORTABLE_NEIGHBORS
    return nextafter(x,numeric_limits<double>::infinity());
#else
    if (x==0.) return numeric_limits<double>::denorm_min();
    U a; memcpy(&a,&x,8); a+=(x>0?1:-1); memcpy(&x,&a,8); return x;
#endif
}
inline double dn(double x){return -up(-x);}
[[noreturn]] void error(const char* s){fprintf(stderr,"failure %s\n",s);exit(2);}
struct I{
    double l,h;
    I(double x=0):l(x),h(x){}
    I(double a,double b):l(a),h(b){}
    double mag()const{return max(fabs(l),fabs(h));}
    double mid()const{return l+(h-l)*.5;}
    double rad()const{return up(max(h-mid(),mid()-l));}
};
I intersect(I a,I b){
    double l=max(a.l,b.l),h=min(a.h,b.h);
    if(!(l<=h)) error("empty interval");
    return {l,h};
}
I operator+(I a,I b){return {dn(a.l+b.l),up(a.h+b.h)};}
I operator-(I a){return {-a.h,-a.l};}
I operator-(I a,I b){return a+(-b);}
I operator*(I a,I b){
    double p=a.l*b.l,q=a.l*b.h,r=a.h*b.l,s=a.h*b.h;
    return {dn(min(min(p,q),min(r,s))),up(max(max(p,q),max(r,s)))};
}
I inv(I a){if(!(a.l>0))error("divisor");return {dn(1/a.h),up(1/a.l)};}
I operator/(I a,I b){return a*inv(b);}
I sqrti(I a){if(!(a.l>0))error("sqrt");return {dn(sqrt(a.l)),up(sqrt(a.h))};}

// Avoid relying on platform exp, log or pow rounding accuracy.
// The rational checks for both remainders are in point.py.
I exp1(double x){
    if(!(abs(x)<=32))error("exp argument");
    I a(max(0.,dn(abs(x)/64)),up(abs(x)/64)),t(1);
    for(int i=15;i>=1;--i)t=1+t*a/i;
    t=t+I(0,0x1p-58);
    for(int i=0;i<6;++i)t=t*t;
    return x<0?inv(t):t;
}
I expi(I a){return {exp1(a.l).l,exp1(a.h).h};}
I log1(double x){
    if(!(x>=.12&&x<=1.0001))error("log argument");
    I z=sqrti(sqrti(x));
    I a=(1-z)/(1+z),t=a*a,s(0);
    if(a.mag()>.27)error("log ratio");
    for(int k=39;k>=1;k-=2)s=inv(k)+s*t;
    return -8*a*s+I(-0x1p-60,0x1p-60);
}
I logi(I a){return {log1(a.l).l,log1(a.h).h};}
I power(I a,int q){
    if(!(a.l>=0))error("power sign");
    I s=1;
    for(;q;q>>=1){
        if(q&1)s=s*a;
        if(q>1)a=a*a;
    }
    return s;
}
constexpr int D=8;
using Box=array<I,D>;

// First derivatives with respect to all eight inputs.
struct T{
    I v; Box g;
    T(double x=0):v(x),g{}{}
    T(I x):v(x),g{}{}
};
T operator+(const T&a,const T&b){
    T c(a.v+b.v); for(int i=0;i<D;++i)c.g[i]=a.g[i]+b.g[i];return c;
}
T operator-(const T&a,const T&b){
    T c(a.v-b.v); for(int i=0;i<D;++i)c.g[i]=a.g[i]-b.g[i];return c;
}
T operator-(const T&a){
    T c(-a.v); for(int i=0;i<D;++i)c.g[i]=-a.g[i];return c;
}
T operator*(const T&a,const T&b){
    T c(a.v*b.v); for(int i=0;i<D;++i)c.g[i]=a.g[i]*b.v+a.v*b.g[i];return c;
}
T scaled(const T&a,I value,I multiplier){
    T c(value);for(int i=0;i<D;++i)c.g[i]=a.g[i]*multiplier;return c;
}
T operator/(const T&a,const T&b){
    I k=inv(b.v);T c(a.v*k);
    for(int i=0;i<D;++i)c.g[i]=(a.g[i]-c.v*b.g[i])*k;
    return c;
}
T sqrti(const T&a){I b=sqrti(a.v);return scaled(a,b,inv(2*b));}
T expi(const T&a){I b=expi(a.v);return scaled(a,b,b);}
T logi(const T&a){return scaled(a,logi(a.v),inv(a.v));}
I clip(I a,double low,double hi){return intersect(a,{low,hi});}
void bound(I&a,double l,double h){a=clip(a,l,h);}
void bound(T&a,double l,double h){bound(a.v,l,h);}

// a,b,c,e,f encode the five nontrivial likelihood ratios divided by warm2.
// In this struct e is a difference coefficient, not the second energy.
template<typename F>
struct Eval{
    F a,b,c,e,f,L,M,scale;
};
template<typename F>
Eval<F> geometry(const array<F,D>&X){
    // e, d/physical segment, Tc, Tb, B12, B13, B23, r
    F e=(1+2*X[0])/20, B=(201+2*X[5])/200;
    F d=.5+(B-.5)*X[1],Tc=(5+2*X[2])/20,Tb=9.5+X[3],A=1.5+X[4],C=9.5+X[6],r=X[7];
    F L=expi(e/Tb),M=expi(d/Tb),Z=1+1/L+1/M;
    // y and x are conductance ratios for edges 12 and 23 versus edge 13.
    F y=expi((B-A)/Tb),x=expi((B-C)/Tb);
    F z=1-x*L,u=y*(1+L)+1-M-x*(L+M),v=M-y*L;
    F gap=sqrti(u*u+4*z*v);
    F p=(u+gap)/(2*z),m=-2*v/(u+gap);
    bound(p,dn(1.45),3);bound(m,-.375,0);
    F alpha=(M+x*(M+L)+m*z)/gap;
    F decay=expi(alpha*logi(r));
    F bc=1/Tc,bh=F(40)/31;
    F ch=expi(-e*bh),gh=expi(-d*bh),zh=1+ch+gh;
    F cc=expi(-e*bc),gc=expi(-d*bc),zc=1+cc+gc;
    F h1=1/zh-1/Z, h3=1/(M*Z)-gh/zh;
    F w1=1/zc-1/zh, w3=gh/zh-gc/zc;
    // h1, -h3 and w1, -w3 are coordinates of N and V before evolution.
    F ls=(1-r)/(p-m);
    F hn=ls*(p*h3-h1),wn=ls*(p*w3-w1);
    F cold1=r*(h1+w1)+m*(hn+wn);
    F warm1=r*h1+m*hn, warm2=L*(r*(h3-h1)+(1-m)*hn);
    F a=warm2-cold1,b=L*(r*(w1-w3)-(1-m)*wn);
    F c=warm2-warm1, t=warm2+M*(r*h3+hn);
    F f=t+M*(r*w3+wn);
    bound(warm2,0,1);
    F scale=decay*Z/(1+decay*Z*warm2);
    return {a,b,c,t,f,L,M,scale};
}

// Every power in the *closed* dyadic strip is covered simultaneously.
constexpr int Q=208;
constexpr int FRAC=591749,BITS=20;
constexpr double OFFSET=double(FRAC)/(1<<BITS);
I order(int q){return {q+OFFSET,q+OFFSET+0x1p-20};}
I pp(I z,int q){
    // Positivity of the true ratio follows from the Markov dynamics.
    if(z.h<=0)error("nonpositive likelihood");
    I a(max(0.,z.l),max(0.,z.h)), answer=power(a,q);
    for (int k=BITS-1;k>=0;--k){
        a=I(a.l>0?dn(sqrt(a.l)):0,up(sqrt(a.h)));
        if((FRAC>>k)&1)answer=answer*a;
    }
    // The residual exponent lies between zero and 2^-BITS.
    return answer*I(min(1.,a.l),max(1.,a.h));
}
T pp(const T&x,int q){return scaled(x,pp(x.v,q),order(q)*pp(x.v,q-1));}

// Two-variable second derivatives for the final rectangle.
struct J{
    I v,x,y,xx,xy,yy;
    J(double a=0):v(a){}
    J(I a,I b,I c,I d,I e,I f):v(a),x(b),y(c),xx(d),xy(e),yy(f){}
};
J operator+(J a,J b){
    return {a.v+b.v,a.x+b.x,a.y+b.y,a.xx+b.xx,a.xy+b.xy,a.yy+b.yy};
}
J operator-(J a){return {-a.v,-a.x,-a.y,-a.xx,-a.xy,-a.yy};}
J operator-(J a,J b){return a+(-b);}
J operator*(J a,J b){
    return {a.v*b.v,a.x*b.v+a.v*b.x,a.y*b.v+a.v*b.y,
            a.xx*b.v+2*a.x*b.x+a.v*b.xx,
            a.xy*b.v+a.x*b.y+a.y*b.x+a.v*b.xy,
            a.yy*b.v+2*a.y*b.y+a.v*b.yy};
}
J comp(J a,I value,I u,I v){
    return {value,u*a.x,u*a.y,u*a.xx+v*a.x*a.x,u*a.xy+v*a.x*a.y,u*a.yy+v*a.y*a.y};
}
J operator/(J a,J b){
    I v=inv(b.v);
    return a*comp(b,v,-v*v,2*v*v*v);
}
J sqrti(J a){
    I v=sqrti(a.v);return comp(a,v,inv(2*v),-inv(4*v*a.v));
}
J expi(J a){
    I v=expi(a.v);return comp(a,v,v,v);
}
J logi(J a){return comp(a,logi(a.v),inv(a.v),-inv(a.v*a.v));}
void bound(J&a,double l,double h){bound(a.v,l,h);}
J pp(J a,int q){
    return comp(a,pp(a.v,q),order(q)*pp(a.v,q-1),order(q)*order(q-1)*pp(a.v,q-2));
}

template<class F> F gapQ(Eval<F> X){
    F s=X.scale;
    return pp(1-s*X.a,Q)-pp(1-s*X.c,Q)+(pp(1-s*X.b,Q)-1)/X.L+
           (pp(1-s*X.f,Q)-pp(1-s*X.e,Q))/X.M;
}
template<class F> array<F,8> pack(Eval<F> X){return {X.a,X.b,X.c,X.e,X.f,X.L,X.M,X.scale};}

// Intersect the natural interval extension with the mean-value enclosure.
I centered(I mid,const T&v,const Box&x){
    double total=0;
    for(int i=0;i<D;i++)total=up(total+up(x[i].rad()*v.g[i].mag()));
    return intersect(v.v,mid+I(-total,total));
}

U visits=0,leaves=0,monos=0,limit=1000000,adj=0;
int high=0;
void print(const Box&x){
    for(auto p:x)printf("[%.11g %.11g] ",p.l,p.h);puts("");fflush(stdout);
}
const array<I,2> region={I(363./512,366./512),I(2545./8192,2548./8192)};
void prove(Box x,int depth){
    visits++;high=max(high,depth);
    if(visits>limit||depth>240){print(x);error("incomplete");}
    if(visits%50000==0){printf("n=%llu top=%d\n",visits,high);fflush(stdout);}
    const int corner[6]={1,1,0,0,1,1};
    bool at=true;
    for(int i=0;i<6;i++)if(x[i].l!=corner[i]||x[i].h!=corner[i])at=false;
    if(at && x[6].l>=region[0].l && x[6].h<=region[0].h && x[7].l>=region[1].l && x[7].h<=region[1].h){
        adj++;return;
    }
    auto W=geometry(x);
    if(W.a.h<=0||W.b.h<=0){leaves++;return;}
    Box mid;
    array<T,D> d;
    for(int i=0;i<D;i++){mid[i]=x[i].mid();d[i]=T(x[i]);d[i].g[i]=1;}
    auto ctr=geometry(mid);auto data=geometry(d);
    auto C=pack(ctr);auto G=pack(data);
    for(int i=0;i<8;i++)G[i].v=centered(C[i],G[i],x);
    auto [a,b,c,e,f,L,M,s]=G;
    if(a.v.h<=0||b.v.h<=0){leaves++;return;}
    T delta=gapQ(Eval<T>{a,b,c,e,f,L,M,s});
    if(delta.v.l>0){leaves++;return;}
    I middle=gapQ(ctr);
    if(middle.h<0){printf("negative %g\n",middle.h);print(mid);error("counterexample");}
    if(centered(middle,delta,x).l>0){leaves++;return;}
    // All selected derivative signs hold throughout the original box.
    int changed=0;
    for(int i=0;i<D;++i)if(x[i].l<x[i].h){
        if(delta.g[i].l>0){x[i]=x[i].l;changed++;}
        else if(delta.g[i].h<0){x[i]=x[i].h;changed++;}
    }
    if(changed){monos++;prove(x,depth+1);return;}
    // Heuristic only for split order. Both halves must pass.
    int j=-1;double maxerr=0;
    for(int i=0;i<D;i++){
        double err=x[i].rad()*(a.g[i].mag()+b.g[i].mag()+0.03*s.g[i].mag()+0.1*c.g[i].mag());
        if(x[i].l<x[i].h&&err>maxerr){maxerr=err;j=i;}
    }
    if(j<0){printf("unresolved %g %g\n",middle.l,middle.h);print(x);error("no coordinate");}
    double t=x[j].mid();if(t<=x[j].l||t>=x[j].h)error("tiny");
    Box y=x;
    x[j].h=y[j].l=t;
    if(j==0||j==1||j==4||j==5)swap(x,y);
    prove(x,depth+1);prove(y,depth+1);
}

unsigned curv=0;
void curvature(I x,I y,int h){
    if(h>30 || ++curv>300000)error("curvature incomplete");
    array<J,D> input{1,1,0,0,1,1,0,0};
    input[6].v=x;input[6].x=1;
    input[7].v=y;input[7].y=1;
    J g=gapQ(geometry(input));
    constexpr double mu=1./1024;
    I a=g.xx-mu,b=g.yy-mu;
    if(h==0)printf("root curvature %.8g %.8g %.8g %.8g %.8g %.8g\n",g.xx.l,g.xx.h,g.xy.l,g.xy.h,g.yy.l,g.yy.h);
    // Sylvester criterion and upper bounds for the two pure derivatives.
    if(a.l>0&&(a*b-g.xy*g.xy).l>0&&g.xx.h<4096&&g.yy.h<4096)return;
    if((x.h-x.l)>(y.h-y.l)*48){
        curvature(I(x.l,x.mid()),y,h+1);curvature(I(x.mid(),x.h),y,h+1);
    }else{
        curvature(x,I(y.l,y.mid()),h+1);curvature(x,I(y.mid(),y.h),h+1);
    }
}

int main(){
    if(fegetround()!=FE_TONEAREST)error("rounding mode");
    volatile double smallest=numeric_limits<double>::min();
    if(smallest*.5==0||up(0.)<=0)error("subnormals");
    for(double x : {-1.,-.125,-0.,0.,.125,1.})
        if(up(x)!=nextafter(x,numeric_limits<double>::infinity()))error("format");
    curvature(region[0],region[1],0);
    printf("curvature passes %u\n",curv);fflush(stdout);
    Box x; x.fill(I(0,1));x[7]=I(.125,1);
    prove(x,0);
    if(adj==0||visits!=2*(leaves+adj)-1+monos)error("tree accounting");
    printf("orders %.17g %.17g visits=%llu collapsed=%llu leaves=%llu depth=%d rectangle=%llu\n",
           order(Q).l,order(Q).h,visits,monos,leaves,high,adj);
}
