// Additional stress test for Section 2. Visit every nonempty downset in
// each small triangle. The integer quantities T, S and w are scaled by m.
#include <algorithm>
#include <cassert>
#include <cstdio>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using I=long long;
static I tested=0, injective=0;
static int m,a,b,T,population;

// Rows 0 to j-1 are fixed. 'first' is the least omitted weight there,
// capped by T. The bit mask records all residues of points already used.
static void extend(int j,int cap,int used,int mask,bool distinct,int first,int sum) {
    int length=max(0,(T-j*b+a-1)/a);
    if(!cap || !length) {
        if(!used) return;
        first=min(first,min(T,j*b));
        int w=T-first;
        int S=2*T*used-3*sum;
        assert(2LL*T*S>=I(used)*w*w);
        assert(2LL*a*b*(population-used)>=I(w)*w);
        if(distinct) {
            assert(4LL*m*a*b>=3LL*first*first);
            ++injective;
        }
        ++tested;
        return;
    }
    for(int k=0;k<=min(length,cap);++k) {
        int weight=k*a+j*b;
        extend(j+1,k,used+k,mask,distinct,min(first,weight),sum);
        // Append the next point before considering length k+1.
        int bit=1<<(weight%m);
        sum+=weight;
        if(mask&bit) distinct=false;
        mask|=bit;
    }
}

int main() {
    for(m=1;m<=12;++m) for(a=m;a<=m+6;++a)
        for(b=a;b<=a+5;++b) for(T=2*m+1;T<=9*m;++T) {
            population=0;
            for(int j=0;j*b<T;++j) population+=(T-j*b+a-1)/a;
            extend(0,population,0,0,true,T,0);
        }
    printf("downsets=%lld injective=%lld\n",tested,injective);
}
