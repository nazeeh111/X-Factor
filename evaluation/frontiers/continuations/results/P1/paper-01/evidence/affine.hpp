// Symmetric affine enclosures, one shared noise variable per input.
// All non-heuristic arithmetic is integer, unit 2^-43.
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <stdexcept>
using I = int64_t;
using Wide = __int128;
constexpr I S=I(1)<<43, LIMIT=1024*S;
constexpr int dimensions=9;
struct Refine {};
inline I ab(I x){return x<0?-x:x;}
inline I cap(Wide x){if(x>LIMIT||x< -LIMIT)throw Refine(); return (I)x;}
inline I mul(I a,I b){return cap((Wide(a)*b)/S);}
inline I up(I a,I b){if(a<0||b<0)throw Refine();return cap((Wide(a)*b+S-1)/S);} // nonnegative
inline I divd(I a,I b){if(b<=0)throw Refine();return cap(Wide(a)*S/b);}
inline I divu(I a,I b){if(a<0||b<=0)throw Refine();return cap((Wide(a)*S+b-1)/b);} // nonnegative
struct Bounds { I lo,hi; };
struct A {
    I c=0,e=0,w=0,v[dimensions]={};
    explicit A(I x=0):c(x){}
    I hi()const{return c+w;}
    I lo()const{return c-w;}
    I norm()const{return ab(c)+w;}
    void seal(){
        w=e;
        for(I x:v)w+=ab(x);
        cap(norm());
    }
    static A input(int n,I lo,I hi){
        A z((lo+hi)/2);
        z.v[n]=std::max(z.c-lo,hi-z.c);
        z.seal(); return z;
    }
    A linear(I center,I deriv,I err)const{
        A z(center);
        for(int i=0;i<dimensions;i++)z.v[i]=mul(v[i],deriv);
        z.e=err+up(e,ab(deriv))+dimensions;
        z.seal();return z;
    }
};
const A one(S);
inline A operator+(const A& x,const A& y){
    A z(x.c+y.c);
    for(int i=0;i<dimensions;i++)z.v[i]=x.v[i]+y.v[i];
    z.e=x.e+y.e;z.seal();return z;
}
inline A operator-(const A& x,const A& y){
    A z(x.c-y.c);
    for(int i=0;i<dimensions;i++)z.v[i]=x.v[i]-y.v[i];
    z.e=x.e+y.e;z.seal();return z;
}
inline A operator*(const A& x,const A& y){
    A z(mul(x.c,y.c));
    for(int i=0;i<dimensions;i++)
        z.v[i]=cap((Wide(x.c)*y.v[i]+Wide(y.c)*x.v[i])/S);
    z.e=up(ab(x.c),y.e)+up(ab(y.c),x.e)+up(x.w,y.w)+dimensions+1;
    z.seal();return z;
}
inline A recip(const A& x){
    if(x.lo()<=0)throw Refine();
    I m=divd(S,x.c), d=divd(m,x.c);
    // 1/(c+h) = 1/c - h/c² + h²/(c²(c+h)).
    I du=divu(m+1,x.c);
    I er=1+up(du-d,x.w)+up(du,divu(up(x.w,x.w),x.lo()));
    return x.linear(m,-d,er);
}
inline A operator/(const A& x,const A& y){return x*recip(y);}
inline I root_floor(I z){
    if(z<=0)throw Refine();
    Wide u=Wide(z)*S;
    I m=I(std::sqrt((double)u));
    if(m<0||m>LIMIT)throw Refine();
    while(Wide(m)*m>u)--m;
    while(Wide(m+1)*(m+1)<=u)++m;
    return m;
}
inline A root(const A& x){
    if(x.lo()<=0)throw Refine();
    I m=root_floor(x.c), u=root_floor(x.lo());
    if(!m||!u)throw Refine();
    I d=divd(S,2*(m+1)), du=divu(S,2*m);
    // identity: remainder magnitude = h²/[2 sqrt(c) (sqrt(c+h)+sqrt(c))²].
    I er=1+up(du-d,x.w)+up(du,divu(up(x.w,x.w),mul(m+u,m+u)));
    return x.linear(m,d,er);
}
inline Bounds expscalar(I x){
    if(ab(x)>8*S)throw Refine();
    // exp(|x|/8): Horner to degree 16, 2/17! < 2^-43
    I l=S,h=S;
    for(int i=16;i>=1;--i){
        l=S+mul(l,ab(x))/(8*i);
        h=S+(up(h,ab(x))+8*i-1)/(8*i);
    }
    ++h;
    if(x<0){I t=divd(S,h);h=divu(S,l);l=t;}
    for(int i=0;i<3;i++){l=mul(l,l);h=up(h,h);}
    return {l,h};
}
inline A ex(const A& x){
    auto b=expscalar(x.c);
    I h=expscalar(x.hi()).hi;
    I er=b.hi-b.lo+up(b.hi-b.lo,x.w)+(up(h,up(x.w,x.w))+1)/2;
    return x.linear(b.lo,b.lo,er);
}
// log on [1,2], via 2 atanh((z-1)/(z+1)).
inline Bounds log2range(I z){
    if(z<S||z>2*S)throw Refine();
    I t=divd(z-S,z+S),u=divu(z-S,z+S), t2=mul(t,t),u2=up(u,u);
    I l=0,h=0;
    for(int i=27;i>=1;i-=2){
        l=S/i+mul(l,t2);h=(S+i-1)/i+up(h,u2);
    }
    return {2*mul(l,t),2*up(h,u)+1}; // tail <= 2*3^-29/(29*(1-1/9))
}
inline Bounds logscalar(I x){
    if(x<=0||x>2*S)throw Refine();
    static const Bounds log2=log2range(2*S);
    int n=0;
    while(x<S){x*=2;++n;}
    auto a=log2range(x);
    return {a.lo-n*log2.hi,a.hi-n*log2.lo};
}
inline A logarithm(const A& x){
    if(x.lo()<=0)throw Refine();
    auto b=logscalar(x.c);
    I d=divd(S,x.c);
    I er=(b.hi-b.lo)+up(1,x.w)+(divu(up(x.w,x.w),mul(x.lo(),x.lo()))+1)/2;
    return x.linear(b.lo,d,er);
}
