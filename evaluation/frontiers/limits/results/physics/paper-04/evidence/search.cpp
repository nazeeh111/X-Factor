#include <array>
#include <vector>
#include <iostream>
#include <random>
#include <cmath>
#include <algorithm>
#include <iomanip>
#include <string>
using namespace std;
using V=array<double,10>;
struct Info { double G,m,h,c,x,y,z,d[6],f[4],R[4],K[4],lam,bh,bc,gap; };
static double mGoal=.001, hGoal=0., span=6., ratio=.1;
static bool hardM=false;
Info calc(V p) {
 Info I{};
 double x=I.x=p[0],y=I.y=p[1],z=I.z=p[2];
 double q[]={1.,exp(-x),exp(-y),exp(-z)};
 double *d=I.d;
 d[0]=p[3];d[1]=p[4];d[2]=1.;d[3]=p[5];d[4]=1.+p[6];d[5]=d[4]+p[7];
 int tri=0;
 I.m=1e100;
 auto triple=[&](int i,int j,int k,double u,double v,double w){
  double Z=q[j]/q[i],T=q[k]/q[i],K=(v+Z*w)/(u*(1.+Z)),mx=max({u,v,Z*w});
  double P=u*(1.-Z)-v*(1.+T/2)+w*(Z+T/2),N=Z*(w-v);
  I.K[tri]=K;I.R[tri++]=(K>1?P:K<1?N:min(P,N))/mx;I.m=min(I.m,I.R[tri-1]);
 };
 triple(0,1,2,d[0],d[1],d[3]);triple(0,1,3,d[0],d[2],d[4]);
 triple(0,2,3,d[1],d[2],d[5]);triple(1,2,3,d[3],d[4],d[5]);
 // L f for g_i=f_{i+1}-f1 eliminates constant, 3x3
 double A[3][3] = {},D[][4]={{0,d[0],d[1],d[2]},{d[0],0,d[3],d[4]},{d[1],d[3],0,d[5]},{d[2],d[4],d[5],0}};
 for(int i=1;i<4;i++){
  for(int j=0;j<4;j++) A[i-1][i-1]+=D[i][j]*q[j];
  for(int j=1;j<4;j++) A[i-1][j-1]+=(D[0][j]-D[i][j])*q[j];
 }
 double a=A[0][0],b=A[0][1],c=A[0][2],e=A[1][0],f=A[1][1],g=A[1][2],j=A[2][0],k=A[2][1],l=A[2][2];
 double tr=a+f+l,B=a*f+a*l+f*l-b*e-c*j-k*g,C=a*f*l+b*j*g+c*e*k-c*j*f-b*e*l-a*g*k;
 double U=sqrt(max(0.,tr*tr-3*B));
 double theta=acos(clamp((2*tr*tr*tr-9*tr*B+27*C)/(2*U*U*U),-1.,1.))/3.;
 double t=(tr+2*U*cos(theta+2.09439510239319549))/3.;
 I.gap=(tr+2*U*cos(theta-2.09439510239319549))/3.-t;
 for(int i=0;i<2;i++) t-=((t-tr)*t*t+B*t-C)/((3*t-2*tr)*t+B);
 I.lam=t;
 a-=t;f-=t;l-=t;
 double w[3][3]={{b*g-c*f,c*e-a*g,a*f-b*e},{g*k-f*l,e*l-j*g,f*j-e*k},{b*l-c*k,c*j-a*l,a*k-b*j}};
 int m=0;double norm=0;
 for(int i=0;i<3;i++){
  double n=w[i][0]*w[i][0]+w[i][1]*w[i][1]+w[i][2]*w[i][2];
  if(n>norm)m=i,norm=n;
 }
 double u=(w[m][0]*q[1]+w[m][1]*q[2]+w[m][2]*q[3])/(1.+q[1]+q[2]+q[3]);
 I.f[0]=1.;
 for(int i=1;i<4;i++) I.f[i]=1.-w[m][i-1]/u;
 auto ov=[&](double t){
  double X=exp(-x*t),Y=exp(-y*t),Z=exp(-z*t);
  return (1.+X*I.f[1]+Y*I.f[2]+Z*I.f[3])/(1.+X+Y+Z);
 };
 I.h=p[8];I.c=p[9];I.bh=ov(I.h);I.bc=ov(I.c);I.G=1.-abs(I.bh/I.bc);
 return I;
}
void print(V p){
 Info I=calc(p);
 cout<<setprecision(13)<<"G "<<I.G<<" m "<<I.m<<" b "<<I.bh<<" "<<I.bc<<" lam "<<I.lam<<" gap "<<I.gap<<"\n";
 for(double v:p)cout<<v<<" ";
 cout<<"\nf ";for(double v:I.f)cout<<v<<" ";
 cout<<"\nR ";for(double v:I.R)cout<<v<<" ";
 cout<<"\nK ";for(double v:I.K)cout<<v<<" ";
 cout<<endl;
}
int main(){
 for(double m:{.00095,.000975,.001,.00101,.00105}){
 Info best{};V bp{};
 for(int z=1;z<=95;z++)for(int i=1;i<=100;i++)for(int n=1;n<90;n++)for(int k=0;k<2;k++){
  double X=1e-7,Y=.05+.003*z,Z=6.,s=exp(-X),r=exp(-Y),u=exp(-Z);
  double d12=1e-6,d23=1.+.03*i;
  double d24=(1.+u/2-d12*(1.-s))/(s+u/2-m*s),d34=d24+m*d23*s/r;
  double d13=k?1.:(m+1.+u/2-d34*(r+u/2))/(1.-r);
  V p={X,Y,Z,d12,d13,d23,d24-1,d34-d24,1e-7,n*.001};
  auto I=calc(p); if(I.m>=m-1e-10&&I.G>best.G) best=I,bp=p;
 }
 print(bp);
 }
}
