#include <algorithm>
#include <cassert>
#ifdef NDEBUG
#error Enable checks by removing NDEBUG.
#endif
#include <climits>
static_assert(INT_MAX >= 2147483647);
#include <cstdio>
#include <cstdlib>
using namespace std;
using Int=long long;
static constexpr int MAXQ=255;
static int Q, g, n[MAXQ+2], idx[2*MAXQ+4], f[MAXQ+2];
static Int cells, negative, survivors, maxA;
static Int remTuples, goodTuples, inRanges, bestE, bestM, bestD, bestB, bestC, mostC;
static int earliest[10000], jumps[10001];
// One interval of offsets h with the same raw rows. Check primitivity,
// least representatives, and h-dependent left counts and conductor.
static void exact(int J,int a,int d,int b,int hl,int hu){
 int m=a-d,q=Q-1;
 remTuples+=hu-hl+1;
 if(a%m==0)return;
 for(int i=0;i*a<=b;++i) if((b-i*a)%m==0)return;
 fill(earliest,earliest+m,Q*m);
 fill(jumps,jumps+m+1,0);
 for(int j=0;j<=J;++j){
  assert(n[j]==max(0,Q-(hl+Q*d+j*b)/a));
  assert(n[j]==max(0,Q-(hu+Q*d+j*b)/a));
  for(int i=0;i<n[j];++i){
   int w=i*a+j*b;
   earliest[w%m]=min(earliest[w%m],w);
  }
 }
 assert((J+1)*b+hl+Q*d>=Q*a);
 int L=0,D=0;
 for(int x=0;x<m;++x)if(earliest[x]<Q*m){
  ++D;
  L+=q-(earliest[x]+hl)/m;
  ++jumps[m-x];
 }
 ++inRanges;
 for(int h=hl;h<=hu;++h){
  if(h!=hl)L-=jumps[h];
  int c=q*m-h;
  if(earliest[(c-1)%m]<=c-1)continue;
  ++goodTuples;
  int E=3*L-q*D+h;
  mostC=max(mostC,Int(c));
  if(E<bestE) {bestE=E;bestM=m;bestD=d;bestB=b;bestC=c;}
  if(E<0){printf("negative m=%d d=%d b=%d c=%d L=%d D=%d h=%d\n",m,d,b,c,L,D,h);abort();}
 }
}
// lp/lt <= r < rp/rt, lz-lj*r <= z < uz-uj*r, z >= v/rt.
// D here and in inspect is the number of points before residue selection.
static void integers(int J,int lp,int lt,int rp,int rt,int v,int lz,int lj,int uz,int uj,int F,int D){
 for(int d=1;d<=6;++d){
  Int atop=Int(Q*d-F-1)*rt/v;
  if(v>rt)atop=min(atop,Int((Q-1)*d-1)*rt/(v-rt));
  assert(atop<10000);
  maxA=max(maxA,atop);
  for(int a=d+3;a<=atop;++a){
   int m=a-d;
   int hmax=min(m-1,-F-1);
   if(g>0)hmax=min(hmax,-F-1-g*max(0,D-m)/2);
   if(hmax<0)continue;
   int bmin=max(a+1,(lp*a+lt-1)/lt),bmax=(rp*a-1)/rt;
   for(int b=bmin;b<=bmax;++b){
    int hl=max(0,lz*a-lj*b-Q*d);
    int hu=min({hmax,uz*a-uj*b-Q*d-1,(Q-1)*m-b-1});
    if(hl<=hu)exact(J,a,d,b,hl,hu);
   }
  }
 }
}

