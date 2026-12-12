#include "box.hpp"
constexpr int n=208;
int nodes=0,roots=0,done=0,deep=0,limit=500000;
bool upper;
Box init;
void printbox(const Box &b){
    for(I k:b)std::printf("[%.12g,%.12g] ",k.l,k.h);
    std::puts("");
}
void solve(Box b,int depth);
void split(Box b,int depth,const J* t=nullptr){
    int k=-1; double score=0;
    for(int i=0;i<(t?N:N-1);i++){
        double w=b[i].width();
        double s=t?w*t->d[i].mag():w/init[i].width();
        if(s>score){k=i;score=s;}
    }
    if(k==-1 || depth>=90 || b[k].width()<1e-11){
        printbox(b);
        if(t)std::printf("target [%g,%g] center %g\n",t->v.l,t->v.h,t->p.l);
        std::exit(2);
    }
    double mid=b[k].mid();Box a=b;
    b[k].h=mid;a[k].l=mid;
    solve(a,depth+1);solve(b,depth+1);
}
void solve(Box b,int depth){
    nodes++;deep=max(deep,depth);
    if(nodes>=limit){
        std::printf("limit %d roots %d done %d depth %d\n",nodes,roots,done,deep);
        printbox(b);std::exit(3);
    }
    J var[N];
    for(int i=0;i<N;i++){
        var[i]=J(b[i],b[i].mid());
        var[i].d[i]=1;
        radius[i]=b[i]-b[i].mid();
    }
    auto [e,d,k,h,T,w,c,t]=var;
    J L=expo(e/T),M=expo(d/T);
    J a=expo(((upper?d:J(1005)/1000)-2.5)/9.5)+w;
    J delta=clamp((1-c)*(1+M)-(a+c)*(L-1));
    J f=clamp(M-a*L),g=clamp(a-c*M);
    J disc=clamp(delta*delta-4*f*g);
    if(disc.v.l<=0)return split(b,depth);
    J gap=clamp(root(disc));
    J U=clamp(2*f/(delta+gap)),R=clamp(2*g/(delta+gap)),Z=clamp((delta+gap)/(2*gap));
    auto p=[](J e,J d,J T){
        J x=expo((0-e)/T),y=expo((0-d)/T);
        J p=clamp(1/(1+x+y)),q=clamp(x/(1+x+y));
        return std::array<J,2>{p,q};
    };
    auto [pc,qc]=p(e,d,k);
    auto [ph,qh]=p(e,d,h);
    J pi=clamp(1/(1+1/L+1/M));
    J x=clamp(ph-pi),y=clamp(qh-pi/L);
    J v=clamp(pc-ph),j=clamp(qh-qc);
    if(j.v.h<=0)return;
    J sn=clamp(Z*(R*x+y)),sv=clamp(Z*(R*v-j));
    J i=clamp(pc-L*qh),m=clamp((L+U)*sn+U*sv);
    J K=clamp(m*j-i*sv);
    if(K.v.h<=0)return;
    roots++;
    J den1=clamp(i+m),den2=clamp(sv+j);
    if(j.v.l<=0||sv.v.l<=0||sn.v.l<=0||m.v.l<=0||i.v.l<=0||den1.v.l<=0||den2.v.l<=0)
        return split(b,depth,&K);
    J r1=clamp(m/den1),r2=clamp(sv/den2);
    if(r1.v.h<=r2.v.l)return;
    J r=clamp(r1-(1-t)*(r1-r2));
    if(r.v.l<.01||r.v.h>1)return split(b,depth,&K);
    J lambda=clamp(((a+1+M+(a+c)*L+c*M)/gap-1)/2);
    J logD=clamp(lambda*logi(r));
    if(logD.v.mag()>25)return split(b,depth,&K);
    J D=clamp(expo(logD));
    J P=clamp(L*((1-r)*sn+r*y));
    J denom=clamp(pi+D*P);
    if(denom.v.l<.05)return split(b,depth,&K);
    J G=clamp(D/denom);
    if(K.v.l<=0){
        // Condition on K>=0 for this independent interval bound only.
        I lr(max(.01,r2.v.l),min(1.,r1.v.h));
        if(lr.l<=lr.h && r2.v.l>=.01 && lambda.v.l>0){
            I ddy=expo(lambda.v*logi(lr));
            I PP=L.v*((1-lr)*sn.v+lr*y.v);
            I MM=pi.v+ddy*PP;
            if(MM.l>0){
                I gg=ddy/MM;
                I E=PP+M.v*((1-lr)*(1-U.v)*sn.v+lr*(x.v+y.v));
                I W=lr*v.v-(1-lr)*U.v*sv.v;
                I h1=1-gg*W;
                I h3=1-gg*E;
                I aa=gg*I(0,K.v.h)/den2.v;
                I bb=gg*I(0,K.v.h)*L.v/den1.v;
                I cost=power(h1,n)+power(h3,n)/M.v;
                bool good=true;
                for(int z=0;z<8;++z){
                    I tt(z/8.,(z+1)/8.);
                    I val=power(1-(1-tt)*aa,n)+(power(1-tt*bb,n)-1)/L.v-cost;
                    if(val.l<=0){good=false;break;}
                }
                if(good){done++;return;}
            }
        }
    }
    J A=clamp((1-t)*K/den2);
    J B=clamp(t*L*K/den1);
    J C=clamp(A+r*v-(1-r)*U*sv);
    J E=clamp(P+M*((1-r)*(1-U)*sn+r*(x+y)));
    J F=clamp(E+M*((1-r)*(1-U)*sv+r*(v-j)));
    J X1=clamp(1-G*A),X2=clamp(1-G*B),Y1=clamp(1-G*C),Y3=clamp(1-G*E),X3=clamp(1-G*F);
    if(max({X1.v.mag(),X2.v.mag(),Y1.v.mag(),Y3.v.mag(),X3.v.mag()})>1.5)
        return split(b,depth,&K);
    // Tangents of the two positive powers control the time dependence.
    auto tangent=[](const J &x){
        double a=x.p.mid();
        I u=power(I(a),n-1);
        return J(u*a,u*a)+J(n*u,n*u)*(x-a);
    };
    if(clamp(tangent(X1)+(tangent(X2)-1)/L).v.l>
       (power(Y1.v,n)+power(Y3.v,n)/M.v).h){done++;return;}
    J H=clamp(power(X1,n)+(power(X2,n)-1)/L-power(Y1,n)+(power(X3,n)-power(Y3,n))/M);
    if(H.v.l>0){done++;return;}
    bool changed=false;
    for(int k=0;k<N;k++){
        if(!b[k].width())continue;
        if(H.d[k].l>=0 && (K.v.l>0||K.d[k].h<=0))b[k].h=b[k].l;
        else if(H.d[k].h<=0 && (K.v.l>0||K.d[k].l>=0))b[k].l=b[k].h;
        else continue;
        changed=true;
    }
    if(changed)return solve(b,depth+1);
    if(K.v.l<0){
        if(b[7].width()>.125 && K.v.h>0.00008){J z;z.d[7]=1;return split(b,depth,&z);}
        return split(b,depth,&K);
    }
    return split(b,depth,&H);
}
int main(int argc,char **argv){
    if(argc>1)limit=std::atoi(argv[1]);
    for(int d=1;d>=0;d--){
        upper=d;
        init=Box{hull(.05,.15),d?hull(1.005,1.015):hull(.5,1.005),hull(.25,.35),hull(.775,.785),hull(9.5,10.5),I(0,.104),hull(.36,.446),I(0,1)};
        solve(init,0);
        std::printf("region %d nodes %d roots %d done %d depth %d\n",d,nodes,roots,done,deep);
    }
}
