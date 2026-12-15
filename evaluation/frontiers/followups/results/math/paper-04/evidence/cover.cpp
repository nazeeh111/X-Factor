#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <numeric>
using namespace std;
constexpr int N=601;
int q, S[N], cost[N][N], badcnt=0;
struct Point{int b,r,m;};
struct Polygon{int n=0;Point a[24];void add(Point p){assert(n<24);a[n++]=p;}};
long long num=0,nov=0,cand=0;int maxpen=-10000;
bool ok(const Polygon &R,int len,int F,int mm){
 int z=100000;
 for(int i=0;i<R.n;i++){
  auto p=R.a[i]; int smax[7]={};int H=6;
  if(mm*p.r+F*p.m >=12*q*p.m)continue;
  for(int j=0;j<len&&3*S[j]<2*q;j++){
   int gap=(S[j]+1)*p.m-p.r-p.b*j;assert(gap>=0);
   for(int w=0;w<6;w++){
    int v=(4*q-6*S[j]-6*w)*p.m-(gap+w*p.m)*mm;
    if(v<=smax[5])break;
    int l=5;while(l&&v>smax[l-1])smax[l]=smax[l-1],--l;
    smax[l]=v;
   }
  }
  int tot=0;for(int x:smax)tot+=x;
  int C=2*(p.r*mm+p.m*F)-tot;
  if(C<0)return false;
 }
 return true;
}
void check(const Polygon &R,int len,int F,int D){
 ++num; int n=q+1; if(F>=12*q-18)return;
 Point rp={0,1,1};int bmax=1;
 Point hh={1,0,1};
 for(int i=0;i<R.n;i++){auto p=R.a[i]; if(p.r*rp.m<p.m*rp.r)rp=p;bmax=max(bmax,(p.b+p.m-1)/p.m);if(hh.b*p.m<hh.m*p.b)hh=p;}
 int B=F+(q>=15?(rp.r*D)/rp.m:0);
 int U=12*(q-1)-B;if(U<=0)return;
 ++nov;
 int k=q/3+1+(q>=15);while(k<=q&&cost[bmax][k]>=2*U)k++;
 int M=max(4,3*(k-1)*(k-1)*hh.m/(4*hh.b)-6);
 if(ok(R,len,F,M))return;
 int hi=10000,lo=M;assert(ok(R,len,F,hi));while(hi>lo+1){int mid=(hi+lo)/2;if(ok(R,len,F,mid))hi=mid;else lo=mid;}
 ++cand;maxpen=max(maxpen,hi);
}
Point intersection(Point x,Point y,int a,int b){
 int v=x.r+a*x.b-b*x.m,u=y.r+a*y.b-b*y.m;
 int wn=x.m*u-y.m*v,bn=x.b*u-y.b*v,rn=x.r*u-y.r*v;
 int g=gcd(abs(wn),gcd(abs(bn),abs(rn)));if(wn<0)g=-g;
 return Point{bn/g,rn/g,wn/g};
}
void split(Polygon &r,Polygon &hi,int j,int k){
 Polygon lo;
 for(int i=0;i<r.n;i++){
  Point x=r.a[i],y=r.a[(i+1)%r.n];
  int v=x.r+j*x.b-k*x.m,u=y.r+j*y.b-k*y.m;
  if(v<=0)lo.add(x);if(v>=0)hi.add(x);
  if((v<0&&u>0)||(v>0&&u<0)){
   auto z=intersection(x,y,j,k);lo.add(z);hi.add(z);
  }
 }
 r=lo;
}
void visit(Polygon &p,int j,int F,int D){
 int low=q+1,high=-1;
 for(int i=0;i<p.n;i++){Point z=p.a[i];low=min(low,(z.r+j*z.b)/z.m);high=max(high,(z.r+j*z.b-1)/z.m);}
 high=min(high,q+1);
 for(int k=low;k<=high;++k){
  if(k>q){if(j==q&&S[q-1]<q)return;check(p,j,F,D);return;}
  if(j==q-1&&k<q) {Polygon z;split(p,z,j,k+1);p=z;continue;}
  if(j==q)return;
  Polygon z;
  if(k<high)split(p,z,j,k+1);
  S[j]=k;visit(p,j+1,F+(q+1-k)*(q-3*k)/2,D+(q+1-k));p=z;
 }
}
int main(int argc,char**argv){for(q=atoi(argv[1]);q<=atoi(argv[2]);q+=argc>3?atoi(argv[3]):1){num=nov=cand=0;maxpen=-1000;
 for(int b=1;b<=q;b++)for(int t=q;t>=q/3+1+(q>=15);--t){cost[b][t]=(q+1-t)*(3*t-q-2*(q>=15));if(t+b<=q)cost[b][t]+=*min_element(cost[b]+t+1,cost[b]+t+b+1);}
 Polygon r;r.add({1,0,1});r.add({q,0,1});r.add({q,1,1});r.add({1,1,1});
 S[0]=0;visit(r,1,q*(q+1)/2,q+1);
 cout<<q<<" "<<num<<" "<<nov<<" "<<cand<<" "<<maxpen<<endl;
}}
