#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
using std::min;
using std::max;
using std::abs;
static_assert(std::numeric_limits<double>::is_iec559 && std::numeric_limits<double>::digits==53);
constexpr int N=8;
struct I {
    double l,h;
    I():l(0),h(0){}
    I(double x):l(x),h(x){}
    I(double x,double y):l(x),h(y){}
    double mid() const{return (l+h)/2;}
    double width() const{return h-l;}
    double mag() const{return max(abs(l),abs(h));}
};
inline double down(double v){return v-(abs(v)*1e-14+1e-65);}
inline double up(double v){return v+(abs(v)*1e-14+1e-65);}
inline I hull(double a,double b){return {down(a),up(b)};}
inline I operator+(I a,I b){return hull(a.l+b.l,a.h+b.h);}
inline I operator-(I a,I b){return hull(a.l-b.h,a.h-b.l);}
inline I operator-(I a){return {-a.h,-a.l};}
inline I operator*(I a,I b){
    double v=a.l*b.l,w=a.l*b.h,x=a.h*b.l,y=a.h*b.h;
    return hull(min(min(v,w),min(x,y)),max(max(v,w),max(x,y)));
}
inline I inv(I a){assert(a.l>0);return hull(1/a.h,1/a.l);}
inline I operator/(I a,I b){return a*inv(b);}
inline I root(I a){
    assert(a.l>0);
    I y=hull(std::sqrt(a.l),std::sqrt(a.h));
    assert((I(y.l)*y.l).h<=a.l || std::sqrt(a.l)*std::sqrt(a.l)<=a.l || (I(down(y.l))*down(y.l)).h<=a.l);
    y.l=down(y.l);y.h=up(y.h);
    assert((I(y.l)*y.l).h<=a.l && (I(y.h)*y.h).l>=a.h);
    return y;
}
inline I exp_point(double x){
    assert(abs(x)<32);
    I z=I(x)/64;
    I y=1;
    for(int k=18;k>0;--k)y=1+(z*y)/k;
    y=y+I(-1e-21,1e-21);
    for(int k=0;k<6;k++) y=y*y;
    return y;
}
inline I expo(I x){return {exp_point(x.l).l,exp_point(x.h).h};}
inline I log_point(double x){
    assert(x>=0.01 && x<=2);
    I z=root(root(root(root(I(x)))));
    I t=(z-1)/(z+1);
    assert(t.mag()<=0.15);
    I a=t*t,y=0;
    for(int k=23;k>0;k-=2)y=inv(I(k))+a*y;
    return 32*t*y+I(-1e-18,1e-18);
}
inline I logi(I x){return {log_point(x.l).l,log_point(x.h).h};}
inline I power(I x,int n){
    I z=1;
    while(n>0){
        if(n&1)z=z*x;
        n>>=1;
        if(n)x=x*x;
    }
    return z;
}
using Box=std::array<I,N>;
struct J {
    I v,p;
    Box d{};
    J()=default;
    J(double x):v(x),p(x){}
    J(I a,I b):v(a),p(b){}
};
static Box radius;
inline J clamp(J a){
    I t=a.p;
    for(int i=0;i<N;i++) t=t+a.d[i]*radius[i];
    a.v.l=max(a.v.l,t.l);
    a.v.h=min(a.v.h,t.h);
    assert(a.v.l<=a.v.h);
    return a;
}
inline J operator+(const J &x,const J &y){
    J z(x.v+y.v,x.p+y.p);
    for(int i=0;i<N;i++)z.d[i]=x.d[i]+y.d[i];
    return z;
}
inline J operator-(const J &x,const J &y){
    J z(x.v-y.v,x.p-y.p);
    for(int i=0;i<N;i++)z.d[i]=x.d[i]-y.d[i];
    return z;
}
inline J operator*(const J &x,const J &y){
    J z(x.v*y.v,x.p*y.p);
    for(int i=0;i<N;i++)z.d[i]=x.d[i]*y.v+y.d[i]*x.v;
    return z;
}
inline J operator/(const J &x,const J &y){
    I r=inv(y.v);
    J z(x.v*r,x.p/y.p);
    for(int i=0;i<N;i++)z.d[i]=(x.d[i]-z.v*y.d[i])*r;
    return z;
}
inline J chain(J z,const J &x,I df){
    for(int i=0;i<N;i++)z.d[i]=df*x.d[i];
    return z;
}
inline J root(const J &x){
    J z(root(x.v),root(x.p));return chain(z,x,inv(2*z.v));
}
inline J expo(const J &x){
    J z(expo(x.v),expo(x.p));return chain(z,x,z.v);
}
inline J logi(const J &x){
    return chain(J(logi(x.v),logi(x.p)),x,inv(x.v));
}
inline J power(const J &x,int n){
    return chain(J(power(x.v,n),power(x.p,n)),x,n*power(x.v,n-1));
}
