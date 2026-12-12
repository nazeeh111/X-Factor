// c++ -O3 -ffp-contract=off -std=c++17 evidence/uniform.cpp -o uniform
#include <cmath>
#include <algorithm>
#include <limits>
#include <cstdlib>
#include <iostream>
#include <iomanip>
#include <cassert>
#include <array>
using std::abs;
using std::max;
using std::min;
using std::cout;
using std::cerr;
static_assert(std::numeric_limits<double>::is_iec559 && std::numeric_limits<double>::digits==53,"binary64");
constexpr int N=9;
constexpr double eps=0x1p-46;
struct I {
    double l,h;
    I():l(0),h(0){}
    I(double a):l(a),h(a){}
    I(double a,double b):l(a),h(b){}
    double mag() const {return max(abs(l),abs(h));}
};
std::ostream& operator<<(std::ostream& o,I a){return o<<"["<<a.l<<","<<a.h<<"]";}
I pad(double l,double h){
    double e=eps*(1+max(abs(l),abs(h)));
    return I(l-e,h+e);
}
I operator-(I a){return {-a.h,-a.l};}
I operator+(I a,I b){return pad(a.l+b.l,a.h+b.h);}
I operator-(I a,I b){return a+(-b);}
I operator*(I a,I b){
    double x=a.l*b.l,y=a.l*b.h,z=a.h*b.l,w=a.h*b.h;
    return pad(min(min(x,y),min(z,w)),max(max(x,y),max(z,w)));
}
I recip(I a){
    assert(a.l>0);
    return pad(1/a.h,1/a.l);
}
I operator/(I a,I b){return a*recip(b);}
I intersect(I a,I b){
    I t(max(a.l,b.l),min(a.h,b.h));
    assert(t.l<=t.h);
    return t;
}
I exponential(double y){
    assert(abs(y)<=16);
    I x=I(y)/16, z=1;
    for(int j=18;j>=1;--j) z=1+z*x/j;
    z=z+I(-eps,eps);
    for(int j=0;j<4;j++) z=z*z;
    return z;
}
I ex(I x){return I(exponential(x.l).l,exponential(x.h).h);}
I atanh2(I x){
    I xx=x*x;
    I z(0);
    for(int j=49;j>0;j-=2) z=I(1)/j+z*xx;
    return 2*x*z+I(-eps,eps);
}
I logscalar(double x){
    assert(x>0 && x<4);
    int m=0;
    while(x<1){x*=2;--m;}
    while(x>2){x*=.5;++m;}
    static const I ln2=atanh2(I(1)/3);
    return atanh2((I(x)-1)/(I(x)+1))+m*ln2;
}
I ln(I x){return I(logscalar(x.l).l,logscalar(x.h).h);}
I root(I x){
    assert(x.l>0);
    double a=std::sqrt(x.l)-1e-10,b=std::sqrt(x.h)+1e-10;
    assert(a>0 && (I(a)*a).h<=x.l && (I(b)*b).l>=x.h);
    return {a,b};
}
I power(I v,int q){
    assert(v.l>0);
    I z(1);
    while(q>0) {
        if(q%2) z=z*v;
        q/=2;
        if(q) v=v*v;
    }
    return z;
}
using Box=std::array<I,N>;
double rad[N];
struct J {
    I v,c;
    std::array<I,N> d;
    J():v(0),c(0){}
    J(int k):v(k),c(k){}
    J(I a,I b):v(a),c(b){}
    J(I a,int j):v(a),c((a.l+a.h)*.5){
        rad[j]=(a.h-a.l)*.5;
        d[j]=1;
    }
    J tight() const {
        J x=*this;
        I t=c;
        for(int i=0;i<N;i++) t=t+I(-rad[i],rad[i])*d[i];
        x.v=intersect(t,v);
        return x;
    }
};
J operator+(const J& a,const J& b){
    J t(a.v+b.v,a.c+b.c);
    for(int i=0;i<N;i++) t.d[i]=a.d[i]+b.d[i];
    return t;
}
J operator-(const J& a,const J& b){
    J t(a.v-b.v,a.c-b.c);
    for(int i=0;i<N;i++) t.d[i]=a.d[i]-b.d[i];
    return t;
}
J operator*(const J& a,const J& b){
    J t(a.v*b.v,a.c*b.c);
    for(int i=0;i<N;i++) t.d[i]=a.d[i]*b.v+a.v*b.d[i];
    return t;
}
J operator/(const J& a,const J& b){
    I inv=recip(b.v);
    J t(a.v*inv,a.c/b.c);
    for(int i=0;i<N;i++) t.d[i]=(a.d[i]-t.v*b.d[i])*inv;
    return t;
}
J chain(const J& a,I v,I c,I slope){
    J t(v,c);
    for(int i=0;i<N;i++) t.d[i]=a.d[i]*slope;
    return t;
}
J exponential(const J& a){
    I u=ex(a.v);
    return chain(a,u,ex(a.c),u);
}
J logj(const J& a){return chain(a,ln(a.v),ln(a.c),recip(a.v));}
J root(const J& a){
    I u=root(a.v);
    return chain(a,u,root(a.c),recip(2*u));
}
constexpr int Q=208;
J powq(const J& a){
    return chain(a,power(a.v,Q),power(a.c,Q),Q*power(a.v,Q-1));
}

