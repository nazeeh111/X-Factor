#include "direct.hpp"
// Recompute the 07/16 terminal predicate without a dense scan over conductors.
// For each quotient, E decreases through each run of missing predecessors,
// even when a new representative becomes available. It suffices to check the
// last missing predecessor up to that quotient's upper cutoff.
static int minimum[4100],rorder[4100],axis[4100];
static LL tested=0,triples=0,buckets=0,expansions=0,evaluated=0,runpoints=0;
static int best=999999;
void test(int d,int m,int b,int minp,int maxn) {
    ++triples;
    int a=m+d;
    int minN=max(minp+1,minp>15?(m+4*d-1)/(4*d):m/(17*d)-d);
    if(minN>maxn)return;
    if(d%m==0)return;
    for(int z=b;z<maxn*a;z+=b) {
        int h=axis[z%m];
        if(h>=0 && z<h*a)maxn=min(maxn,h);
        if(maxn<minN)return;
    }
    int hi=(maxn-1)*a+d*m-1;
    int lo=max(b+m,(minN-1)*a);
    if(lo>hi)return;
    int cross=hi+1;
    for(int z=0;z<cross;z+=b)
        cross=min(cross,z+a*(1+(m-1-z%m)/d));
    lo=max(lo,cross);
    if(lo>hi)return;
    for(int x=0;x<=b;x+=a)if((b-x)%m==0)return;
    ++tested;
    int cap=hi/m;
    assert(cap<512);
    int hist[512];fill_n(hist,cap+1,0);
    fill_n(minimum,m,cap+1);
    // Visit columns i first. Every uncut candidate satisfies i<=maxn-1+d.
    for(int u=0;u<=hi;u+=a)for(int z=u;z<=hi;z+=b) {
        int lev=z/m,rem=z%m;
        if(minimum[rem]<=lev)break;
        minimum[rem]=lev;
    }
    int used=0;
    for(int h=0;h<m;++h)if(minimum[h]<=cap) {
        ++hist[minimum[h]];rorder[used++]=h;
    }
    int p=0,s=0;
    for(int q=0;q<=cap;++q) {
        int count=hist[q];
        if(q>=lo/m) {
            ++buckets;
            if(3*s-2*(q-1)*p+q*count>0) {
                ++expansions;
                int left=max(0,lo-q*m),right=min(m-1,hi-q*m);
                int last=left-1,l=(q-1)*p-s,w=p;
                auto end=[&](int r) {
                    if(last>=r)return;
                    int score=3*l+m-1-r-q*w;
                    best=min(best,score);evaluated+=r-last;++runpoints;
                    assert(score>=0);
                };
                for(int i=0;i<used && rorder[i]<=right;++i) {
                    int x=rorder[i],v=minimum[x];
                    if(v<q) {
                        end(x-1);
                        ++l;last=max(last,x);
                    } else if(v==q) ++w;
                }
                end(right);
            }
        }
        p+=count;s+=count*q;
    }
}
int main(){
    for(int d=2;d<=6;++d){
        tested=triples=buckets=expansions=evaluated=runpoints=0;best=999999;
        LL raw16=0;
        for(int m=2;m<=4055;++m) {
            int a=m+d;
            vector<int> first(105*a+d+1);
            int period=m/gcd(m,d);
            fill_n(axis,m,-1);
            for(int i=period-1;i>=0;--i)axis[(i*a)%m]=i;
            int narrow=min(period,106),wide=min(period,12*d-1);
            while(narrow>=2 && narrow*(narrow-3)-4*(m-narrow)>=2*d*(narrow-1))--narrow;
            int pmax=m>424*d?15:105;
            int maxp=m>424*d?15:max(narrow,wide)-1;
            for(int h=1;h<=pmax;++h)for(int k=1;k<=h;++k){
                // k*b = h*a+epsilon. The integer interval has open runpoints.
                int start=(h*a-d)/k+1,stop=(h*a+d-1)/k;
                for(int b=max(a+1,start);b<=stop;++b) {
                    if(h*a==k*b || first[b])continue;
                    if(b>=2*a && m>284*d && h>15)continue;
                    first[b]=h;++raw16;
                    if(h<=maxp)test(d,m,b,h,b<2*a?narrow:wide);
                }
            }
        }
        cout<<"d "<<d<<" 16 raw triples "<<raw16<<" 07 "<<triples<<" "<<tested<<" "<<buckets<<" "<<expansions<<" "<<evaluated<<" "<<best<<" checked run endpoints "<<runpoints<<endl;
    }
}
