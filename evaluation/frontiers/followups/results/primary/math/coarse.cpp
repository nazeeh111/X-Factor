// Independent verification for the larger of the 07 / 16 domains.
// Reach each residue class of <m,a> by its first axis index. Adding b
// then means a directed cycle per coset mod gcd(m,b). Start each cycle
// at its globally cheapest axis value and make only one trip around.
// Each level block uses bit populations, never a loop over all cuts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Z=int64_t;
using Word=uint64_t;
Word low(int n){return n>=64?~Word(0):n<=0?0:((Word(1)<<n)-1);}
int pop(Word w){return __builtin_popcountll(w);}
struct Stats {
    Z raw=0,primitive=0,buckets=0,expanded=0,eligible=0,explicitCuts=0,zero=0;
    int minimum=int(1e9);
};
static constexpr int MaxM=4055;
static int initial[MaxM],linkTo[MaxM];
static Word earlier[64],newest[64];
void check(int d,int m,int b,int cutoff,Stats& z) {
    int a=m+d,begin=b+m;
    if(begin>=cutoff||a%m==0||initial[b%m]<=b)return;
    ++z.primitive;
    int end=(cutoff-1)/m;
    assert(end<512);
    int starts[512],number[512];
    fill(starts,starts+end+1,-1);fill(number,number+end+1,0);
    int g=gcd(m,b),jump=b%m,cycles=g/gcd(g,d);
    // Classes within the reachable subgroup of Z/gZ have their
    // cheapest initial weights at i*a, i=0,...,cycles-1.
    for(int i=0;i<cycles;i++) {
        int r=(i*d)%m,w=i*a;
        for(int pos=0;pos<m/g;pos++) {
            w=min(w,initial[r]);
            if(w<cutoff) {
                int level=w/m;
                ++number[level];
                linkTo[r]=starts[level];
                starts[level]=r;
            }
            r+=jump;
            if(r>=m)r-=m;
            // Cap at cutoff to avoid accumulating dominated large weights.
            w=min(cutoff,w+b);
        }
    }
    int blocks=(m+63)/64;
    fill(earlier,earlier+blocks,0);fill(newest,newest+blocks,0);
    // Before q, L=#values < (q-1)m, D=#residues occupied up to
    // that preceding level. Relative residue x is C-qm for C=c+m-1.
    int L=0,D=0;
    for(int q=0;q<=end;q++) {
        int fresh=number[q];
        int first=max(0,begin-q*m),stop=min(m,cutoff-q*m);
        if(first<stop)++z.buckets;
        // Throughout a bucket the minimum of 3*prefixOld + m-1-x
        // is at least D: at most m-1-x old entries lie after x.
        if(first<stop && 3*L+D-q*(D+fresh)<0) {
            ++z.expanded;
            for(int r=starts[q];r>=0;r=linkTo[r])newest[r/64]|=Word(1)<<(r%64);
            int l=L,n=D;
            for(int off=0;off<stop;off+=64) {
                int part=off/64;
                Word old=earlier[part],born=newest[part];
                Word valid=low(stop-off)&~(old|low(first-off));
                z.eligible+=pop(valid);
                int add=pop(old),right=pop(born);
                // A coarse lower bound suffices if positive. For other
                // blocks E decreases along each uninterrupted gap run.
                int bound=3*l-q*(n+right)+m-min(stop,off+64);
                if(valid && bound<=z.minimum) {
                    Word ends=valid&~(valid>>1);
                    while(ends) {
                        int i=__builtin_ctzll(ends);
                        int actualL=l+pop(old&low(i+1));
                        int actualD=n+pop(born&low(i+1));
                        int e=3*actualL-q*actualD+m-1-off-i;
                        ++z.explicitCuts;
                        if(e<0) {
                            cerr<<"Negative "<<m<<" "<<a<<" "<<b<<" "<<(q-1)*m+off+i+1<<" "<<e<<endl;
                            exit(2);
                        }
                        z.minimum=min(z.minimum,e);
                        z.zero+=e==0;
                        ends&=ends-1;
                    }
                }
                l+=add;n+=right;
                earlier[part]|=born;newest[part]=0;
            }
        } else {
            for(int r=starts[q];r>=0;r=linkTo[r])earlier[r/64]|=Word(1)<<(r%64);
        }
        L+=D;D+=fresh;
    }
}
void gap(int d) {
    Stats z;
    vector<int> stamp(106*(MaxM+6),0);
    for(int m=2;m<=MaxM;m++) {
        int a=m+d,cutoff=105*a+d*m;
        fill(initial,initial+m,cutoff);
        for(int i=0;i<m/gcd(m,d) && i*a<cutoff;i++)
            initial[(i*d)%m]=i*a;
        int pmax=m<=4*d*106?105:15;
        for(int h=1;h<=pmax;h++)for(int eps=1-d;eps<d;eps++) {
            if(eps==0)continue;
            for(int p=h;p<=pmax;p++) {
                int num=p*a+eps;
                if(num%h)continue;
                int b=num/h;
                if(b<=a || (b>=2*a&&m>4*d*71&&p>15))continue;
                if(stamp[b]==m)continue;
                stamp[b]=m;
                z.raw++;
                check(d,m,b,cutoff,z);
            }
        }
    }
    cout<<d<<" raw "<<z.raw<<" primitive "<<z.primitive<<" buckets "<<z.buckets<<" expanded "<<z.expanded
        <<" eligible "<<z.eligible<<" minE "<<z.minimum<<" evaluated_run_ends "<<z.explicitCuts<<" zeros_in_expanded "<<z.zero<<endl;
}
int main(int argc,char**argv) {
    for(int d=argc>1?stoi(argv[1]):2;d<=(argc>2?stoi(argv[2]):6);d++)gap(d);
}