long long calls=0,leaves[8]={},splits[9]={};
int deepest=0;
int limit=50000;
void show(const Box& b){
    for(auto x:b) cerr<<x<<" ";
    cerr<<"\n";
}
void stats(){
    cerr<<"Calls "<<calls<<" depth "<<deepest<<" types ";
    for(auto x:leaves)cerr<<x<<" ";
    cerr<<"splits ";
    for(auto x:splits)cerr<<x<<" ";
    cerr<<"\n";
}
void solve(Box b,int depth){
    if(++calls>limit || depth>100){
        show(b);stats();std::exit(2);
    }
    deepest=max(deepest,depth);
    J a[N];
    for(int i=0;i<N;i++)a[i]=J(b[i],i);
    auto split=[&](const J& objective,int mode) {
        double best=-1;int j=-1;
        for(int i=0;i<N;i++){
            double score=rad[i]*objective.d[i].mag();
            if(score>best){best=score;j=i;}
        }
        assert(best>0 && j>=0);
        double l=b[j].l,h=b[j].h,m=(l+h)*.5;
        assert(l<m&&m<h);
        if(depth>=98){
            cerr<<"mode "<<mode<<" idx "<<j<<" score "<<best<<" obj "<<objective.v<<" "<<objective.c<<"\n";show(b);
        }
        splits[j]++;
        b[j]=I(m,h);solve(b,depth+1);
        b[j]=I(l,m);solve(b,depth+1);
    };
    // Coordinates 0..7 for e, normalized d, bath, cold, warm, B12, B13, B23.
    J e=(50+100*a[0])/1000, b13=(1005+10*a[6])/1000;
    J d=(500+(505+10*a[6])*a[1])/1000;
    J bath=(19+2*a[2])/2, cold=(25+10*a[3])/100, warm=(775+10*a[4])/1000;
    J b12=(15+10*a[5])/10, b23=(19+2*a[7])/2;
    J A=exponential((b13-b12)/bath), C=exponential((b13-b23)/bath);
    J L=exponential(e/bath), M=exponential(d/bath);
    J P=1-C*L, D=(A*(L+1)-(M-1)-C*(L+M)).tight(), H=(M-A*L).tight();
    J gap=root((D*D+4*P*H).tight()).tight();
    J p=((D+gap)/(2*P)).tight(), n=((0-2*H)/(D+gap)).tight();
    p.v=intersect(p.v,I(1.48-1e-9,3));
    n.v=intersect(n.v,I(-.324-1e-9,0));
    J m=((0-n)/(L*(1-n))).tight(), l=(1/(L*(1-1/p))).tight();
    J Z=1+1/L+1/M;
    auto gibbs=[&](J t){
        J Y=exponential((0-e)/t), T=exponential((0-d)/t);
        J X=(Z/(1+Y+T)).tight();
        return std::array<J,2>{X,(X*L*Y).tight()};
    };
    auto y=gibbs(warm), x=gibbs(cold);
    J y1=y[0]-1,y2=y[1]-1,v1=(x[0]-y[0]).tight(),v2=(x[1]-y[1]).tight();
    if(v2.v.l>=0){leaves[0]++;return;}
    J neg=0-v2;
    J alpha=((y1+l*y2)/(l-m)).tight(), beta=(alpha-y2).tight();
    J sigma=((v1+l*v2)/(l-m)).tight(), tau=(sigma-v2).tight();
    J E=((1+m)*alpha+m*sigma).tight(), K=((1+l)*beta+l*tau).tight();
    J G=(tau*E-sigma*K).tight();
    if(G.v.h<=0){leaves[1]++;return;}
    if(sigma.v.l<=0 || tau.v.l<=0 || K.v.l<=0){
        split(G,1);return;
    }
    J frac=a[8];
    J R=(sigma/tau).tight(), F=(E/K).tight();
    J r=(R+(F-R)*frac).tight();
    r.v=intersect(r.v,I(min(R.v.l,F.v.l),max(R.v.h,F.v.h)));
    if(r.v.l<.025 || r.v.h>1.5){split(G,2);return;}
    J s=((A+1+(A+C)*L+(1+C)*M-gap)/(2*gap)).tight();
    J logk=(s*logj(r)).tight();
    if(logk.v.l< -15 || logk.v.h>2){split(G,3);return;}
    J k=exponential(logk);
    J Y=(1+k*(alpha-beta*r)).tight();
    if(Y.v.l<.5){split(G,4);return;}
    J h=(k/Y).tight();
    J T=(h*(G/tau)*(1-frac)).tight();
    J U=(h*(G/K)*frac).tight();
    J W=(h*(l-m)*sigma+l*U).tight();
    J Y3=(h*((1+M*(1/L-m))*alpha+(M*(l-1/L)-1)*beta*r)).tight();
    if(T.v.h>.8 || U.v.h>.8 || (T+W).v.h>.8 || Y3.v.h>.95 || T.v.l<-.2 || U.v.l<-.2 || W.v.l<-.2 || Y3.v.l<-.2){
        split(G,5);return;
    }
    J result=(L*(powq(1-T)-powq(1-T-W))+powq(1-U)-1-(L/M)*powq(1-Y3)).tight();
    if(result.v.l>0){leaves[2]++;return;}
    if(G.v.l>0){
        bool moved=false;
        for(int i=0;i<N;i++) if(rad[i]>0) {
            if(result.d[i].l>0){b[i].h=b[i].l;moved=true;}
            else if(result.d[i].h<0){b[i].l=b[i].h;moved=true;}
        }
        if(moved){leaves[3]++;solve(b,depth+1);return;}
    }
    if(G.v.l<-.2*G.v.h){split(G,6);return;}
    split(result,7);
}
int main(int argc,char** argv){
    if(argc>1) limit=std::atoi(argv[1]);
    Box all;all.fill(I(0,1));
    solve(all,0);
    stats();cout<<"Complete positive certificate for order "<<Q<<"\n";
}
