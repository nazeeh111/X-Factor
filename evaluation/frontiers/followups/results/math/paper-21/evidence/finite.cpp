#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using ll=long long;
struct Rat { int n,d; };
bool operator<(Rat x,Rat y) {return ll(x.n)*y.d<ll(y.n)*x.d;}
int ceildiv(int x,int y) {return x<=0 ? x/y : (x+y-1)/y;}
int q,Q,N[1000],lev[1000],best[1000],table0[1000000];
ll cells,bad,visits,slots,trials,proper;
int Mmax;
void check(int m,int a,int b,int r,int K){
 int c=q*m-r;
 if(c<=b)return;
 assert(m<1000000);
 fill(table0,table0+m,c+m);
 for(int j=0;j<K;j++)for(int i=0;i<N[j];i++){
  int w=i*a+j*b;
  int &z=table0[w%m];
  if(w<=b && !(i==0 && j==1) && w%m==b%m)return;
  if(w<a && w%m==a%m)return;
  z=min(z,w);
 }
 if(table0[(c-1)%m]<c)return;
 int L=0,D=0;
 for(int k=0;k<m;k++)if(table0[k]<c+m)D++,L+=q-(table0[k]+r)/m;
 proper++;
 if(3*L-q*D+r<0){
  cerr<<"Counterexample "<<m<<" "<<a<<" "<<b<<" "<<c<<" L,D "<<L<<" "<<D<<endl;
  exit(1);
 }
}
void solve(int K,Rat low,Rat high){
 cells++;
 const int inf=100000000;
 fill(best,best+Q+1,0);
 for(int j=K-1;j>=0;j--){
  int v=inf;
  for(int n=0;n<=Q;n++){
   if(n<=N[j]&&n>=2-j)
    v=min(v,best[n]+n*(6*N[j]-3-2*q-3*n)/2);
   best[n]=v;
  }
 }
 int F=best[Q];
 if(F>=0)return;
 bad++;
 if(low.n<=0){cerr<<"zero bound "<<q<<" "<<K<<" "<<F<<endl;exit(1);}
 for(int d=1;d<=6;d++){
  int M=((-F-1+d*Q)*low.d)/low.n-d;
  Mmax=max(M,Mmax);
  for(int m=3;m<=M;m++){
   int a=m+d;
   int rmax=min({m-1,-F-1,(high.n*a-1)/high.d-d*Q});
   for(int r=max(0,ceildiv(low.n*a,low.d)-d*Q);r<=rmax;r++){
    visits++;
    int p=r+d*Q;
    int lo=max(1,ceildiv((Q-K)*a-p,K)),hi=q*m-a-r-1;
    for(int j=1;j<K;j++){
     lo=max(lo,ceildiv(lev[j]*a-p,j));
     hi=min(hi,((lev[j]+1)*a-p-1)/j);
    }
    if(lo<=hi){
     slots++;
     for(int w=lo;w<=hi;w++){
      trials++;
      check(m,a,a+w,r,K);
     }
    }
   }
  }
 }
}
void visit(int j,Rat low,Rat high){
 for(int t=lev[j-1];t<=Q-j;t++){
  Rat x=low,y=high;
  for(int k=0;k<j&&x<y;k++){
   y=min(y,Rat{j*(lev[k]+1)-k*t,j-k});
   if(t<Q-j)x=max(x,Rat{j*lev[k]-k*(t+1),j-k});
  }
  if(!(x<y))continue;
  if(t==Q-j){if(j>=2)solve(j,x,y);continue;}
  lev[j]=t;N[j]=Q-j-t;
  visit(j+1,x,y);
 }
}
int main(int argc,char**argv){
 for(q=atoi(argv[1]);q<=atoi(argv[2]);q++){
  Q=q+1; cells=bad=visits=slots=trials=proper=0;Mmax=0;
  for(int t=0;t<=Q-2;t++){
   lev[0]=t;N[0]=Q-t;
   visit(1,{t,1},{t+1,1});
  }
  cout<<q<<" cells "<<cells<<" negative_bound "<<bad<<" mmax "<<Mmax<<" visits "<<visits<<" slots "<<slots<<" tests "<<trials<<" proper "<<proper<<endl;
 }
}
