#include "direct.hpp"
// 08 no-wrap regime. Generate two rows by constrained determinant and test the
// diagram by comparing all admissible row differences in units of d. For a
// surviving tuple count translates below c and c+m as separate arithmetic series.
struct Census {
    LL raw=0,total=0,hits=0;
    int maxq=0,maxm=0,maxc=0,mine=1000000000;
};
inline int tri(int a) {return a*(a+1)/2;}
int lower(int d,int q,int bound){return d+max(d*q+1,tri(max(0,q-bound)));}
void candidate(Census& z,int d,int N,int j,int i,int jj,int ii,int p,int pp,int m,int b){
    ++z.raw;
    int a=m+d,B=d*(d-2)-1,M=min(99,(m-1)/d);
    if((N-B-1)*b>=(N+1)*m)return;
    if((b%m)%d==0 && ((b%m)/d)*a<=b)return;
    int xmin=0,xmax=M;
    array<int,100> span;
    int top=M;
    // Difference h*b + u*a has residue zero. For u<=0 exclude a whole
    // axis suffix, with ties won by smaller second coordinate. For u>0
    // exclude just that translated quadrant. Process both signs.
    for(int h=1;h<=M;++h){
        int R=h*b%m;
        if(R%d==0) {
            int x=R/d;
            if(x<=M) {
                if(x*a<=h*b)top=min(top,h-1);
                else xmax=min(xmax,x-1);
            }
        }
        int y=m-R;
        span[h]=(y%d==0?y/d-1:M);
    }
    span[0]=xmax;
    if(top<jj || i>xmax)return;
    for(int h=1;h<=top;++h)span[h]=min(span[h],span[h-1]);
    if(span[j]<i || span[jj]<ii)return;
    int first=max(p,pp)+1,last=min(B+1,m-1);
    int dist[25]={};
    for(int h=1;h<=top;++h) {
        int col=N-1-h*b/m;
        if(col<=0)break;
        if(col>span[h])continue;
        int r=col*d+h*b%m-m;
        if(r>0 && r<last)dist[r+1]=1;
    }
    for(int v=1;v<=last;++v)dist[v]+=dist[v-1];
    if(dist[last]<=(first+d-1)/d)return;
    for(int k=0;k<=min(M-N,top-jj);++k) {
        if(span[j+k]<i || span[jj+k]<ii)break;
        for(int v=first;v<=last;++v) {
            if(dist[v]<=(v+d-1)/d)continue;
            int c=(N-1)*m+k*b+v;
            int q=(c+m-1)/m,rho=q*m-c;
            if(q>M || a<lower(d,q,B) || rho>tri(q+1)+B)continue;
            if(q>=B+2 && (xmax<q-1 || top<q-B-1 || (q-B-1)*b>=c+m))continue;
            ++z.total;
            if(c<=b)continue;
            int L=0,D=0;
            bool valid=true;
            for(int h=0;h<=top && h*b<c+m;++h) {
                int r=c+m-1-h*b;
                int count=min(span[h]+1,1+r/a);
                int end=r%m;
                if(end%d==0 && end/d<count && (end/d)*a<=r-m){valid=false;break;}
                // Count columns x by 1+floor((r-x*a)/m) translates at
                // c+m. Exactly one of these per column belongs to [c,c+m).
                D+=count;
                L+=count*(r/m)-tri(count-1)-max(0,count-1-end/d);
            }
            if(!valid)continue;
            int score=3*L-q*D+rho;
            assert(score>0);
            ++z.hits;
            z.maxq=max(q,z.maxq);z.maxm=max(m,z.maxm);z.maxc=max(c,z.maxc);z.mine=min(z.mine,score);
        }
    }
}
int main(){
    for(int d=3;d<=6;++d){
        Census z;
        int B=d*(d-2)-1;
        for(int N=4;N<100;++N) {
            int minA=lower(d,N,B);
            for(int i=2;i<N-1;++i)for(int ii=1;ii<i;++ii){
                int r=N-i,H=i-ii;
                for(int n=1;n<=H;++n) {
                    // Positive determinant K=n*r-j*H must not exceed
                    // (n*N*d+j*d)/minA. Solve this for the lower j.
                    int j0=max(1,(n*r*minA-n*N*d+H*minA+d-1)/(H*minA+d));
                    for(int j=j0; j*H<n*r;++j) {
                        int K=n*r-j*H;
                        for(int pp=1;pp<=min(B,ii*d-1);++pp) {
                            int p0=max(1,pp-d+1),p1=min({B,i*d-1,pp+d-1});
                            for(int p=p0;p<=p1;++p)if(p!=pp){
                                int X=n*(N*d-p)+j*(pp-p);
                                if(X<K*minA || X%K)continue;
                                int a=X/K;
                                int Y=H*a+pp-p;
                                if(Y<=n*a || Y%n)continue;
                                candidate(z,d,N,j,i,j+n,ii,p,pp,a-d,Y/n);
                            }
                        }
                    }
                }
            }
        }
        cout<<d<<" raw "<<z.raw<<" probes "<<z.total<<" bad "<<z.total-z.hits<<" good "<<z.hits
            <<" maxq "<<z.maxq<<" maxm "<<z.maxm<<" maxc "<<z.maxc<<" min "<<z.mine<<endl;
    }
}
