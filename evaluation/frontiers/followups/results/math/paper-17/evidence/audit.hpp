// Optional independent value check. Tabulate the generated monoid by recurrence
// over successive integers. This uses no Apéry minima or sliding updates.
#include <cstdint>
struct Reference {
    using Word = std::uint64_t;
    vector<Word> bits;
    vector<int> counts;
    bool reject;

    bool has(int i) const {
        return i>=0 && ((bits[i/64]>>(i%64))&1);
    }
    int rank(int n) const { // number of represented integers in [0,n)
        Word mask=(Word(1)<<(n%64))-1;
        return counts[n/64]+__builtin_popcountll(bits[n/64]&mask);
    }
    Reference(int q,int m,int a,int b,int lo) {
        const int end=q*m-lo+m;
        bits.assign(end/64+1,0);
        bits[0]=1;
        if(m<64) {
            for(int i=1;i<end;i++)
                if(has(i-m)||has(i-a)||has(i-b))
                    bits[i/64]|=Word(1)<<(i%64);
        } else {
            // All offsets >=64, so complete each word from earlier words.
            for(int k=1;k<int(bits.size());k++) {
                for(int g:{m,a,b}) {
                    int h=k-g/64, r=g%64;
                    if(h>=0) bits[k]|=bits[h]<<r;
                    if(h>=1 && r!=0) bits[k]|=bits[h-1]>>(64-r);
                }
            }
        }
        // A decomposition of a or b must use at least one smaller generator.
        reject=has(a-m)||has(b-m)||has(b-a);
        counts.resize(bits.size());
        for(int k=1;k<int(bits.size());k++)
            counts[k]=counts[k-1]+__builtin_popcountll(bits[k-1]);
    }
    void compare(int c,int m,bool valid,int L,int D) const {
        if(valid==has(c-1)) fail("conductor test disagrees");
        if(rank(c)!=L || rank(c+m)!=L+D) fail("membership counts disagree");
    }
};

// Reconstruct every threshold visit independently in reverse order. The modular
// inverse, rather than a list of buckets, locates the rows tied at each vertex.
struct VertexAudit {
    int wanted[STOP+1], area[STOP+1], squares[STOP+1];
    int left,q,n,k,J,s,r;
    void prepare(int depth,int offset,int slope,int last,int numerator,int denominator) {
        q=depth;n=offset;k=slope;J=last;r=numerator;s=denominator;
        int inv=0;
        if(s>1) {
            inv=1;
            while((inv*r)%s!=1) ++inv;
        }
        // x=1-epsilon. Sum first and second moments of the actual lengths.
        int N=q+1-n,d=0,z=0;
        for(int h=0;h<=J;h++) {
            int p=max(0,N-k*h-(s-1+h*r)/s);
            d+=p;z+=p*p;
            wanted[h]=-1;
        }
        left=0;
        for(int t=s-1;t>=0;t--) {
            int h0=((s-t)*inv)%s;
            for(int h=h0+((J-h0)/s)*s;h>=h0;h-=s) {
                if(h+s<=J || s==1) {
                    wanted[h]=t;
                    area[h]=d;squares[h]=z;
                    ++left;
                }
                int old=N-k*h-(t+h*r)/s;
                if(old>=0) {
                    ++d;
                    z+=(old+1)*(old+1)-old*old;
                }
            }
        }
        if(left!=(s==1?J+1:J+1-s)) fail("unexpected number of vertices");
    }
    void check(int t,int j,int full,int F,const int *P) {
        if(wanted[j]!=t || full!=area[j] || 2*F!=3*squares[j]-(2*q+3)*full)
            fail("vertex disagreement");
        wanted[j]=-1;--left;
        // For all depths with surviving intervals, additionally evaluate each
        // floor directly. At a tie, h>j has the smaller of the two floors.
        if(q<60) for(int h=0;h<=J;h++) {
            int e=(t+h*r-int(h>j))/s;
            if(P[h]!=max(0,q+1-n-k*h-e)) fail("row length disagreement");
        }
    }
    void finish() const {
        if(left!=0) fail("unvisited vertex");
    }
};
