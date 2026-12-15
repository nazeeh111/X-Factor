#include "direct.hpp"
// Check the entire terminal range of paper-16 on its own. In particular no
// earlier multiplicity, row-width, slope, or first-crossing bound is imported.
// Compute minima in reverse residue order and stop only when the lower bound
// below prevents a negative score or a new minimum among expanded buckets.
struct Work{
    LL triples=0,primitive=0,buckets=0,expanded=0,cuts=0,visited=0;
    int best=1000000000,maxq=0;
};
static int birth[4100],listed[4100];
void check(int m,int d,int b,Work& data) {
    ++data.triples;
    int a=m+d,stop=105*a+d*m,begin=b+m;
    if(begin>=stop || a%m==0)return;
    for(int z=0;z<=b;z+=a)if((b-z)%m==0)return;
    ++data.primitive;
    int lastq=(stop-1)/m;
    data.maxq=max(data.maxq,lastq);
    int hist[430];
    assert(lastq<430);
    fill_n(hist,lastq+1,0);
    fill_n(birth,m,stop);
    int n=0,step=b%m;
    // First axis outermost. A dominated point kills its b-translates.
    for(int i=0;i<stop;i+=a) {
        int r=i%m;
        if(birth[r]<=i)break;
        for(int z=i;z<stop;z+=b) {
            if(birth[r]<=z)break;
            if(birth[r]==stop)listed[n++]=r;
            birth[r]=z;
            r+=step;if(r>=m)r-=m;
        }
    }
    for(int x=0;x<n;++x)++hist[birth[listed[x]]/m];
    int count=0,sum=0;
    for(int q=0;q<=lastq;++q) {
        int f=hist[q],base=q*m;
        if(base+m>begin) {
            ++data.buckets;
            int risk=3*sum+q*f-2*q*count;
            if(risk+2*count>0) {
                ++data.expanded;
                int lo=max(0,begin-base),hi=min(m,stop-base);
                // The old representatives have value below base. Only
                // those in [lo,hi) invalidate conductors in this bucket.
                int cuts=hi-lo-count;
                for(int i=0;i<lo;++i)cuts+=birth[i]<base;
                for(int i=hi;i<m;++i)cuts+=birth[i]<base;
                assert(cuts>=0);data.cuts+=cuts;
                if(cuts) {
                    int D=count+f,L=q*count-sum;
                    // At offset h from C=(q+1)m-1, E>=h-risk-3*count.
                    for(int h=0;h<m-lo && h<risk+3*count+data.best;++h) {
                        int idx=m-1-h;
                        int old=birth[idx];
                        if(old<base){--L;continue;}
                        if(idx<hi){
                            ++data.visited;
                            int E=3*L+h-q*D;
                            data.best=min(data.best,E);
                            if(E<0){cerr<<m<<" "<<a<<" "<<b<<" "<<q*m-h<<" "<<E<<endl;abort();}
                        }
                        if(old<stop && old==base+idx)--D;
                    }
                }
            }
        }
        count+=f;sum+=q*f;
    }
}
int main(){
    for(int d=2;d<=6;++d) {
        Work t;
        vector<int> mark(440000);
        for(int m=2;m<=4055;++m) {
            int a=m+d,outer=m>424*d?15:105;
            // Enumerate differences separately, then factor the multiple
            // l*b by every allowed l. Descending p makes repeats harmless.
            for(int p=outer;p;--p)for(int err=1-d;err<d;++err)if(err){
                int value=p*a+err;
                for(int l=1;l<=p;++l) {
                    if(value%l)continue;
                    int b=value/l;
                    if(b<=a || mark[b]==m)continue;
                    if(m>284*d && b>=2*a && p>15)continue;
                    mark[b]=m;check(m,d,b,t);
                }
            }
        }
        cout<<d<<" triples "<<t.triples<<" primitive "<<t.primitive<<" buckets "<<t.buckets
            <<" expanded "<<t.expanded<<" cuts "<<t.cuts<<" min "<<t.best<<" explicit "<<t.visited<<" maxq "<<t.maxq<<endl;
    }
}
