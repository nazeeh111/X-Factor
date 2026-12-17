// Floating point exploration only. Parameters and objective described in report.
#include <cmath>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <algorithm>
#include <string>
using namespace std;
using V=array<double,9>;
struct Trial {V v; double score;};
const double bad=-100;
double m=0.001001,h=0.000001,top=6;
int mode=0;
double minimum(double A,double B,double r,double s,double t){
    double C=max(B+m*r/s*max(A,B),B/(1-m));
    if(s*C+r*B < (r+s)*A) return C;
    double R=(r+t*.5)*B-(r-s)*A;
    return max({B,(A*(r+s)-r*B)/s,(R+m*r*max(A,B))/(s+t*.5),R/(s*(1-m)+t*.5)})*1.000000001;
}
double test(V v, bool show=false,bool pet=false){
    double x[4]={0,exp(v[0]),exp(v[0])+exp(v[1]),mode?exp(v[2]):top};
    double c=h+exp(v[3]);
    if(x[2]>=x[3] || x[1]<1e-7 || x[3]>60 || c>=1 || c<=h+1e-7) return bad;
    double q[4],s[4],Q=0;
    double hot=h;
    if(pet) {
        x[1]=log(21./19.); x[2]=x[1]*13; x[3]=x[1]*150;
        hot=log(500./499.)/x[1]; c=log(180./179.)/x[1];
    }
    for(int i=0;i<4;i++) Q+=(q[i]=exp(-x[i])),s[i]=sqrt(q[i]);
    double p=exp(v[4]), y=exp(v[5]), a=1;
    double u=minimum(p,a,1,q[1],q[2])+exp(v[6]);
    double z=minimum(p,y,1,q[1],q[3])+exp(v[7]);
    double w=max(minimum(a,y,1,q[2],q[3]),minimum(u,z,q[1],q[2],q[3]))+exp(v[8]);
    if(pet) {p=.01646;a=2.504;y=2.648;u=29.12;z=2.928;w=3.044;}
    if(max({u,p,y,z,w})>10000 || min({p,y})<1e-10) return bad;
    double d[4][4]={{0,p,a,y},{p,0,u,z},{a,u,0,w},{y,z,w,0}};
    double S[4][4]={},U[4][3]={},T[4][3]={},H[3][3]={},R[3][3]={};
    for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(i!=j){
        S[i][i]+=q[j]*d[i][j]; S[i][j]=-s[i]*s[j]*d[i][j];
    }
    for(int i=0;i<4;i++)for(int j=0;j<3;j++)
        U[i][j]=(i==j+1)-(s[i]+(i==0)*sqrt(Q))*s[j+1]/(Q+sqrt(Q));
    for(int i=0;i<4;i++)for(int k=0;k<4;k++)for(int j=0;j<3;j++) T[i][j]+=S[i][k]*U[k][j];
    for(int i=0;i<3;i++)for(int k=0;k<4;k++)for(int j=0;j<3;j++) H[i][j]+=U[k][i]*T[k][j];
    for(int i=0;i<3;i++) R[i][i]=1;
    for(int step=0;step<8;step++){
        bool done=true;
        for(int i=0;i<2;i++)for(int j=i+1;j<3;j++){
            if(abs(H[i][j])<=1e-16*sqrt(abs(H[i][i]*H[j][j])))continue;
            done=false;
            double delta=(H[j][j]-H[i][i])*.5, B=H[i][j];
            double t=B/(delta+copysign(sqrt(delta*delta+B*B),delta));
            double C=1/sqrt(1+t*t),A=t*C;
            H[i][i]-=t*B; H[j][j]+=t*B; H[i][j]=H[j][i]=0;
            int k=3-i-j;
            double L=H[i][k],M=H[j][k];
            H[i][k]=H[k][i]=C*L-A*M; H[j][k]=H[k][j]=A*L+C*M;
            for(k=0;k<3;k++){
                L=R[k][i]; M=R[k][j]; R[k][i]=C*L-A*M; R[k][j]=A*L+C*M;
            }
        }
        if(done)break;
    }
    int idx=0; for(int i=1;i<3;i++) if(H[i][i]<H[idx][idx])idx=i;
    double gap=1e10;
    for(int i=0;i<3;i++)if(i!=idx)gap=min(gap,H[i][i]-H[idx][idx]);
    if(gap<1e-7) return bad;
    double f[4]={};
    for(int i=0;i<4;i++)for(int j=0;j<3;j++)f[i]+=U[i][j]*R[j][idx]/s[i];
    auto b=[&](double t){double k=0,l=0;for(int i=0;i<4;i++){double v=exp(-t*x[i]);k+=v*f[i];l+=v;}return k/l;};
    double bh=b(hot),bc=b(c),score=1-abs(bh/bc);
    if(!isfinite(score)||abs(bc)<1e-10)return bad;
    if(show){
        printf("G %.12g x %.10g %.10g %.10g h %.9g c %.11g d %.10g %.10g %.10g %.10g %.10g %.10g f 1 %.10g %.10g %.10g b %.11g %.11g gap %.6g\n",score,x[1],x[2],x[3],hot,c,p,a,y,u,z,w,f[1]/f[0],f[2]/f[0],f[3]/f[0],bh/f[0],bc/f[0],gap);fflush(stdout);
    }
    return max(bad,score);
}
int main(int argc,char**argv){
    if(argc<6) return 1;
    mode=atoi(argv[1]); m=atof(argv[2]); h=atof(argv[3]);
    int runs=atoi(argv[4]),it=atoi(argv[5]); if(argc>6) top=atof(argv[6]);
    V lo={-12,-7,log(1.),-6,-17,-7,-20,-19,-19};
    V hi={1.6,1.65,log(40.),-.25,3,3,6,2,2};
    V initial={-2.3,.18,log(15.),-3,-5,.055,2.3,-8,-4};
    test(initial,true,true);
    const int n=80;
    mt19937_64 g(4);
    auto unif=[&](){return double(g()>>11)*0x1p-53;};
    for(int r=0;r<runs;r++){
        Trial pop[n]; int best=0;
        for(int i=0;i<n;i++){
            V v;
            do{
              for(int j=0;j<9;j++) v[j]=lo[j]+(hi[j]-lo[j])*unif();
              double sc=test(v);pop[i]={v,sc};
            }while(pop[i].score<=bad);
            if(pop[i].score>pop[best].score)best=i;
        }
        for(int k=0;k<it;k++)for(int i=0;i<n;i++){
            V v=pop[i].v;int a=g()%n,b=g()%n,c=g()%n,j0=g()%9;
            double F=.4+.5*unif(),CR=.25+.7*unif();
            if(unif()<.35)a=best;
            for(int j=0;j<9;j++)if(j0==j||unif()<CR){
                double z=pop[a].v[j]+F*(pop[b].v[j]-pop[c].v[j]);
                if(z<lo[j])z=lo[j]+unif()*(v[j]-lo[j]);
                if(z>hi[j])z=hi[j]-unif()*(hi[j]-v[j]);v[j]=z;
            }
            double sc=test(v);if(sc>=pop[i].score){pop[i]={v,sc};if(sc>pop[best].score)best=i;}
        }
        test(pop[best].v,true);
    }
}
