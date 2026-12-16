// Floating-point discovery only. Does not certify.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <array>
#include <random>
#include <vector>
using namespace std;
using V = array<double,10>;
using U = array<double,4>;
using D = array<double,6>;
using T = array<double,3>;
mt19937_64 gen;
double rnd() { return (gen()>>11)*0x1p-53; }
double req(double A,double B,double r,double s,double m){
 double H=(1+s/2)*B-(1-r)*A;
 double hi=max({((1+r)*A-B)/r,(H+m*max(A,B))/(r+s/2),H/((1-m)*r+s/2),B});
 double lo=max(B+m*max(A,B)/r,B/(1-m));
 return (lo<((1+r)*A-B)/r ? lo : hi)*(1+1e-11)+1e-11;
}
double dot(const T&a,const T&b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
T cross(const T&a,const T&b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
// L=-M^t, project onto quotient by constant f using f[0] as origin
double slow(U q,D d,U& f){
 double L[4][4]={}; int e=0;
 for(int i=0;i<4;i++)for(int j=i+1;j<4;j++,e++){
   L[i][j]=-q[j]*d[e];L[j][i]=-q[i]*d[e];
   L[i][i]-=L[i][j]; L[j][j]-=L[j][i];
 }
 T A[3];
 for(int i=0;i<3;i++)for(int j=0;j<3;j++)A[i][j]=L[i+1][j+1]-L[0][j+1];
 double tr=A[0][0]+A[1][1]+A[2][2];
 double S=0;
 for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)S+=A[i][i]*A[j][j]-A[i][j]*A[j][i];
 double det=dot(A[0],cross(A[1],A[2]));
 double y=0;
 for(int k=0;k<27;k++){
  double dy=(det-y*(S-y*(tr-y)))/(S-y*(2*tr-3*y));
  y+=dy;if(abs(dy)<1e-14*y)break;
 }
 double gap=(S-y*(2*tr-3*y));
 if(!(y>=0&&gap>1e-11*y*tr))return -1.;
 for(int i=0;i<3;i++)A[i][i]-=y;
 T g={};
 for(int i=0;i<3;i++){
  T u=cross(A[i],A[(i+1)%3]);if(dot(u,u)>dot(g,g))g=u;
 }
 double z=0,k=0;for(int i=0;i<4;i++){z+=q[i];if(i)k+=q[i]*g[i-1];}
 f[0]=-k/z;
 for(int i=1;i<4;i++)f[i]=g[i-1]+f[0];
 double mx=max({abs(f[0]),abs(f[1]),abs(f[2]),abs(f[3])});
 if(!(mx>0))return -1.;
 for(double &u:f)u/=mx;
 for(int i=0;i<4;i++){double v=-y*f[i];for(int j=0;j<4;j++)v+=L[i][j]*f[j];if(abs(v)>1e-7*y)return -1.;}
 return y;
}
double projection(U x,U f,double t){
 double k=0,z=0;for(int i=0;i<4;i++){double w=exp(-x[i]*t);z+=w;k+=w*f[i];}return k/z;
}
double H,span,M;
int mode,minimum;
double score(V p,bool out=false){
 U x={0,exp(p[0]),0,0};x[2]=x[1]+exp(p[1]);
 x[3]=(mode==0? span : x[2]+exp(p[2]));
 if(!(x[2]<x[3]&&x[3]<=span))return -1000.;
 U q;for(int i=0;i<4;i++)q[i]=exp(-x[i]);
 D d={exp(p[3]),exp(p[4]),1.,0.,0.,0.};
 if(minimum>=0){
   if(minimum==0)d[0]=1e-10;
   if(minimum==1)d[1]=1e-10;
   if(minimum==2){d[2]=1e-10;d[1]=1.;}
 }
 d[3]=req(d[0],d[1],q[1],q[2],M)+exp(p[5]);
 d[4]=req(d[0],d[2],q[1],q[3],M)+exp(p[6]);
 d[5]=max(req(d[1],d[2],q[2],q[3],M),req(d[3],d[4],q[2]/q[1],q[3]/q[1],M))+exp(p[7]);
 U f;double y=slow(q,d,f);if(y<0)return -1000.;
 double h=H+(p[8]>0?p[8]:0),c=h+exp(p[9]);if(c>=.99999)return -1000.;
 double bh=projection(x,f,h),bc=projection(x,f,c);
 double g=1-abs(bh/bc);
 if(out) {
  printf("G %.15g y %.14g h %.13g c %.13g b %.14g %.14g\nx",g,y,h,c,bh,bc);
  for(auto i:x)printf(" %.13g",i);
  printf("\nd");for(auto i:d)printf(" %.13g",i);
  printf("\nf");for(auto i:f)printf(" %.14g",i);
  printf("\np");for(auto i:p)printf(" %.14g",i);
  printf("\n");fflush(stdout);
 }
 return isfinite(g)?(g>0?g:g/(c-h)):-1000.;
}
void search(int N,int iter) {
 V low={-12,-8,-6,-11,-9,-17,-17,-17,-0.7,-7},high={1.7,1.9,3.5,7,6,8,5,5,.6,-0.7};
 vector<V> vs(N);vector<double> s(N);
 int best=0;
 for(int i=0;i<N;i++){
  do{for(int j=0;j<10;j++)vs[i][j]=low[j]+(high[j]-low[j])*rnd();s[i]=score(vs[i]);}while(s[i]<=-999.);
  if(s[i]>s[best])best=i;
 }
 for(int t=0;t<iter;t++)for(int i=0;i<N;i++){
  int a=gen()%N,b=gen()%N,k=gen()%N,l=gen()%10;
  if(rnd()<.3)k=best;
  double F=.25+.7*rnd(),C=.1+.9*rnd();
  V v=vs[i];
  for(int j=0;j<10;j++)if(j==l||rnd()<=C){
   v[j]=vs[k][j]+F*(vs[a][j]-vs[b][j]);
   if(v[j]<low[j]||v[j]>high[j])v[j]=(low[j]+(high[j]-low[j])*rnd()+vs[i][j])*.5;
  }
  double z=score(v);if(z>=s[i]){vs[i]=v;s[i]=z;if(z>s[best])best=i;}
 }
 score(vs[best],true);
}
int main(int argc,char**argv){
 if(argc<8)return 1;
 H=atof(argv[1]);span=atof(argv[2]);M=atof(argv[3]);mode=atoi(argv[4]);minimum=atoi(argv[5]);gen.seed(atoi(argv[6]));
 for(int i=0;i<atoi(argv[7]);i++)search(180,450);
}
