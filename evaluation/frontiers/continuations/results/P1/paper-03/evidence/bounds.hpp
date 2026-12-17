// Outward binary64 intervals. Build without fast math or contracted operations.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <stdexcept>
#include <iostream>
#include <iomanip>
#include <cstdlib>
#include <cfloat>
using namespace std;
static_assert(sizeof(double)==8 && numeric_limits<double>::is_iec559 &&
              numeric_limits<double>::digits==53 && FLT_EVAL_METHOD==0);
inline double up(double x) {
    // Adjacent number towards +infinity. Handles either signed zero.
    if (x==0) return numeric_limits<double>::denorm_min();
    uint64_t a;
    memcpy(&a,&x,8);
    a += x<0 ? uint64_t(-1) : 1;
    memcpy(&x,&a,8);
    return x;
}
inline double dn(double x) { return -up(-x); }
struct I {
    double l,h;
    I():l(0),h(0){}
    I(double x):l(x),h(x){}
    I(double a,double b):l(a),h(b){}
    double mid() const {return .5*(l+h);}
    double rad() const {return max(-l,h);}
};
inline I operator+(I a,I b){return {dn(a.l+b.l),up(a.h+b.h)};}
inline I operator-(I a,I b){return {dn(a.l-b.h),up(a.h-b.l)};}
inline I operator-(I a){return {-a.h,-a.l};}
inline I operator*(I a,I b){
    double w=a.l*b.l,x=a.l*b.h,y=a.h*b.l,z=a.h*b.h;
    return {dn(min(min(w,x),min(y,z))),up(max(max(w,x),max(y,z)))};
}
inline I inv(I a){
    if(!(a.l>0)) throw runtime_error("not positive");
    return {dn(1/a.h),up(1/a.l)};
}
inline I operator/(I a,I b){return a*inv(b);}
inline I meet(I a,I b){
    I t{max(a.l,b.l),min(a.h,b.h)};
    if(!(t.l<=t.h)) throw runtime_error("disjoint enclosures");
    return t;
}
inline I root(I a) {
    if(!(a.l>0)) throw runtime_error("bad root");
    return {dn(sqrt(a.l)),up(sqrt(a.h))};
}
inline I point_exp(double x){
    // |x/16|<=1/2. Exponential Taylor to degree 16, then four squarings.
    if(!(abs(x)<=8)) throw runtime_error("exp range");
    I z=I(x)*I(0.0625), s=1;
    for(int i=16;i;--i) s=1+z*s/I(i);
    s=s+I(-1e-18,1e-18);
    for(int i=0;i<4;i++) s=s*s;
    return s;
}
inline I ex(I x){return {point_exp(x.l).l,point_exp(x.h).h};}
inline I point_log(double x) {
    if(!(x>=0.015625 && x<=2)) throw runtime_error("log range");
    // Four square roots, followed by the atanh series. |t|<.14.
    I a(x);
    for(int i=0;i<4;i++) a=root(a);
    I t=(a-1)/(a+1),u=t*t,v=0;
    for(int j=21;j>=1;j-=2)v=1/I(j)+u*v;
    return 32*t*v+I(-1e-16,1e-16);
}
inline I logi(I a){return {point_log(a.l).l,point_log(a.h).h};}
inline I power(I a, int q) {
    I p=1;
    while(q){if(q&1)p=p*a;q>>=1;if(q)a=a*a;}
    return p;
}
inline ostream&operator<<(ostream&o,I a){return o<<"["<<a.l<<","<<a.h<<"]";}
constexpr int N=8;
using Box=array<I,N>;
struct J {
    I x,c;
    Box d;
    J()=default;
    J(double a):x(a),c(a){}
    J(I a,I b):x(a),c(b){}
};
inline J operator+(const J&a,const J&b){
    J t(a.x+b.x,a.c+b.c);
    for(int i=0;i<N;i++)t.d[i]=a.d[i]+b.d[i];
    return t;
}
inline J operator-(const J&a,const J&b){
    J t(a.x-b.x,a.c-b.c);
    for(int i=0;i<N;i++)t.d[i]=a.d[i]-b.d[i];
    return t;
}
inline J operator*(const J&a,const J&b){
    J t(a.x*b.x,a.c*b.c);
    for(int i=0;i<N;i++)t.d[i]=a.d[i]*b.x+b.d[i]*a.x;
    return t;
}
inline J operator/(const J&a,const J&b){
    I r=inv(b.x);
    J t(a.x*r,a.c/b.c);
    for(int i=0;i<N;i++)t.d[i]=(a.d[i]-t.x*b.d[i])*r;
    return t;
}
inline J unary(const J&a,I x,I c,I f){
    J t(x,c);
    for(int i=0;i<N;i++)t.d[i]=a.d[i]*f;
    return t;
}
inline J root(const J&a){I u=root(a.x); return unary(a,u,root(a.c),.5/u);}
inline J ex(const J&a){I u=ex(a.x);return unary(a,u,ex(a.c),u);}
inline J logi(const J&a){return unary(a,logi(a.x),logi(a.c),inv(a.x));}
struct Domain {
    Box b,delta;
    Domain(Box b):b(b){for(int i=0;i<N;i++)delta[i]=b[i]-b[i].mid();}
    J v(int i)const{
        J t(b[i],b[i].mid());t.d[i]=1;return t;
    }
    I taylor(const J&a)const{
        I y=a.c;
        for(int i=0;i<N;i++) y=y+delta[i]*a.d[i];
        return y;
    }
    J sharp(J a)const{
        a.x=meet(a.x,taylor(a));return a;
    }
};
