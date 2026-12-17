// Complete small-instance comparison, including all rejected candidates.
// Path 1 uses boolean additive closure and a two-summand table.
// Path 2 uses congruences, integer linear combinations and minimal residues.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <numeric>
#include <vector>
#ifdef NDEBUG
#error Compile without NDEBUG
#endif
using namespace std;
using I=long long;
constexpr int limit=120;

struct Data {
    I a_bad=0, b_bad=0, conductor_bad=0, eligible=0, noncoprime=0, nonmultiple=0;
    I sumL=0, sumD=0, sumE=0;
    int largest_depth=0;
    bool seen[limit+1]={};
};

struct Result {
    bool valid;
    int L,D,E;
};

// For fixed generators, compare every b < c <= end (or just c=end).
Result compare(int m,int a,int b,int end,Data& out,bool single=false) {
    assert(1<m && m<a && a<b && b<end);
    const int N=end+m;
    vector<char> member(N),decomp(N);
    member[0]=1;
    for(int x=1;x<N;++x)
        for(int g:{m,a,b}) if(x>=g && member[x-g]) member[x]=1;
    for(int x=m;x<N;++x) if(member[x])
        for(int y=x;y+x<N;++y) if(member[y]) decomp[x+y]=1;
    vector<int> left(N+1),pairs(N+1);
    vector<int> primitives;
    for(int x=0;x<N;++x) {
        left[x+1]=left[x]+member[x];
        pairs[x+1]=pairs[x]+decomp[x];
        if(x>0 && member[x] && !decomp[x]) primitives.push_back(x);
    }
    bool a_bad=(a%m==0), b_bad=false;
    for(int i=0;i*a<=b;++i) b_bad|=(b-i*a)%m==0;
    assert(bool(decomp[a])==a_bad && bool(decomp[b])==b_bad);
    assert((primitives==vector<int>{m,a,b})==(!a_bad && !b_bad));
    vector<int> first(m,N);
    for(int i=0;i*a<N;++i)
        for(int w=i*a;w<N;w+=b) first[w%m]=min(first[w%m],w);

    Result answer{};
    for(int c=(single?end:b+1);c<=end;++c) {
        int q=1+(c-1)/m;
        int L=left[c], D=pairs[c+m]-pairs[c], E=3*L-q*D+q*m-c;
        bool valid=primitives.size()==3 && !member[c-1];
        bool gap=first[(c-1)%m]>c-1;
        assert(valid==(!a_bad && !b_bad && gap));
        int alternativeL=0,alternativeD=0;
        for(int w:first) {
            if(w<c) alternativeL+=1+(c-1-w)/m;
            alternativeD+=w<c+m;
        }
        assert(L==alternativeL && D==alternativeD);
        answer={valid,L,D,E};
        if(a_bad) ++out.a_bad;
        else if(b_bad) ++out.b_bad;
        else if(!gap) ++out.conductor_bad;
        else {
            ++out.eligible;
            if(c<=limit) out.seen[c]=true;
            out.noncoprime+=(gcd(gcd(m,a),b)>1);
            out.nonmultiple+=(c%m!=0);
            out.sumL+=L; out.sumD+=D; out.sumE+=E;
            out.largest_depth=max(out.largest_depth,q);
            if(a-m<=6) assert(E>=0);
        }
    }
    return answer;
}

int main() {
    puts("d,bad_a,bad_b,bad_c,eligible,noncoprime,c_not_multiple_of_m,max_depth,sum_L,sum_D,sum_E");
    for(int d=1;d<=6;++d) {
        Data t;
        for(int m=2;m+d+1<limit;++m)
            for(int b=m+d+1;b<limit;++b)
                compare(m,m+d,b,limit,t);
        fprintf(stderr,"d=%d attainable below %d",d,2*d+6);
        for(int i=1;i<2*d+6;++i) if(t.seen[i]) fprintf(stderr," %d",i);
        fputc(10,stderr);
        for(int i=2*d+6;i<=limit;++i) assert(t.seen[i]);
        printf("%d,%lld,%lld,%lld,%lld,%lld,%lld,%d,%lld,%lld,%lld\n",d,
            t.a_bad,t.b_bad,t.conductor_bad,t.eligible,t.noncoprime,t.nonmultiple,
            t.largest_depth,t.sumL,t.sumD,t.sumE);
    }
    Data scratch;
    auto check=[&](int m,int a,int b,int c,bool valid) {
        Result x=compare(m,a,b,c,scratch,true);
        assert(x.valid==valid);
        fprintf(stderr,"(%d,%d,%d,%d) %s",m,a,b,c,x.valid?"valid":"invalid");
        if(x.valid) fprintf(stderr," L=%d D=%d E=%d",x.L,x.D,x.E);
        fputc('\n',stderr);
        return x.E;
    };
    check(5,10,11,32,false);      // a=2m
    check(13,19,32,51,false);     // b=m+a
    check(13,19,21,53,false);     // c-1=4m
    check(100,106,138,502,true);  // gcd 2
    assert(check(13,19,21,51,true)==0);
    assert(check(19,26,27,90,true)==-1);
}
