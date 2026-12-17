#include "bounds.hpp"
constexpr int Q=208;
long long nodes,lim=1000000;
int deepest;
long long ncount[20],axes[N];
double best=100;
const Box full{{{dn(.05),up(.15)},{.5,up(1.015)},{dn(.24),1},{dn(.36),up(.45)},
                {9.5,10.5},{.25,up(.35)},{dn(.775),up(.785)},{0,1}}};
void printbox(const Box&b){
    for(auto v:b)cerr<<v<<" ";
    cerr<<"\n";
}
struct Eval:Domain{
    using Domain::Domain;
    double cost[N]={};
    void add(const J&x,double scale=1){
        for(int i=0;i<N;i++)cost[i]+=scale*delta[i].rad()*x.d[i].rad();
    }
    int split(){
        return int(max_element(cost,cost+N)-cost);
    }
    int check(){
        auto e=v(0),d=v(1),k=v(2),b=v(3),t=v(4),c=v(5),h=v(6),p=v(7);
        J L=ex(e/t),M=ex(d/t),A=ex(k*(d-2.5)/t);
        J Z=1+1/L+1/M;
        J H=1-b*L,G=A-b*M,T=(1-A)*(1+L)+(M-L)*(1+b);
        J u=sharp(2*G/(T+root(T*T+4*G*H)));
        J n=1+u,m=sharp((L*u-M)/(n+L*u)),gap=sharp(H*(n-m));
        J gam=sharp((m+b*L*(1-m)+(1+b)*M)/gap);
        J xe=ex((0-e)/h),xd=ex((0-d)/h),xc=ex((0-e)/c),yc=ex((0-d)/c);
        J Zh=1+xe+xd,Zc=1+xc+yc;
        auto modes=[&](J x,J y,J w,J z,J den){
            J dx=x-w,dy=y-z;
            J slow=sharp(((n*(1+w)-1)*dy-(1+n*z)*dx)/den);
            J fast=sharp(((1-m*(1+w))*dy+(1+m*z)*dx)/den);
            return array<J,2>{slow,fast};
        };
        auto [hs,hf]=modes(1/L,1/M,xe,xd,Z*Zh*(n-m));
        auto [vs,vf]=modes(xe,xd,xc,yc,Zh*Zc*(n-m));
        J D=sharp(L*(1-m)-m),E=sharp(n+L*u);
        J U=sharp(D*hs-m*vs),V=sharp(E*hf+n*vf),W=sharp(L*(1-m)*vs),R=sharp(L*u*vf);
        J disc=sharp(U*R-W*V);
        if(disc.x.h<=0)return -1;
        if(!(V.x.l>0 && R.x.l>0 && W.x.l>0)){
            add(disc);add(V,.01);add(R,.01);add(W,.01);return split();
        }
        J rlo=sharp(W/R),rhi=sharp(U/V);
        J width=sharp(rhi-rlo);
        if(width.x.h<=0||rlo.x.l>=1)return -2;
        J r=sharp((1-p)*rlo+p*rhi);
        r.x=meet(r.x,{min(rlo.x.l,rhi.x.l),max(rlo.x.h,rhi.x.h)});
        if(r.x.l>=1)return -3;
        if(!(r.x.l>=.015625 && r.x.h<=2 && gam.x.h*abs(log(r.x.l))<7.9 && gam.x.l>0)){
            add(r);add(width);add(gam,.1);return split();
        }
        J amp=sharp(Z*ex(gam*logi(r)));
        J y2=sharp(L*((1-m)*hs-r*u*hf));
        J den=sharp(1+amp*y2);
        if(den.x.l<=0){add(den);add(width);return split();}
        J f=sharp(amp/den);
        J x1=sharp(f*V*width*(1-p)),x2=sharp(f*R*width*p);
        J x3=sharp(f*sharp(D*hs-r*E*hf)),x4=sharp(f*sharp(y2+M*(hs+r*hf)));
        if(x1.x.h<=0 || x2.x.h<=0)return -4;
        auto loss=[](double a){return power(1-I(clamp(a,0.,1.)),Q);};
        auto a=loss(x1.x.h),bb=loss(x2.x.h),cc=loss(x3.x.l),dd=loss(x4.x.l);
        I lb=L.x*(a-cc-dd/M.x)+bb-1;
        if(lb.l>0)return -5;
        // Tangents for the two positive powers, negative terms bounded above.
        double q1=clamp(x1.c.mid(),0.,1.),q2=clamp(x2.c.mid(),0.,1.);
        I g1=Q*power(1-I(q1),Q-1),g2=Q*power(1-I(q2),Q-1);
        auto lin=[&](const J&v,I g,double q){
            J s;
            s.c=loss(q)-g*(v.c-q);s.x=loss(q)-g*(v.x-q);
            for(int i=0;i<N;i++)s.d[i]=-g*v.d[i];
            return s;
        };
        J plane=L*lin(x1,g1,q1)+lin(x2,g2,q2);
        I lower=taylor(plane)-L.x*(cc+dd/M.x)-1;
        if(lower.l>0)return -6;
        add(plane);
        add(x1,(g1.h-a.l*Q)*.45);
        add(x2,(g2.h-bb.l*Q)*.45);
        add(x3,cc.h*Q);add(x4,dd.h*Q);
        return split();
    }
};
void stats(){
    cerr<<"nodes "<<nodes<<" depth "<<deepest<<" passes ";
    for(int i=1;i<=8;i++)cerr<<ncount[i]<<" ";
    cerr<<"axes ";for(auto z:axes)cerr<<z<<" ";cerr<<"\n";
}
bool solve(Box b,int depth=0){
    if(++nodes>lim||depth>120){
        cerr<<"Incomplete ";printbox(b);return false;
    }
    deepest=max(deepest,depth);
    Eval a(b);int j=a.check();
    if(j<0){ncount[-j]++;return true;}
    axes[j]++;
    double x=b[j].mid();
    if(!(b[j].l<x&&x<b[j].h))throw runtime_error("unsplittable");
    Box c=b;b[j].h=x;c[j].l=x;
    if(j<=2)return solve(c,depth+1)&&solve(b,depth+1);
    return solve(b,depth+1)&&solve(c,depth+1);
}
int main(int argc,char**argv){
    if(argc>1)lim=atoll(argv[1]);
    cout<<setprecision(15);cerr<<setprecision(12);
    bool done=solve(full);
    stats();
    if(!done)return 1;
    cout<<"Covered the full box, Q="<<Q<<"\n";
}