static int row(int n){return n*(3*n-2*Q-1)/2;}
// Q <= 10. Minimize over all prefix lengths forming a downset.
static int lower(int J){
 int dp[12]={};
 for(int j=J;j>=0;--j) {
  int best=100000;
  for(int v=0;v<=Q;++v){
   if(v<=n[j] && v>=max(0,2-j)) best=min(best,dp[v]+v*(6*n[j]-2*Q-1-3*v)/2);
   dp[v]=best;
  }
 }
 return dp[Q];
}
static void inspect(int J,int lp,int lt,int rp,int rt,int k,int lz,int lj,int uz,int uj,int F,int D){
 ++cells;
 if(Q<11)F=lower(J);
 if(F>=0)return;
 ++negative;
 int v=lz*rt-lj*rp;
 // Lower bound (3), using z >= v/rt, z < k+1, r < rp/rt.
 if(g>0 && Int(3)*v*(Q-k-1)*(Q-k-1)*g>= Int(6*(Q-k)-F)*4*rp*(g+3*(k+1)))return;
 ++survivors;
 assert(v>0);
 integers(J,lp,lt,rp,rt,v,lz,lj,uz,uj,F,D);
}
static void sweep(int base,int J,int k){
 // Intervals in [base,base+1), in increasing order
 int lp=base,lt=1,rp=base*J+1,rt=J;
 while(lp<lt*(base+1)){
  assert(rp*lt-lp*rt==1 && lt+rt>J && rt>0 && rt<=J);
  int den=lt+rt,num=lp+rp;
  fill(idx,idx+den,0);
  int F=0,D=0;
  for(int j=0;j<=J;++j){
    f[j]=j*lp/lt;
    n[j]=max(0,Q-k-f[j]);
    F+=row(n[j]);D+=n[j];
    if(j){int bucket=(j*num)%den; assert(bucket>0 && !idx[bucket]); idx[bucket]=j;}
  }
  // Sweep z thresholds in increasing order, using the mediant to order them.
  int lj=0,lz=k;
  for(int s=den-1;s>=1;--s){
    int j=idx[s]; if(!j)continue;
    int uz=k+f[j]+1;
    inspect(J,lp,lt,rp,rt,k,lz,lj,uz,j,F,D);
    if(n[j]>0){F+=Q+2-3*n[j];--n[j];--D;}
    lj=j;lz=uz;
  }
  inspect(J,lp,lt,rp,rt,k,lz,lj,k+1,0,F,D);
  int t=(J+lt)/rt, np=t*rp-lp,nt=t*rt-lt;
  lp=rp;lt=rt;rp=np;rt=nt;
 }
}
int main(){
 Int allCells=0,allNeg=0,allSurv=0,allRaw=0,allValid=0;
 puts("Q,cells,negative_bound,survivors,max_a,raw_offsets,primitive_ranges,eligible_offsets,max_c,min_E,m,d,b,c");
 for(Q=5;Q<=MAXQ;++Q){
  int L=0;while(L*L<4*Q)++L;
  g=Q>=11?2*Q+1-3*L:0;
  remTuples=goodTuples=inRanges=mostC=0;bestE=10000000;bestM=bestD=bestB=bestC=0;
  cells=negative=survivors=maxA=0;
  for(int k=0;k<Q-1;++k)for(int base=1;base<Q-k;++base){
    int s=max(0,Q-k-1-L);
    if(k>=2 && (k-1)*max(9,Q-1-L)>=6*(Q-1))continue;
    if(k>=2 && (k-1)*s*s>=8*Q*(base+1))continue;
    int J=(Q-k-1)/base;
    sweep(base,J,k);
  }
  printf("%d,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,",Q,cells,negative,survivors,maxA,remTuples,inRanges,goodTuples,mostC);
  if(goodTuples) printf("%lld,%lld,%lld,%lld,%lld\n",bestE,bestM,bestD,bestB,bestC);
  else puts(",,,,");
  allCells+=cells;allNeg+=negative;allSurv+=survivors;allRaw+=remTuples;allValid+=goodTuples;
 }
 fprintf(stderr,"PASS cells=%lld negative_bound=%lld survivors=%lld raw_offsets=%lld eligible_offsets=%lld\n",allCells,allNeg,allSurv,allRaw,allValid);
}
