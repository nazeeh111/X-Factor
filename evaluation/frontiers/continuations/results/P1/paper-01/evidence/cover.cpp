#include "affine.hpp"
#include <array>
using Box=std::array<Bounds,dimensions>;
#ifndef ORDER
#define ORDER 208
#endif
constexpr int Q=ORDER;
#ifndef PART
#define PART 36982
#endif
constexpr int den=65536;
constexpr int frac=PART;
static_assert((Q==208||Q==209)&&frac>=0&&frac<den);
static bool top=true;
static I least=LIMIT;
constexpr I floor1000(I a){return a*S/1000;}
constexpr I ceil1000(I a){return (a*S+999)/1000;}
Bounds span(I a,I b){return {floor1000(a),ceil1000(b)};}
inline Bounds power(I x,int n){
    if(x>=S)return {0,0};
    I l=S-x,h=S-x,p=S,q=S;
    while(n>0){
        if(n&1){p=mul(p,l);q=up(q,h);}
        n>>=1;
        if(n){l=mul(l,l);h=up(h,h);}
    }
    if(frac){
        I rl=S,rh=S;
        for(int bit=1;bit<den;bit*=2){
            if(frac&bit){rl=mul(rl,S-x);rh=up(rh,S-x);}
            rl=rl?root_floor(rl):0;
            rh=rh?root_floor(rh)+1:0;
        }
        p=mul(p,rl);q=up(q,rh);
    }
    return {p,q};
}
// Affine lower bound via a tangent to (1-t)_+^Q
A tangent(const A& x,I c){
    c=std::max(I(0),std::min(c,S));
    auto f=power(c,Q-1);
    I b=mul(f.lo,S-c),d=Q*f.lo+(I)(Wide(f.lo)*frac/den);
    I dh=Q*f.hi+(I)((Wide(f.hi)*frac+den-1)/den);
    I off=x.c-c;
    return x.linear(b-mul(d,off),-d,1+up(dh-d,ab(off)+x.w));
}
// Affine upper via the chord
A chord(const A& x){
    I a=power(x.lo(),Q).hi,b=power(x.hi(),Q).hi;
    if(!x.w)return A(a);
    I d=divd(a-b,2*x.w);
    return x.linear((a+b+1)/2,-d,up(x.w,1));
}
static long nodes,steps[10],splitcount[dimensions],limit=5000000;
static int maxdepth;
static const double weight[dimensions]={10.,2.,.27,.6,.16,.2,9.,6.,3.5};
double width(const Box& b,int i){return weight[i]*double(b[i].hi-b[i].lo)/S;}
void printbox(const Box& b){
    for(auto x:b)std::printf(" [%.9f,%.9f]",double(x.lo)/S,double(x.hi)/S);
    std::printf("\n");
}
void stats(){
    std::printf("nodes %ld depth %d steps",nodes,maxdepth);
    for(auto x:steps)std::printf(" %ld",x);
    std::printf(" splits");
    for(auto x:splitcount)std::printf(" %ld",x);
    std::printf("\n");
}
bool prove(Box& box,int& stage){
    auto x=[&](int j){return A::input(j,box[j].lo,box[j].hi);};
    A e=x(0),d=x(1),b12=x(2),b13=x(3),b23=x(4);
    // The top slab is parametrized by d and slack b13-d.
    if(top)b13=b13+d;
    A ib=recip(x(5)),ic=recip(x(6)),ih=recip(x(7)),zero;
    A L=ex(e*ib),M=ex(d*ib),L1=recip(L),M1=recip(M);
    A he=ex(zero-e*ih),hd=ex(zero-d*ih);
    A ce=ex(zero-e*ic),cd=ex(zero-d*ic);
    A pi=recip(one+L1+M1),hot=recip(one+he+hd),cold=recip(one+ce+cd);
    A h1=hot-pi,h2=he*hot-L1*pi,v1=cold-hot,v2=ce*cold-he*hot;
    if(v2.lo()>=0)return true;
    stage=1;
    A a=ex(zero-b12*ib),b=ex(zero-b13*ib),c=ex(zero-b23*ib);
    A P=b*M-a*L,R=a-c*M;
    A D=a*(one-L)+b-c*L+(b-c)*M;
    A delta=root(D*D-A(4*S)*P*R);
    A lam=A(S/2)*(D+delta),ilam=recip(lam),ig=recip(delta);
    A u=P*ilam,v=R*ilam,y=lam*ig;
    A C=y*(h2+v*h1),E=y*(v2+v*v1);
    A W=(L+u)*C+u*E,Z=h1+v1-L*h2;
    if((E*Z+v2*W).lo()>=0)return true;
    stage=2;
    auto& rb=box[8];
    if(E.lo()>0)rb.lo=std::max(rb.lo,divd(E.lo(),E.lo()-v2.lo()));
    if(Z.lo()>0&&W.hi()>0)rb.hi=std::min(rb.hi,divu(W.hi(),W.hi()+Z.lo()));
    if(rb.lo>=rb.hi)return true;
    if(rb.lo<=S/30)return false;
    A r=x(8);
    A J=W-r*(W+Z);
    A K=L*(r*(E-v2)-E);
    if(J.hi()<=0||K.hi()<=0)return true;
    stage=3;
    A H2=C+r*(h2-C),H1=r*(h1+u*C)-u*C;
    A U=L*H2-H1, T=L*H2+M*(H1+H2);
    A g=((a+c)*L+c*M+lam-delta)*ig;
    A decay=ex(g*logarithm(r));
    A scale=decay/(pi+L*H2*decay);
    A j=scale*J,k=scale*K,t=scale*T,o=scale*U;
    if(t.lo()<=0||o.lo()<=0)return false;
    stage=4;
    if(L.lo()<=0||M.lo()<=0)throw Refine();
    A LL(L.lo()),LM(divu(L.hi(),M.lo()));
    A cost=one+LL*chord(o)+LM*chord(t);
    A obj=LL*tangent(j,j.c)+tangent(k,k.c)-cost;
    if(obj.lo()>0){least=std::min(least,obj.lo());return true;}
    stage=5;
    return false;
}
void cover(Box b,int depth){
    ++nodes;
    maxdepth=std::max(depth,maxdepth);
    if(nodes>limit||depth>210){
        std::puts("unfinished");stats();printbox(b);std::exit(1);
    }
    int stage=0;
    try{
        if(prove(b,stage)){++steps[stage];return;}
    }catch(Refine&){++steps[7];}
    int idx=0;
    for(int i=1;i<(stage>=3?9:8);++i)if(width(b,i)>width(b,idx))idx=i;
    ++splitcount[idx];
    I l=b[idx].lo,h=b[idx].hi,m=(l+h)/2;
    if(l==m||m==h){printbox(b);std::abort();}
    b[idx].lo=m;cover(b,depth+1);b[idx].lo=l;
    b[idx].hi=m;cover(b,depth+1);
}
int main(int argc,char** argv){
    if(argc>1)limit=std::atol(argv[1]);
    Box b={span(50,150),span(1005,1015),span(1500,2500),span(0,10),span(9500,10500),span(9500,10500),span(250,350),span(775,785),span(0,1000)};
    if(argc>2){
        b=Box{span(150,150),span(1015,1015),span(2500,2500),span(0,0),span(10200,10200),span(9500,9500),span(250,250),span(775,775),{3107*S/10000,(3107*S+9999)/10000}};
        int stage=0;
        bool accepted=prove(b,stage);
        std::printf("local witness accepted %d, stage %d\n",int(accepted),stage);
        return (accepted!=(Q==208));
    }
    cover(b,0);stats();
    top=false;
    b[1]=span(500,1005);b[3]=span(1005,1015);
    cover(b,0);stats();
    std::printf("complete order %d + %d / 65536 least positive lower endpoint %lld / 2^43\n",Q,frac,(long long)least);
}
