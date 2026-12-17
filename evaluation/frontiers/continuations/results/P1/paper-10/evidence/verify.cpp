#include "core.hpp"
// Branch over the physical parameters. The nontrivial interval of relative
// decay times is certified by supporting planes in plane.hpp.
// All scientific tests use fixed-point enclosures from core.hpp.
using Box=array<I,N>;
struct Chord { A first,R; };  // first probability difference, negative of the third
Chord chord(const A& x,const A& y,const A& X,const A& Y){
    A g=x-X,h=y-Y,n=y*(1+X)-Y*(1+x);
    A z=inv((1+x+y)*(1+X+Y)); return {(g+h)*z,n*z};
}
struct Data {
    A l,m,a,d,R0,R1,S0,S1,Y0,Y1,Z,L,M,k,A0,D0;
};
Data model(const Box &b){
    A e(b[0],0),d(b[1],1),b12(b[2],2),b13(b[3],3),b23(b[4],4),t(b[5],5),tc(b[6],6),th(b[7],7);
    A beta=inv(t),hc=inv(tc),hh=inv(th);
    A L=expA(e*beta),M=expA(d*beta),Z=1+inv(L)+inv(M);
    // Divide conductances by the one on edge 13.
    A A12=expA((b13-b12)*beta),C=expA((b13-b23)*beta);
    A aa=1-C*L,nn=A12*(1+L)+1-M-C*(L+M),cc=M-A12*L;
    A gap=sqrtA(nn*nn+4*aa*cc);
    A v=(nn+gap)/(2*aa),u=(-2*cc)/(nn+gap);
    A k=(C*L+(1+C)*M+aa*u)/gap;
    A h=expA(-e*hh),g=expA(-d*hh),c=expA(-e*hc),f=expA(-d*hc);
    auto H=chord(inv(L),inv(M),h,g);
    auto V=chord(h,g,c,f);
    A iv=inv(v-u),an=(H.R*v-H.first)*iv,bn=(H.first-u*H.R)*iv;
    A av=(V.R*v-V.first)*iv,bv=(V.first-u*V.R)*iv;
    // Scale this quotient by 16 to limit the reciprocal remainder factor.
    A l=(16*(1-u)*av)/(16*(v-1)*bv);
    A Y0=L*(1-u)*an,Y1=L*(v-1)*bn;
    A R0=Y0-u*an, R1=Y1+v*bn;
    A S0=Y0+M*an,S1=(M-L*(v-1))*bn;
    A a=R1+v*bv,dd=L*(v-1)*bv;
    A m=(R0-u*av)/a;
    return {l,m,a,dd,R0,R1,S0,S1,Y0,Y1,Z,L,M,k,R0-u*av,L*(1-u)*av};
}
R p208(R x){
    x=max(R(0),x);
    auto mul=up;
    R p=x;
    for(int j=0;j<4;j++)p=mul(p,p);
    R p16=p;
    for(int j=0;j<2;j++)p=mul(p,p);
    R p64=p;
    p=mul(p,p);
    return mul(mul(p,p64),p16);
}
long long calls=0,nodes=0,failwide=0,checked=0,passed=0;
int maxdepth=0;
long long maxnodes=200000;
double splitcnt[N]={};

#include "plane.hpp"
Box initial;
void dump(const Box&b){
    for(auto x:b)cerr<<x<<" ";
    cerr<<'\n';
}
void dump(const Data&q){
    for(auto f:{q.l,q.m,q.a,q.d,q.R0,q.R1,q.S0,q.S1,q.Y0,q.Y1,q.Z,q.L,q.M,q.k}){
        cerr<<f.range()<<" ("<<dbl(f.e)<<") ";
    }cerr<<"\n";
}
void status(){
    cerr<<"nodes "<<nodes<<" broad "<<failwide<<" checked "<<checked<<" passed "<<passed<<" timecalls "<<calls<<" depth "<<maxdepth<<"\nsplits ";
    for(double x:splitcnt)cerr<<x<<" ";
    cerr<<"\n";
}
void cover(Box b,int depth=0){
    if(b[1].l>b[3].h)return;
    b[1].h=min(b[1].h,b[3].h);b[3].l=max(b[3].l,b[1].l);
    if(++nodes>=maxnodes||depth>150){status();dump(b);try{dump(model(b));}catch(Wide&){}exit(2);}
    maxdepth=max(depth,maxdepth);
    // Approximate split priorities only. Both children must pass.
    double w[N]={1.,2.,.6,.03,.4,.5,1.5,.05};
    double score[N];
    for(int j=0;j<N;j++)score[j]=w[j]*(b[j].h-b[j].l)/(initial[j].h-initial[j].l);
    try{
        Data q=model(b);
        if((q.m-q.l).range().h<=0)return;
        Plane box(q,b[4].mid());R lo=max(F/8,q.l.range().l),hi=min(F,q.m.range().h);
        if(hi<=lo)return;
        checked++;
        if(box.time(lo,hi,6)){passed++;return;}
    }catch(Wide&){failwide++;}
    int i=max_element(score,score+N)-score;
    splitcnt[i]++;
    R lo=b[i].l,hi=b[i].h,m=(lo+hi)/2;
    if(lo>=m||m>=hi){cerr<<"Unsplittable\n";dump(b);exit(3);}
    bool upper=(i==0||i==1||i==2||i==4);
    b[i]=upper?I(m,hi):I(lo,m);cover(b,depth+1);
    b[i]=upper?I(lo,m):I(m,hi);cover(b,depth+1);
}
I ini(R x,R y){return {ld(x,1000),ud(y,1000)};}
int main(){
    initial={ini(50,150),ini(500,1015),ini(1500,2500),ini(1005,1015),ini(9500,10500),ini(9500,10500),ini(250,350),ini(775,785)};
    cover(initial);status();cout<<"All covered\n";
}
