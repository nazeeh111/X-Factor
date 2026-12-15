// Independent finite check. This program uses neither a determinant to
// generate candidates nor a per-residue table to evaluate L and D.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>

using Bytes = std::vector<unsigned char>;
const int bound=42;

struct Results {
    long long tried=0, kept=0, cuts=0, valid=0, zeros=0;
    long long Ltotal=0, Dtotal=0, Etotal=0;
    int minE=100000000, m0=0,a0=0,b0=0,c0=0,L0=0,D0=0,maxc=0;
    Bytes base, all;

    void test(int m,int a,int b,int bottom,int top) {
        ++tried;
        const int end=top*m;
        const int start=std::max((bottom-1)*m,b)+1;
        if (start>end || a%m==0) return;

        // The base monoid depends only on m and a. Each caller visits
        // triples by increasing m and keeps the gap fixed per Results.
        const int size=(bound+1)*m+1;
        if (int(base.size())!=size) {
            base.assign(size,0);
            all.resize(size);
            for (int x=0;x<size;x+=m) base[x]=1;
            for (int x=a;x<size;++x) base[x]|=base[x-a];
        }
        if (base[b]) return;
        ++kept;
        cuts+=end-start+1;
        std::copy_n(base.begin(),b,all.begin());
        for(int x=b;x<=end+m;++x) all[x]=base[x]|all[x-b];

        // At cut c the first window is [0,c), the second [c,c+m).
        int left=std::accumulate(all.begin(),all.begin()+start,0);
        int dec=std::accumulate(all.begin()+start,all.begin()+start+m,0);
        int c=start;
        while(c<=end) {
            int depth=1+(c-1)/m;
            int right=depth*m;
            for(;c<=right;++c) {
                if (!all[c-1]) {
                    ++valid;
                    int value=left*3+right-c-depth*dec;
                    if(value<0) {
                        std::cerr<<"FAIL "<<m<<" "<<a<<" "<<b<<" "<<c<<" "<<value<<"\n";
                        std::exit(1);
                    }
                    zeros+=value==0;
                    Ltotal+=left;
                    Dtotal+=dec;
                    Etotal+=value;
                    maxc=std::max(c,maxc);
                    if (value<minE) {
                        minE=value;
                        m0=m; a0=a; b0=b; c0=c; L0=left; D0=dec;
                    }
                }
                dec+=int(all[c+m])-int(all[c]);
                left+=all[c];
            }
        }
    }
    void emit(int d,const char *mode) const {
        std::cout<<d<<' '<<mode<<" inputs "<<tried<<" triples "<<kept
                 <<" cuts "<<cuts<<" valid "<<valid<<" zeros "<<zeros
                 <<" sumL "<<Ltotal<<" sumD "<<Dtotal<<" sumE "<<Etotal
                 <<" max_c "<<maxc;
        if(valid) std::cout<<" min "<<minE<<" at "<<m0<<' '<<a0<<' '<<b0
                          <<' '<<c0<<' '<<L0<<' '<<D0;
        std::cout<<std::endl;
    }
};

int main(int argc,char** argv) {
    for (int gap=2;gap<=6;++gap) {
        if (argc>1 && gap!=std::atoi(argv[1])) continue;
        Results small;
        for (int m=2;m<=gap*bound;++m)
            for (int b=m+gap+1;b<bound*m;++b)
                small.test(m,m+gap,b,1+(m-1)/gap,bound);
        small.emit(gap,"small");
        if (gap==2) continue;

        Results large;
        // In the large region both a and b are at most gap*bound^2.
        // Directly test repeated ceiling indices for each possible b.
        int ceiling=gap*bound*bound;
        for (int m=2;m+gap<ceiling;++m) {
            int qmax=std::min(bound,(m-1)/gap);
            for(int b=m+gap+1;b<=ceiling && b<bound*m;++b) {
                std::uint64_t seen=0;
                int first=bound+1;
                for(int jb=b;jb<qmax*m;jb+=b) {
                    int next=1+jb/m;
                    int delta=next*m-jb;
                    int K=next+1+(delta-1)/gap;
                    if(K>qmax) continue;
                    std::uint64_t bit=std::uint64_t(1)<<K;
                    if (seen&bit) first=std::min(first,K);
                    seen|=bit;
                }
                if (first<=qmax)
                    large.test(m,m+gap,b,first,qmax);
            }
        }
        large.emit(gap,"large");
    }
    std::cout<<"No negative E in the candidate regions."<<std::endl;
}
