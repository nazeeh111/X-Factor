#include <iostream>
#include <iomanip>
#include <cmath>
#include <algorithm>
#include <array>
#include <cassert>
#include <limits>
#include <cstdlib>
#include <ctime>
using namespace std;
static_assert(numeric_limits<double>::is_iec559 && numeric_limits<double>::digits==53);
constexpr int N=9;
inline double err(double x){return 1.e-150+fabs(x)*1.e-15;}
inline double up(double x){return x+err(x);}
inline double dn(double x){return x-err(x);}
struct I{
    double l,h;
    I()=default;
    I(double x):l(x),h(x){}
    I(double x,double y):l(x),h(y){}
    double mid()const{return (l+h)*.5;}
    double width()const{return h-l;}
    double mag()const{return max(abs(l),abs(h));}
    void clip(I b){l=max(l,b.l);h=min(h,b.h);assert(l<=h);}
};
inline I outer(double x){return I(dn(x),up(x));}
inline I operator-(I x){return I(-x.h,-x.l);}
inline I operator+(I x,I y){return I(dn(x.l+y.l),up(x.h+y.h));}
inline I operator-(I x,I y){return I(dn(x.l-y.h),up(x.h-y.l));}
inline I operator*(I x,I y){
    double ll=x.l*y.l,lh=x.l*y.h,hl=x.h*y.l,hh=x.h*y.h;
    return I(dn(min(min(ll,lh),min(hl,hh))),up(max(max(ll,lh),max(hl,hh))));
}
inline I inv(I x){assert(x.l>0);return I(dn(1./x.h),up(1./x.l));}
inline I root(I x){
    assert(x.l>0);
    double a=dn(sqrt(x.l)),b=up(sqrt(x.h));
    assert(up(a*a)<=x.l && dn(b*b)>=x.h && a>0);
    return I(a,b);
}
inline I ep(double x){
    assert(abs(x)<=16);
    double t=x/16,y=1;
    for(int j=18;j>0;--j)y=1+t*y/j;
    I v(dn(y-1.e-13),up(y+1.e-13));
    for(int i=0;i<4;i++)v=v*v;
    return v;
}
inline I ex(I a){return I(ep(a.l).l,ep(a.h).h);}
inline I lp(double x){
    assert(x>=1./1024 && x<=1024);
    int k=0;
    while(x>1.5)x*=.5,k++;
    while(x<.75)x*=2,k--;
    double z=(x-1)/(x+1), y=0;
    for(int i=25;i>=1;i-=2)y=1./i+y*z*z;
    double a=2*z*y+k*.69314718055994530942;
    return I(dn(a-1.e-13),up(a+1.e-13));
}
inline I logi(I a){return I(lp(a.l).l,lp(a.h).h);}
ostream& operator<<(ostream& os,I x){return os<<"["<<x.l<<","<<x.h<<"]";}
using Box=array<I,N>;
Box displacement;
struct D{
    I v,m;
    Box d;
    D()=default;
    D(I t):v(t),m(t){d.fill(I(0));}
    D(int t):D(I(t)){}
    D(I x,int i):v(x),m(x.mid()){
        d.fill(I(0));if(x.width())d[i]=1;
        displacement[i]=v-m;
    }
    D& tighten(){
        I z=m;
        for(int i=0;i<N;++i)z=z+d[i]*displacement[i];
        v.clip(z);return *this;
    }
};
inline D operator+(const D& x,const D& y){
    D a;a.v=x.v+y.v;a.m=x.m+y.m;
    for(int i=0;i<N;i++)a.d[i]=x.d[i]+y.d[i];
    return a;
}
inline D operator-(const D& x,const D& y){
    D a;a.v=x.v-y.v;a.m=x.m-y.m;
    for(int i=0;i<N;i++)a.d[i]=x.d[i]-y.d[i];
    return a;
}
inline D operator*(const D& x,const D& y){
    D a;a.v=x.v*y.v;a.m=x.m*y.m;
    for(int i=0;i<N;i++)a.d[i]=x.d[i]*y.v+y.d[i]*x.v;
    return a;
}
inline D operator/(const D& x,const D& y){
    auto t=inv(y.v);
    D a;a.v=x.v*t;a.m=x.m*inv(y.m);
    for(int i=0;i<N;i++)a.d[i]=(x.d[i]-a.v*y.d[i])*t;
    return a;
}
inline D ex(const D& x){
    D a;a.v=ex(x.v);a.m=ex(x.m);
    for(int i=0;i<N;i++)a.d[i]=a.v*x.d[i];
    return a;
}
inline D logi(const D& x){
    D a;a.v=logi(x.v);a.m=logi(x.m);
    I t=inv(x.v);
    for(int i=0;i<N;i++)a.d[i]=t*x.d[i];
    return a;
}
inline I p208(I x){
    I t=x*x;t=t*t;t=t*t;t=t*t;
    I w=t;t=t*t;t=t*t;w=w*t;t=t*t;return w*t;
}
inline D E(const D& x){
    D a;
    I t=I(1)-x.v;
    assert(t.l>.005);
    a.v=p208(t);a.m=p208(I(1)-x.m);
    I k=-208*a.v*inv(t);
    for(int i=0;i<N;i++)a.d[i]=k*x.d[i];
    return a;
}
long long nodes=0,shortcut[12]={},splits[N]={},reductions[N]={},cap=1000000;
int md=0;
const double prior[N]={3,3,.9,.03,.32,.4,2,.12,.4};
void show(const Box& b){for(int i=0;i<N;i++)cerr<<b[i]<<" ";cerr<<endl;}
int cut(const Box& b,const D* f=nullptr, bool time=false){
    int j=-1;double score=-1;
    for(int i=0;i<(time?N:N-1);i++)if(b[i].width()>0){
        double t=prior[i];
        if(f)t=f->d[i].mag()+t*.002;
        t*=b[i].width();
        if(t>score)score=t,j=i;
    }
    assert(j>=0); return j;
}
int test(Box& b){
    D e=D(outer(.05))+D(outer(.10))*D(b[0],0);
    D B=D(outer(1.005))+D(outer(.01))*D(b[3],3);
    D d=D(I(.5))+(B-D(I(.5)))*D(b[1],1);
    D A=D(I(1.5))+D(b[2],2),C=D(I(9.5))+D(b[4],4);
    D T=D(I(9.5))+D(b[5],5),Tc=D(I(.25))+D(outer(.1))*D(b[6],6);
    D Th=D(outer(.775))+D(outer(.01))*D(b[7],7),btime=D(b[8],8);
    D L=ex(e/T),M=ex(d/T),u=ex((B-A)/T),v=ex((B-C)/T);
    D xh=ex((0-e)/Th),yh=ex((0-d)/Th),xc=ex((0-e)/Tc),yc=ex((0-d)/Tc);
    D vh=yh*(1+xc)-yc*(1+xh);
    vh.tighten();
    if(vh.v.l<=0)return cut(b);
    D V=(1+(xh*(1+yc)-xc*(1+yh))/vh).tighten();
    V.v.clip(I(.5,up(1.366)));
    if(V.v.h<=1){shortcut[0]++;return -1;}
    D h=1-v*L,j=u*(1+L)+1-M-v*(L+M),k=M-u*L;
    I del=root(j.v*j.v+4*h.v*k.v),dm=root(j.m*j.m+4*h.m*k.m);
    D P,a;
    P.v=(j.v+del)*inv(2*h.v);a.v=2*k.v*inv(j.v+del);
    P.m=(j.m+dm)*inv(2*h.m);a.m=2*k.m*inv(j.m+dm);
    P.v.clip(I(dn(1.45),2));a.v.clip(I(0,up(.4)));
    auto diff=[&](D& p,I z){
        I U=((1+L.v)*z-L.v)*inv(del),
          V=-z*((1-z)*L.v+M.v)*inv(del),
          W=(z-1)*(u.v+v.v*z)*inv(del),
          Y=-(z-1+v.v*z)*inv(del);
        for(int i=0;i<N;i++)p.d[i]=U*u.d[i]+V*v.d[i]+W*L.d[i]+Y*M.d[i];
        p.tighten();
    };
    diff(P,P.v);diff(a,-a.v);
    D Z=1+1/L+1/M,Zh=1+xh+yh,Zc=1+xc+yc;
    D R=(1/M-Z*yh/Zh).tighten(),S=(Z*vh/(Zh*Zc)).tighten();
    D RN=(Z/Zh-1).tighten();
    D G=((a*R+RN)/(P+a)).tighten(), U=(R-G).tighten();
    I invPa=inv(P.v+a.v);
    for(int i=0;i<N;i++){
        G.d[i]=(a.v*R.d[i]+RN.d[i]+U.v*a.d[i]-G.v*P.d[i])*invPa;
        U.d[i]=R.d[i]-G.d[i];
    }
    G.tighten();U.tighten();
    D delta=(P-V).tighten();
    D r0=((1+a)*delta/((P-1)*(V+a))).tighten();
    I cfP=(1+a.v)*(V.v-1)*inv(V.v+a.v)*inv((P.v-1)*(P.v-1));
    I cfa=delta.v*(V.v-1)*inv((V.v+a.v)*(V.v+a.v))*inv(P.v-1);
    I cfV=-(P.v+a.v)*(1+a.v)*inv((V.v+a.v)*(V.v+a.v))*inv(P.v-1);
    for(int i=0;i<N;i++)r0.d[i]=cfP*P.d[i]+cfa*a.d[i]+cfV*V.d[i];
    r0.tighten();
    if(r0.v.l>=1){shortcut[1]++;return -1;}
    D Uv=(S*delta/(P+a)).tighten(), Gv=(S*(V+a)/(P+a)).tighten();
    D K=((L*(1+a)+a)*U+a*Uv).tighten();
    D W=((L*(P-1)+P)*G+P*Gv).tighten();
    D J=(K-W*r0).tighten();
    if(J.v.h<=0){shortcut[2]++;return -1;}
    if(U.v.l<=0 || K.v.l<=0||W.v.l<=0)return cut(b,&J);
    if(J.v.l<=0){
        J.v.l=0;J.m.l=max(0.,J.m.l);J.m.h=max(0.,J.m.h);
        for(auto& d:J.d)d=d*I(0,1);
    }
    D r1=(K/W).tighten();
    D sg=((u*(1+L)+1+M+v*(L+M))/(2*h*(P+a))-D(I(.5))).tighten();
    if(r1.v.l<.001 || r1.v.h>2 || sg.v.h>3)return cut(b,&J);
    D sigma=(J/K).tighten();
    D c=(L*(P-1)*Gv/W).tighten();
    D mm=(P*Gv/W).tighten();
    D Z0=(K*ex((sg*logi(r1)).tighten())).tighten();
    D H=(L*((1+a)*U-(P-1)*G*r1)/K).tighten();
    D ar=(a*Uv/K).tighten();
    D zz=(((L*(1+a)+M)*U+(M-L*(P-1))*G*r0)/K).tighten();
    double sMax=sigma.v.h;
    if(sg.v.l>0 && sMax<.6 && sMax>0 && H.v.l>=0){
        // For t=1-s(1-b), upper bound A=K f s using low H and s monotonicity.
        // lower bounds w and z via low t and conservative upper H.
        I si=sMax;
        I hmax=(L.v*(1+a.v)*U.v)*inv(K.v);
        I tmin=1-si*(1-b[8].l);
        I lowfactor=Z0.v.l*ex(sg.v.h*logi(tmin));
        lowfactor=lowfactor*inv(1+lowfactor*hmax);
        I wlo=lowfactor*(mm.v.l*tmin-ar.v.h),zlo=zz.v.l*lowfactor;
        // Conservative negligible third-state loss.
        if(wlo.l>0 && zlo.l>0 && zlo.l<.99 && wlo.l<.99){
            I tiny=p208(1-I(zlo.l))*inv(M.v);
            I left=1-p208(1-I(wlo.l));
            bool success=true;
            for(int i=0;i<16;i++){
                I bb=b[8].l+(I(i+1)*I(.0625))*(I(b[8].h)-b[8].l);
                I bl=b[8].l+(I(i)*I(.0625))*(I(b[8].h)-b[8].l);
                I ds;
                // maximize s * t^sg ignoring H when nonmonotone.
                I amp;
                if((I(1)-(1+I(sg.v.l))*si*(1-bb)).l>=0){
                    I jt=Z0.v.h*ex(I(sg.v.l)*logi(1-si*(1-bb)));
                    amp=jt*si*inv(1+jt*H.v.l);
                }else{
                    if(bb.h>=1){success=false;break;}
                    ds=inv((1+I(sg.v.l))*(1-bb));
                    amp=Z0.v.h*ds*ex(I(sg.v.l)*logi(1-ds*(1-bb)));
                }
                I g=amp*(1-bl),y=amp*bb*c.v.h;
                if(g.h>.9||y.h>.9||(p208(1-g)*left-(1-p208(1-y))*inv(L.v)-tiny).l<=0){success=false;break;}
            }
            if(success){shortcut[5]++;return -1;}
        }
    }
    double widths=0;
    double split=-1;int axis=0;
    for(int i=0;i<8;i++){
        double ds=J.d[i].mag()*.8+sigma.d[i].mag()*.3+Z0.d[i].mag()*.5+.08*prior[i];
        double cost=ds*b[i].width();
        widths+=cost;
        if(cost>split)split=cost,axis=i;
    }
    if(widths>.14)return axis;
    D r=((1-btime)*r0+btime*r1).tighten();
    r.v.clip(I(min(r0.v.l,r1.v.l),max(r0.v.h,r1.v.h)));
    for(int i=0;i<N-1;i++){
        auto d1=(1-btime.v.l)*r0.d[i]+btime.v.l*r1.d[i];
        auto d2=(1-btime.v.h)*r0.d[i]+btime.v.h*r1.d[i];
        r.d[i]=I(min(d1.l,d2.l),max(d1.h,d2.h));
    }
    if(b[8].width()>0)r.d[8]=r1.v-r0.v;
    r.tighten();
    if(r.v.l<.001 || r.v.h>2 || sg.v.h>3)return cut(b,&J);
    D decay=ex((sg*logi(r)).tighten());
    D H2=(1+L*((1+a)*U-(P-1)*G*r)*decay).tighten();
    if(H2.v.l<=.9)return cut(b,&J);
    D f=(decay/H2).tighten();
    
    D A0=(J*f).tighten();
    I fac=1-(1-btime.v)*sigma.v*sg.v*r1.v*inv(r.v*H2.v);
    I cf1=sg.v*inv(r1.v), cf2=logi(r.v);
    D hot=L*((1+a)*U-(P-1)*G*r);
    for(int i=0;i<8;i++){
        I newd=f.v*(fac*K.v*sigma.d[i]+sigma.v*(K.d[i]+K.v*inv(H2.v)*(cf1*r1.d[i]+cf2*sg.d[i]-decay.v*hot.d[i])));
        if(J.v.l>0)A0.d[i].clip(newd);
    }
    A0.tighten();
    D g=((1-btime)*A0).tighten();
    D w=((P*Gv*r-a*Uv)*f).tighten();
    D y=(c*btime*A0).tighten();
    D z=(((L*(1+a)+M)*U+(M-L*(P-1))*G*r)*f).tighten();
    if(g.v.h>.4||y.v.h>.4||w.v.h>.4||z.v.h>.99||w.v.l<=0)return cut(b,&J);
    D t=(w/(1-g)).tighten();
    D score=E(g)*(1-E(t))-(1-E(y))/L-E(z)/M;
    if(score.v.l>0){shortcut[3]++;return -1;}
    I Eg=p208(1-g.v),Et=p208(1-t.v),Ey=p208(1-y.v),Ez=p208(1-z.v);
    I qa=Eg*inv(1-g.v),qb=Et*inv(1-t.v),qc=Ey*inv(1-y.v)*inv(L.v);
    I qd=Ez*inv(1-z.v)*inv(M.v);
    I ql=(1-Ey)*inv(L.v*L.v),qm=Ez*inv(M.v*M.v);
    for(int i=0;i<N;i++){
        score.d[i]=208*(qa*(qb*w.d[i]-(1-qb)*g.d[i])-qc*y.d[i]+qd*z.d[i])+ql*L.d[i]+qm*M.d[i];
    }
    score.tighten();
    if(score.v.l>0){shortcut[4]++;return -1;}
    if(J.v.l<=0)return cut(b,&J);
    bool reduced=false;
    for(int i=0;i<N;i++)if(b[i].width()>0){
        if(score.d[i].l>=0)b[i]=I(b[i].l);
        else if(score.d[i].h<=0)b[i]=I(b[i].h);
        else continue;
        reductions[i]++;reduced=true;
    }
    if(reduced)return -2;
    return cut(b,&score,true);
}
void stats(){
    cerr<<"nodes "<<nodes<<" depth "<<md<<" sec "<<double(clock())/CLOCKS_PER_SEC<<endl;
    for(auto v:shortcut)cerr<<v<<" ";cerr<<" leaves\n";
    for(auto v:splits)cerr<<v<<" ";cerr<<" split\n";
    for(auto v:reductions)cerr<<v<<" ";cerr<<" reductions\n";
}
void rec(Box b,int depth){
    md=max(md,depth);

    if(++nodes>cap||depth>112){show(b);stats();exit(1);}
    int j=test(b);
    if(j==-1)return;
    if(j==-2){rec(b,depth+1);return;}
    splits[j]++;
    double m=b[j].mid();assert(b[j].l<m && m<b[j].h);
    Box c=b;b[j].h=m;c[j].l=m;
    if(j==0||j==1||j==2||j==3)swap(b,c);
    rec(b,depth+1);rec(c,depth+1);
}
int main(){
    Box b;b.fill(I(0,1));
    rec(b,0);stats();
    long long leaves=0, forks=0;
    for(auto k:shortcut)leaves+=k;
    for(auto k:splits)forks+=k;
    assert(leaves==forks+1);
    cout<<"proved 208; certified leaves "<<leaves<<endl;
}
