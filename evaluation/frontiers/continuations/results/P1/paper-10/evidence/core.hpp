#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
using namespace std;
using R=int64_t;
using T=__int128;
constexpr int N=8, SHIFT=46;
constexpr R F=R(1)<<SHIFT;
struct Wide {};
void check(bool ok){if(!ok)throw Wide{};}
const R limitR=8000*F;
R cut(T x){check(x>=-limitR&&x<=limitR);return R(x);}
double dbl(R x){return double(x)/F;}
R fl(T x){return cut(x>=0?x/F:-((-x+F-1)/F));}
R ce(T x){return -fl(-x);}
R up(R x,R y){return ce(T(x)*y);}
R dn(R x,R y){return fl(T(x)*y);}
R ud(R x,R y){check(x>=0&&y>0);return cut((T(x)*F+y-1)/y);}
R ld(R x,R y){check(x>=0&&y>0);return cut(T(x)*F/y);}
R ls(R v){
    check(v>0);
    R m=R(sqrt(dbl(v))*F);
    check(m>=0&&m<limitR);
    T x=T(v)*F;
    while(T(m)*m>x)--m;
    while(T(m+1)*(m+1)<=x)++m;
    return m;
}
struct I {
    R l,h;
    I()=default;
    I(R x,R y):l(cut(x)),h(cut(y)){check(l<=h);}
    explicit I(R x):I(x,x){}
    R rad(R mid)const{return max(h-mid,mid-l);}
    R maxabs()const{return max(abs(l),abs(h));}
    R mid()const{return (l+h)/2;}
};
I operator+(I a,I b){return {a.l+b.l,a.h+b.h};}
I operator-(I a,I b){return {a.l-b.h,a.h-b.l};}
I operator-(I a){return {-a.h,-a.l};}
I operator*(I x,I y){
    if(x.l>=0&&y.l>=0)return {dn(x.l,y.l),up(x.h,y.h)};
    if(x.h<=0&&y.h<=0)return (-x)*(-y);
    if(y.l>=0)return {dn(x.l,y.h),up(x.h,x.h<0?y.l:y.h)};
    if(x.l>=0)return y*x;
    if(x.h<=0)return -((-x)*y);
    if(y.h<=0)return -(x*(-y));
    return {min(dn(x.l,y.h),dn(x.h,y.l)),max(up(x.l,y.l),up(x.h,y.h))};
}
I inv(I x){return {ld(F,x.h),ud(F,x.l)};}
I small_div(I x,R d){
    check(d>0&&d<=10000);
    return {(x.l>=0?x.l/d:-((-x.l+d-1)/d)),(x.h>=0?(x.h+d-1)/d:-((-x.h)/d))};
}
I expo(R a){
    check(abs(a)<=8*F);
    I x=small_div(I(a),64),s(F);
    for(int j=10;j>=1;--j)s=I(F)+small_div(x*s,j);
    // |x| <= 1/8. Taylor remainder < 2/(8^11 * 11!) < 2^-46.
    s=s+I(-1,1);
    for(int j=0;j<6;++j)s=s*s;
    return s;
}
I log12(R a){
    check(F<=a&&a<=2*F);
    I x(ld(a-F,a+F),ud(a-F,a+F));
    I s=small_div(I(F),31),z=x*x;
    for(int j=29;j>=1;j-=2)s=small_div(I(F),j)+z*s;
    I y=x*s;
    // 2 atanh(x), omitted tail <= 2/(3^33 *33*(1-1/9)) < 2^-46.
    return y+y+I(0,1);
}
I logr(R x){
    check(x>0&&x<=F);
    static const I ln2=log12(2*F);
    I y(0);
    while(x<F){x+=x;y=y-ln2;}
    return y+log12(x);
}
// Affine form m + sum(d[i]*xi[i]) +/- e, where |xi[i]|<=1.
struct A {
    R m=0,e=0,d[N]={};
    A(int v=0):m(R(v)*F){}
    A(I x,int i=-1):m(x.mid()){
        if(i<0)e=x.rad(m);else d[i]=x.rad(m);
    }
    R rad()const{
        R v=e;
        for(R x:d)v+=abs(x);
        return cut(v);
    }
    I range() const {R r=rad();return {m-r,m+r};}
};
A operator+(const A&a,const A&b){
    A c;c.m=cut(a.m+b.m);c.e=cut(a.e+b.e);
    for(int i=0;i<N;i++)c.d[i]=cut(a.d[i]+b.d[i]);
    return c;
}
A operator-(const A&a){
    A c;c.m=-a.m;c.e=a.e;
    for(int i=0;i<N;i++)c.d[i]=-a.d[i];
    return c;
}
A operator-(const A&a,const A&b){return a+(-b);}
A operator*(const A&a,const A&b){
    A c;
    c.m=dn(a.m,b.m);
    for(int i=0;i<N;i++)c.d[i]=fl(T(a.m)*b.d[i]+T(b.m)*a.d[i]);
    c.e=ce(T(abs(a.m))*b.e+T(abs(b.m))*a.e+T(a.rad())*b.rad())+N+1;
    c.e=cut(c.e);
    return c;
}
A linear(const A& a,I value,I deriv,R factor){
    A c(value);
    R v=deriv.mid(),r=a.rad();
    for(int i=0;i<N;i++)c.d[i]=dn(v,a.d[i]);
    c.e=cut(c.e+N+up(deriv.rad(v),r)+up(abs(v),a.e)+up(factor,up(r,r)));
    return c;
}
A inv(const A& a){
    R l=a.range().l;check(l>0);
    I v=inv(I(a.m)),d=v*v;
    return linear(a,v,-d,ud(d.h,l));
}
A operator/(const A&a,const A&b){return a*inv(b);}
A sqrtA(const A& a){
    R l=a.range().l;check(l>0);
    R b=ls(a.m),p=ls(l);
    I d=inv(I(2*b,2*b+2));
    // sqrt(x)-sqrt(m)-(x-m)/(2sqrt(m))
    // = -(x-m)^2 / (2sqrt(m) (sqrt(m)+sqrt(x))^2)
    return linear(a,I(b,b+1),d,ud(d.h,dn(b+p,b+p)));
}
A expA(const A&a){
    I v=expo(a.m);
    return linear(a,v,v,(expo(a.range().h).h+1)/2);
}
ostream& operator<<(ostream&out,I x){return out<<"["<<dbl(x.l)<<","<<dbl(x.h)<<"]";}
