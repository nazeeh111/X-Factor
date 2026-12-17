// Direct census up to conductor 2048. No filtering by the analytic estimates.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
#include "literal.hpp"

using Word=uint64_t;
using Count=long long;
constexpr int C=2048, words=2*C/64;
static_assert(C>=80 && C%64==0);
[[noreturn]] void error(const char *reason) {
    fprintf(stderr,"FAILED %s\n",reason);
    exit(1);
}

struct Generated {
    array<Word,words> z{1};
    void add(int g) {
        // Binary expansion of a nonnegative coefficient of g.
        for(int s=g;s<2*C;s*=2) {
            int k=s/64,r=s%64;
            for(int j=words-1;j>=k;j--) {
                Word x=z[j-k]<<r;
                if(r && j>k) x|=z[j-k-1]>>(64-r);
                z[j]|=x;
            }
        }
    }
    bool at(int i) const {return (z[i/64]>>(i%64))&1;}
};
struct Tally {
    Count raw=0,bad=0,valid=0,runs=0,equality=0;
    int maxq=0;
    array<Count,C+2> delta{};
};
void print(int d,const Tally &t) {
    Count current=0,sum=0;
    int attainable=0;
    printf("%d %lld %lld %lld %lld %lld %lld %d",d,t.raw,t.bad,t.raw-t.bad-t.valid,
           t.valid,t.runs,t.equality,t.maxq);
    for(int c=1;c<=C;c++) {
        current+=t.delta[c];
        if(current<0) error("gap starts");
        if(current) ++attainable;
        sum+=current;
        if(c==80||c==200||c==400||c==512||c==1024) printf(" %lld",sum);
    }
    if(sum!=t.valid || current+t.delta[C+1]!=0) error("gap counts");
    printf(" %lld %d\n",current,attainable);
    fflush(stdout);
}
int main() {
    puts("gap raw nonprimitive wrong_conductor valid gap_runs zeros max_q through80 through200 through400 through512 through1024 at2048 conductors");
    Tally total;
    for(int d=1;d<=6;d++) {
        Tally t;
        for(int m=2;m+d+2<=C;m++) {
            int a=m+d;
            Generated pair;
            pair.add(m);
            bool bad_a=pair.at(a);
            pair.add(a);
            for(int b=a+1;b<C;b++) {
                t.raw+=C-b;
                bool bad=bad_a||pair.at(b);
                Generated full=pair;
                int prefix[words+1];
                if(!bad) {
                    full.add(b);
                    prefix[0]=0;
                    for(int i=0;i<words;i++)
                        prefix[i+1]=prefix[i]+__builtin_popcountll(full.z[i]);
                }
                auto rank=[&](int n) {
                    return prefix[n/64]+__builtin_popcountll(full.z[n/64]&((Word(1)<<(n%64))-1));
                };
                // Extra check through 80, including every rejected ordered tuple.
                for(int c=b+1;c<=80;c++) {
                    Answer ref=direct(m,a,b,c);
                    if((ref.L<0)!=(bad||full.at(c-1))) error("small coverage");
                    if(ref.L>=0 && (ref.L!=rank(c)||ref.L+ref.D!=rank(c+m))) error("small counts");
                }
                if(bad) {t.bad+=C-b; continue;}
                // A gap i gives conductor i+1. Mark starts/ends of gap runs.
                for(int j=b/64;j<C/64;j++) {
                    Word x=full.z[j],gaps=~x;
                    if(j==b/64) gaps&=~Word(0)<<(b%64);
                    if(!gaps) continue;
                    t.valid+=__builtin_popcountll(gaps);
                    Word before=(x<<1)|(j?full.z[j-1]>>63:0);
                    Word after=(x>>1)|((j+1==C/64?Word(1):full.z[j+1])<<63);
                    for(Word mask=gaps&before;mask;mask&=mask-1)
                        ++t.delta[j*64+__builtin_ctzll(mask)+1];
                    for(Word mask=gaps&after;mask;mask&=mask-1) {
                        int c=j*64+__builtin_ctzll(mask)+1;
                        --t.delta[c+1];++t.runs;
                        // E decreases strictly inside a run, so evaluate its minimum.
                        int q=(c+m-1)/m,L=rank(c),D=rank(c+m)-L;
                        int E=3*L-q*D+q*m-c;
                        if(E<0) {
                            fprintf(stderr,"negative %d %d %d %d %d\n",m,a,b,c,E);
                            error("counterexample");
                        }
                        if(E==0) ++t.equality;
                        t.maxq=max(t.maxq,q);
                    }
                }
            }
        }
        print(d,t);
        total.raw+=t.raw;total.bad+=t.bad;total.valid+=t.valid;
        total.runs+=t.runs;total.equality+=t.equality;
        total.maxq=max(total.maxq,t.maxq);
        for(int i=0;i<=C+1;i++)total.delta[i]+=t.delta[i];
    }
    print(0,total);
}
