// C++17. Run without arguments for the complete finite part of the proof.
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
using namespace std;

constexpr int MMAX = 4055;
constexpr int RMAX = 512;
int best[MMAX+1], freq[RMAX], axis[MMAX+1];
int seen[MMAX*112+1000];

struct Counts {
    long long triples=0, tested=0, buckets=0, expanded=0, checked=0;
    int minE=1000000, mm=0, aa=0, bb=0, cc=0;
    void observe(int m,int a,int b,int c,int L,int q,int D,int E) {
        ++checked;
        if(E<minE) { minE=E; mm=m; aa=a; bb=b; cc=c; }
        if(E<0) {
            cerr << "NEG " << m << " " << a << " " << b << " " << c
                 << " " << L << " " << q << " " << D << " " << E << "\n";
            exit(2);
        }
    }
    void print(int d) const {
        cout << d << " " << triples << " " << tested << " " << buckets
             << " " << expanded << " " << checked << " " << minE
             << " (" << mm << "," << aa << "," << bb << "," << cc << ")" << endl;
    }
};

// Enumerate Apéry representatives strictly below stop. For a usable
// triple, the returned value says whether a and b are primitive.
bool apery(int m,int a,int b,int stop) {
    fill(best,best+m,stop);
    const int step=a%m;
    for(int y=0;y<stop;y+=b) {
        bool added=false;
        for(int w=y,r=y%m;w<stop;w+=a) {
            if(best[r]<=w) break; // all translates in this row dominated
            best[r]=w;
            added=true;
            r+=step;
            if(r>=m) r-=m;
        }
        if(!added) break; // the start of this row was dominated
    }
    return best[a%m]==a && best[b%m]==b && b%a!=0;
}

// Check each conductor with start <= C=c+m-1 < stop.
// full=true is used by the independent comparison on the small range.
template<bool full, class Output>
void scan(int m,int a,int b,int start,int stop,Output& out) {
    assert(2<=m && m<=MMAX && b+m<=start && start<stop);
    if(!apery(m,a,b,stop)) return;
    ++out.tested;
    int last=(stop-1)/m;
    assert(last<RMAX);
    fill(freq,freq+last+1,0);
    for(int r=0;r<m;++r) if(best[r]<stop) ++freq[best[r]/m];
    int P=0,S=0;
    for(int q=0;q<=last;++q) {
        if((q+1)*m>start) {
            ++out.buckets;
            // Bound for -E throughout this quotient.
            if(full || 3*S-2*(q-1)*P+q*freq[q]>0) {
                ++out.expanded;
                int left=P,cur=0;
                for(int r=0;r<m && q*m+r<stop;++r) {
                    const int C=q*m+r;
                    if(best[r]<C) { --left; continue; } // c-1 reachable
                    if(best[r]==C) ++cur;
                    if(C<start) continue;
                    int L=q*P-S-left, D=P+cur;
                    out.observe(m,a,b,C-m+1,L,q,D,3*L-q*D+m-1-r);
                }
            }
        }
        P+=freq[q];
        S+=q*freq[q];
    }
}

// p is the least numerator of a near relation found in the necessary
// range. N is an upper bound on width. Neither needs to be attained.
void reduced(int m,int d,int b,int p,int N,Counts& out) {
    ++out.triples;
    const int a=m+d;
    int lower=max(p+1,p>15 ? (m+4*d-1)/(4*d) : m/(17*d)-d);
    if(lower>N) return;
    // Width cannot exceed h whenever h*a = j*b (mod m) and h*a > j*b.
    for(int w=b;w<N*a;w+=b) {
        int h=axis[w%m];
        if(h>=0 && h<N && h*a>w) {
            N=h;
            if(N<lower) return;
        }
    }
    const int stop=(N-1)*a+d*m;
    if(b+m>=stop) return;
    // T>0 requires some cell (i,j) with i*d + (j*b mod m) >= m.
    int first=stop;
    for(int y=0;y<first;y+=b) {
        int i=(m-y%m+d-1)/d;
        first=min(first,y+i*a);
    }
    int start=max({b+m,(lower-1)*a,first});
    if(start<stop) scan<false>(m,a,b,start,stop,out);
}

void checkGap(int d,int end) {
    Counts out;
    for(int m=2;m<=end;++m) {
        const int a=m+d, id=d*(MMAX+1)+m;
        const int period=m/gcd(m,d);
        fill(axis,axis+m,-1);
        for(int h=0;h<period;++h) axis[h*d%m]=h;
        int N1=min(period,106), N2=min(period,12*d-1);
        while(N1>=2 && N1*(N1-3)-4*(m-N1)>=2*d*(N1-1)) --N1;
        int bound=m<=4*d*106 ? max(N1,N2)-1 : 15;
        for(int p=1;p<=bound;++p) for(int l=1;l<=p;++l) {
            const int lo=max(a+1,(p*a-d)/l+1), hi=(p*a+d-1)/l;
            for(int b=lo;b<=hi;++b) {
                if(p*a==l*b || seen[b]==id) continue;
                if(b>=2*a && m>4*d*71 && p>15) continue;
                seen[b]=id;
                reduced(m,d,b,p,b<2*a ? N1 : N2,out);
            }
        }
    }
    out.print(d);
}

#ifndef SEARCH_LIBRARY
int main(int argc,char**argv) {
    int lo=argc>1?atoi(argv[1]):2, hi=argc>2?atoi(argv[2]):6;
    int end=argc>3?atoi(argv[3]):MMAX;
    assert(2<=lo && lo<=hi && hi<=6 && 1<=end && end<=MMAX);
    cout << "gap triples tested buckets expanded evaluated minE first_minimum" << endl;
    for(int d=lo;d<=hi;++d) checkGap(d,end);
}
#endif
