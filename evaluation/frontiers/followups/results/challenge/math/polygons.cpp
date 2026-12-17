#include "interval.hpp"
// One traversal of the lines x+j*y=t for all depths. x is lambda or the
// scaled conductor offset. y is b/a or b/m respectively. Share only the
// exact halfspace algebra. The lower bounds and integer tests are separate.
struct Vertex{int x,y,z;};
struct Poly {
    Vertex a[40];int n=0;
    void add(Vertex v){assert(n<40);a[n++]=v;}
    void clip(int ax,int ay,int h,Poly &low,Poly &high)const{
        low.n=high.n=0;
        auto sign=[=](Vertex p){return p.x*ax+p.y*ay-p.z*h;};
        int pos=0,neg=0;
        for(int i=0;i<n;++i) {
            Vertex p=a[(i+n-1)%n],q=a[i];
            int s=sign(p),t=sign(q);
            if((s<0 && t>0)||(s>0&&t<0)) {
                LL x=LL(p.x)*t-LL(q.x)*s,y=LL(p.y)*t-LL(q.y)*s,z=LL(p.z)*t-LL(q.z)*s;
                LL g=gcd(gcd(x,y),z);if(z<0)g=-g;
                Vertex v{int(x/g),int(y/g),int(z/g)};
                assert(v.z>0 && v.z<=199 && sign(v)==0);
                high.add(v);low.add(v);
            }
            if(t<=0)low.add(q);
            if(t>=0)high.add(q);
            pos+=(t>0);neg+=(t<0);
        }
        if(!pos)high.n=0;
        if(!neg)low.n=0;
        assert((!high.n || high.n>=3)&&(!low.n || low.n>=3));
    }
};
struct Extrema{
    Vertex x,left,right;
    Extrema(const Poly& p):x(p.a[0]),left(x),right(x){
        for(int i=1;i<p.n;++i){
            auto v=p.a[i];
            if(v.x*x.z<x.x*v.z)x=v;
            if(v.y*left.z<left.y*v.z)left=v;
            if(v.y*right.z>right.y*v.z)right=v;
        }
    }
};
struct State{
    LL patterns=0,bad=0,probes=0,residual=0,cap=0;
    Ledger tally;
    void show(int paper,int q)const{
        cout<<paper<<" "<<q<<" "<<patterns<<" "<<bad<<" "<<probes<<" "<<residual<<" "<<cap;
        tally.print();cout<<"\n";
    }
};
State chain[128],thin[16],level[199];
int s[200];
int cost[199][199][200];
bool hit[200000];
inline int ceilp(int a,int b){return (a+b-1)/b;} // only nonnegative a
// 19 / 04. Test the maximum sum over subsets, by partial selection.
bool sufficient(int q,int K,const Poly& p,int F,int m) {
    for(int i=0;i<p.n;++i) {
        Vertex v=p.a[i];
        LL avail=2LL*(LL(v.z)*F+LL(v.x)*m);
        if(avail<0)return false;
        if(avail>=24LL*q*v.z)continue;
        LL best[1200]={};
        int h=6;
        for(int u=0;u<6;++u)for(int j=0;j<K && 3*(s[j]+u)<2*q;++j){
            int distance=(s[j]+u+1)*v.z-v.x-j*v.y;
            assert(distance>=0);
            LL charge=LL(4*q-6*(s[j]+u))*v.z-LL(m)*distance;
            if(charge>0)best[h++]=charge;
        }
        partial_sort(best,best+6,best+h,greater<LL>());
        if(accumulate(best,best+6,0LL)>avail)return false;
    }
    return true;
}
void fulllevels(int Q,int K,const Poly& p,int D,int F) {
    int q=Q-1;
    State& z=level[q];
    ++z.patterns;
    if(F>=6*(2*q-3))return;
    Extrema ex(p);
    int U=12*(q-1)-F-(q>=15?ex.x.x*D/ex.x.z:0);
    if(U<=0)return;
    ++z.bad;
    int jump=ceilp(ex.right.y,ex.right.z);
    int k=q/3+1+(q>=15);
    while(k<=q && cost[q][jump][k]>=2*U)++k;
    int first=max(4,3*(k-1)*(k-1)*ex.right.z/(4*ex.right.y)-6);
    if(sufficient(q,K,p,F,first))return;
    int last=first;
    while(last<1000 && !sufficient(q,K,p,F,last+1))++last;
    assert(last<1000 && q<40);
    ++z.residual;z.cap=max(z.cap,LL(last));
    cout<<"R "<<q<<" "<<first<<" "<<last<<" "<<K;for(int j=0;j<K;++j)cout<<" "<<s[j];cout<<"\n";
    for(int m=first;m<=last;++m) {
        int lb=max(m+2,ceilp(m*ex.left.y,ex.left.z)),ub=min(q*m-1,m*ex.right.y/ex.right.z);
        for(int b=lb;b<=ub;++b){
            int low=max(0,Q*m-K*b),high=min(m-1,q*m-b-1);
            for(int j=1;j<K && low<=high;++j) {
                low=max(low,s[j]*m-j*b);
                high=min(high,(s[j]+1)*m-j*b-1);
            }
            if(low>high)continue;
            for(int d=1;d<=6 && d<m && m+d<b;++d) {
                int limit=min(high,d*(2*q-3)-F-1);
                if(low>limit)continue;
                assert((q-1)*b>=q*m-low);
                z.tally.check(m,d,b,q*m-limit,q*m-low,hit);
            }
        }
    }
}
// 14 / 21. Compute per-row forced counts by scanning feasible omissions
// from zero. Fix m and b first, then derive the interval of c directly.
void lengths(int Q,int K,const Poly& poly,int D,int F,bool restricted){
    int q=Q-1;
    State &z=restricted?chain[q]:thin[q];++z.patterns;
    if(restricted && q>=27 && F>=0)return;
    int n[129],need[129],omit=0,forced=0;
    int I=q-s[0];
    for(int j=0;j<K;++j) {
        n[j]=Q-s[j];
        int w=0;
        if(restricted) {
            while(w<n[j]){
                int cost=j?(w+1)*(2*(n[j]+j)-w-2):2*n[j]*(w+1);
                if(cost>=12*I)break;
                ++w;
            }
        } else w=n[j];
        omit=max(omit,w);
        need[j]=max(2-j,n[j]-w);
        forced+=need[j];
    }
    int slope=2*q-3*(omit-1);
    if(!restricted || slope<0) {
        F=least(Q,K-1,n,need);
        slope=0;
    }
    if(F>=0)return;
    ++z.bad;
    Extrema ex(poly);auto x=ex.x;
    assert(x.x>0);
    int base=max(3,forced);
    if(restricted && I>omit)base=max(base,ceilp(3*(I-omit)*(I-omit)*(K-1),4*n[0]));
    if(slope>0)base=max(base,D-2*(-1-F)/slope);
    for(int d=1;d<=6;++d) {
        if(slope*x.z>=2*x.x && (max(D,base)+d)*x.x>=(Q*d-F)*x.z)continue;
        int end=(-1-F+d*Q)*x.z/x.x-d;
        for(int m=base;m<=end;++m) {
            if(restricted && (m/gcd(m,d)<need[0]))continue;
            int a=m+d;
            int minr=max(0,ceilp(x.x*a,x.z)-d*Q);
            int maxr=min(m-1,-1-F-(slope*max(0,D-m)+1)/2);
            if(minr>maxr)continue;
            int lb=max(a+1,ceilp(a*ex.left.y,ex.left.z)),ub=min(q*m-minr-1,a*ex.right.y/ex.right.z);
            for(int b=lb;b<=ub;++b) {
                int low=max(minr,Q*m-K*b),high=min(maxr,q*m-b-1);
                bool reject=false;
                for(int j=0;j<K && low<=high;++j) {
                    int u=s[j]*a-j*b-d*Q;
                    low=max(low,u);high=min(high,u+a-1);
                    if(restricted && j && need[j]>0){
                        int v=(b*j)%m;
                        reject|=(v%d==0 && v/d<need[0])||((m-v)%d==0 && (m-v)/d<need[j]);
                    }
                }
                if(low>high)continue;
                z.probes+=high-low+1;z.cap=max(z.cap,LL(m));
                if(!reject)z.tally.check(m,d,b,q*m-high,q*m-low);
            }
        }
    }
}
void grow(int j,Poly &p,int sum,int squares) {
    int first=s[0],cap=first==0?199:first<2?128:first<8?70:16;
    if(!p.n || s[j-1]>=cap || j>=cap)return;
    int mx=-1;
    for(int i=0;i<p.n;++i) {
        Vertex v=p.a[i];
        mx=max(mx,(v.x+j*v.y-1)/v.z);
    }
    for(int Q=s[j-1]+1;Q<=min(mx,cap);++Q) {
        if(!p.n)break;
        if(j>=2 && Q>=5) {
            int D=Q*j-sum,F=(j*Q*(Q-1)-(4*Q-1)*sum+3*squares)/2;
            if(first==0 && (j<Q-2 || (j==Q-2) || (j==Q-1 && s[j-1]>=Q-1))) {
                // Eliminate y>=q before counting the cell.
                if(s[1]==Q-1) {
                    Poly a,b;p.clip(0,1,Q-1,a,b);
                    if(a.n)fulllevels(Q,j,a,D,F);
                } else fulllevels(Q,j,p,D,F);
            }
            if(first<8 && Q<=128 && (Q<=70 || (first<=1 && Q-j<=19)))lengths(Q,j,p,D,F,true);
            if(Q<=16)lengths(Q,j,p,D,F,false);
        }
        if(Q>=cap || (first>0 && Q>=70 && Q-j>19))break;
        Poly done,rem;p.clip(1,j,Q+1,done,rem);
        if(done.n) {
            s[j]=Q;
            grow(j+1,done,sum+Q,squares+Q*Q);
        }
        if(!rem.n)break;
        p=rem;
    }
}
int main(){
    for(int q=4;q<=198;++q)for(int step=1;step<=q;++step) {
        for(int i=q;i>=q/3+1+(q>=15);--i) {
            int best=0;
            if(i+step<=q) {
                best=1000000000;
                for(int j=i+step;j>i;--j)best=min(best,cost[q][step][j]);
            }
            cost[q][step][i]=best+(q+1-i)*(3*i-q-2*(q>=15));
        }
    }
    for(int x=0;x<=14;++x) {
        Poly box;
        box.add({x,1,1});box.add({x,199,1});box.add({x+1,199,1});box.add({x+1,1,1});
        s[0]=x;grow(1,box,x,x*x);
    }
    cout<<"paper q patterns bad probes residual cap raw primitive badgen ok cmax minE sumL sumD sumE d1 d2 d3 d4 d5 d6\n";
    for(int q=4;q<=198;++q) {
        level[q].show(19,q);
        if(q<128)chain[q].show(14,q);
        if(q<=15)thin[q].show(21,q);
    }
    cout<<"conductors "<<count(begin(hit),end(hit),true)<<endl;
}
