// Exploratory differential evolution. Floating-point scores only.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
using namespace std;
using V=array<double,9>;
double margin;
double hot;
double span;
int mode;
// Infimum of the admissible conductance d_jk given d_ij=a, d_ik=b.
double floor_d(double z,double w,double a,double b){
    double m=margin;
    double sw=((1+z)*a-b)/z;
    double lo=max(b+(m/z)*max(a,b),b/(1-m));
    double base=(1+w*.5)*b-(1-z)*a;
    double hi=max((base+m*max(a,b))/(z+w*.5),base/(z*(1-m)+w*.5));
    return lo<=sw?lo:max(sw,hi);
}
double value(V v,int verbose=0){
    double x4=span>0?span:exp(v[8]),x3=exp(v[1]),x2=exp(v[0]);
    if (x2>=x3||x3>=x4) return -2;
    double r=exp(-x2),s=exp(-x3),u=exp(-x4);
    double A=exp(v[2]),B=exp(v[3]),C=1;
    double D=floor_d(r,s,A,B)+exp(v[4]);
    double E=floor_d(r,u,A,C)+exp(v[5]);
    double F=max(floor_d(s,u,B,C),floor_d(s/r,u/r,D,E))+exp(v[6]);
    if(max(max(D,E),F)>1e6) return -2;
    double a=(1+r)*A+s*D+u*E,b=s*(B-D),c=u*(C-E);
    double d=r*(A-D),e=(1+s)*B+r*D+u*F,f=u*(C-F);
    double g=r*(A-E),j=s*(B-F),k=(1+u)*C+r*E+s*F;
    double tr=a+e+k,zb=(a*e-b*d)+(e*k-j*f)+(a*k-c*g),zc=a*(e*k-j*f)-b*(d*k-g*f)+c*(d*j-e*g);
    double lo=0,hi=zb/(tr+sqrt(max(0.,tr*tr-3*zb)));
    for(int i=0;i<52;++i){
        double mid=(lo+hi)*.5;
        if(zc-mid*(zb-mid*(tr-mid))>0)lo=mid;
        else hi=mid;
    }
    double t=hi;
    a-=t;e-=t;k-=t;
    array<double,3> col={e*k-j*f,f*g-d*k,d*j-e*g};
    array<double,3> co2={c*j-b*k,a*k-c*g,b*g-a*j};
    array<double,3> co3={b*f-c*e,c*d-a*f,a*e-b*d};
    auto norm=[](array<double,3> p){return max(abs(p[0]),max(abs(p[1]),abs(p[2])));};
    if(norm(col)<norm(co2)) col=co2;
    if(norm(col)<norm(co3)) col=co3;
    double mean=(r*col[0]+s*col[1]+u*col[2])/(1+r+s+u);
    double y=mean-col[0],z=mean-col[1],w=mean-col[2];
    auto amp=[&](double beta){
        double p=exp(-beta*x2),q=exp(-beta*x3),o=exp(-beta*x4);
        return (mean+p*y+q*z+o*w)/(1+p+q+o);
    };
    double cold=hot+exp(v[7]);
    if(cold>=1) return -2;
    double ah=amp(hot),ac=amp(cold);
    double gain=1-abs(ah/ac);
    if(verbose){
        printf("G %.12g m %.8g h %.6g c %.12g x %.12g %.12g %.12g D %.12g %.12g 1 %.12g %.12g %.12g f %.12g %.12g %.12g\n",gain,margin,hot,cold,x2,x3,x4,A,B,D,E,F,y/mean,z/mean,w/mean);
        fflush(stdout);
    }
    if(mode==1)return gain/(cold-hot);
    return gain;
}
int main(int argc,char** argv){
    if(argc<5) return 1;
    margin=atof(argv[1]);hot=atof(argv[2]);span=atof(argv[3]);mode=atoi(argv[4]);
    int tries=argc>5?atoi(argv[5]):4;
    mt19937_64 rng(argc>6?atoi(argv[6]):49);
    auto R=[&](){return generate_canonical<double,53>(rng);};
    V bottom={-15,-10,-14,-8,-14,-19,-19,-10,log(.01)};
    V top={1.75,1.77,5,5,5,5,5,-.2,log(32.)};
    int N=128;
    for(int z=0;z<tries;++z){
        vector<V> pop(N);
        vector<double> val(N);
        int best=0;
        for(int i=0;i<N;++i){
            auto &v=pop[i];
            for(int j=0;j<9;++j)v[j]=bottom[j]+R()*(top[j]-bottom[j]);
            if(z%2==0){
                v[3]=-R(); v[4]=R()*4;v[5]=-10-R()*8;v[6]=-10-R()*8;
                v[1]=-R()*4;v[7]=-2-R(); v[8]=log(6+R()*15);
            }
            val[i]=value(v);if(val[i]>val[best])best=i;
        }
        for(int round=0;round<600;++round)for(int i=0;i<N;++i){
            V v=pop[i];
            auto a=pop[rng()%N],b=pop[rng()%N],c=pop[rng()%N];
            if(R()<.28)a=pop[best];
            double F=.35+.55*R(),CR=.35+.65*R();
            int must=rng()%9;
            for(int j=0;j<9;++j)if(R()<CR||j==must){
                v[j]=a[j]+F*(b[j]-c[j]);
                v[j]=max(bottom[j],min(top[j],v[j]));
            }
            double t=value(v);
            if(t>=val[i]){
                val[i]=t;pop[i]=v;
                if(t>val[best])best=i;
            }
        }
        value(pop[best],1);
    }
}
