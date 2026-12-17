// Reader's independent integer verifier. Standard C++17 plus compiler bit counts.
// Each closure factor is evaluated one 64-bit word at a time. The weight
// of a chosen generator is the lag of the recurrence. No residue table.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using word=uint64_t;
using Z=int64_t;
static int pop(word x) {return __builtin_popcountll(x);}
static int first(word x) {assert(x); return __builtin_ctzll(x);}
static int last(word x) {assert(x); return 63-__builtin_clzll(x);}
static word low(int k) {return k==64?~word(0):((word(1)<<k)-1);}
static int sumidx(word x) {
    // Sum of indices of set positions, by independent binary digits.
    return pop(x&0xaaaaaaaaaaaaaaaaULL)+2*pop(x&0xccccccccccccccccULL)+
        4*pop(x&0xf0f0f0f0f0f0f0f0ULL)+8*pop(x&0xff00ff00ff00ff00ULL)+
        16*pop(x&0xffff0000ffff0000ULL)+32*pop(x>>32);
}
struct Series {
    vector<word> w;
    int size;
    void init(int n) {
        size=(n+63)/64;
        w.assign(size+1,0);
        w[0]=1;
    }
    bool at(int i)const {return (w[i/64]>>(i%64))&1;}
    word bits(int i)const {
        int p=i/64,r=i%64;
        return r?((w[p]>>r)|(w[p+1]<<(64-r))):w[p];
    }
    int rank(int i) const {
        int s=0;
        for(int p=0;p<i/64;p++)s+=pop(w[p]);
        return s+pop(w[i/64]&low(i%64));
    }
    void extend(int g) {
        int b=g/64,r=g%64;
        if(!r) { for(int p=b;p<size;p++) w[p]|=w[p-b]; }
        else if(b) {
            if (b<size) w[b]|=w[0]<<r;
            for (int p=b+1;p<size;p++) w[p]|=(w[p-b]<<r)|(w[p-b-1]>>(64-r));
        } else {
            // Bring in predecessors from the preceding word and saturate
            // this word's acyclic recurrence by doubling the shift.
            word old=0;
            for (int p=0;p<size;p++) {
                word v=w[p]|(old>>(64-r));
                for(int step=r;step<64;step*=2) v|=v<<step;
                w[p]=old=v;
            }
        }
    }
};
struct Totals {
    Z raw=0,nonprim=0,cuts=0,n=0,eq=0,sumL=0,sumD=0,sumE=0,deep=0,aligned=0,common=0;
    int lowE=1000000000,maxq=0,maxc=0;
    vector<word> unionC;
    Z n80=0,n128=0,n200=0,n400=0,n512=0,n1024=0,n2048=0;
    void show(const string& name,int d) const {
        int num=0;for(auto v:unionC)num+=pop(v);
        cout<<name<<" d "<<d;
        if(name=="all")cout<<" raw "<<raw<<" nonprim "<<nonprim;
        cout<<" cuts "<<cuts<<" valid "<<n
          <<" zeros "<<eq<<" min "<<(n?lowE:-1)<<" maxq "<<maxq<<" maxc "<<maxc<<" attainable "<<num
          <<" common "<<common<<" aligned "<<aligned<<" deep "<<deep<<" sumL "<<sumL<<" sumD "<<sumD<<" sumE "<<sumE;
        if(name=="all") cout<<" through80 "<<n80<<" through128 "<<n128<<" through200 "<<n200<<" through400 "<<n400
                            <<" through512 "<<n512<<" through1024 "<<n1024<<" at2048 "<<n2048;
        cout<<endl;
    }
    void see(int c,word pattern) {
        if(!pattern)return;
        int idx=c/64,r=c%64;
        if(idx+1>=int(unionC.size()))unionC.resize(idx+2);
        unionC[idx]|=pattern<<r;
        if(r)unionC[idx+1]|=pattern>>(64-r);
    }
};
static Z upto(int c,word gaps,int top,int count){
    return top<c?0:top>=c+63?count:pop(gaps&low(top-c+1));
}
// Accumulate exact first moments and the least E in all requested cuts.
// For an absent predecessor x and c=x+1, L counts terms through x, L+D
// counts terms through x+m. The second word contains the first by closure.
// Only the fresh differences increase D. Count their effect on all gaps
// by counting each fresh bit's suffix of eligible positions.
template<bool census=false>
static void interval(const Series& G,int m,int a,int b,int lo,int hi,Totals& z) {
    if(lo>hi)return;
    assert(lo>b);
    z.cuts+=hi-lo+1;
    Z previous=z.n;
    int L=G.rank(lo-1),D=G.rank(lo+m-1)-L;
    for(int x=lo-1;x<hi;) {
        int q=x/m+1,cut=q*m;
        int width=min({64,cut-x,hi-x});
        word within=low(width), present=G.bits(x)&within, top=G.bits(x+m)&within;
        assert(!(present&~top));
        word gaps=within^present, newly=top^present;
        int nf=pop(newly);
        if(gaps){
            int count=pop(gaps),c=x+1,high=c+last(gaps);
            z.n+=count; z.maxc=max(z.maxc,high); z.maxq=max(z.maxq,q);
            z.see(c,gaps);
            z.deep+=q>=4?count:0;
            z.aligned+=high==cut;
            if constexpr (census){
                z.n80+=upto(c,gaps,80,count);
                z.n128+=upto(c,gaps,128,count);
                z.n200+=upto(c,gaps,200,count);
                z.n400+=upto(c,gaps,400,count);
                z.n512+=upto(c,gaps,512,count);
                z.n1024+=upto(c,gaps,1024,count);
                z.n2048+=high==2048;
            }
            int totalIndex=sumidx(gaps);
            Z blockL=Z(count)*L+totalIndex-count*(count-1)/2,blockD=Z(count)*D;
            for(word t=newly;t;t&=t-1)blockD+=pop(gaps>>first(t));
            z.sumL+=blockL; z.sumD+=blockD;
            z.sumE+=3*blockL-q*blockD+Z(cut-c)*count-totalIndex;
            // L never decreases and D only increases. A lower bound that
            // beats the old minimum and zero suffices to skip a block.
            if(3*L-q*(D+nf)+cut-high<=z.lowE) {
                for(word t=gaps;t;t&=t-1) {
                    int i=first(t);
                    int l=L+pop(present&low(i+1)), d=D+pop(newly&low(i+1));
                    int e=3*l-q*d+cut-c-i;
                    if(e<0) {cerr<<"Negative "<<m<<' '<<a<<' '<<b<<' '<<c+i<<' '<<l<<' '<<d<<' '<<e<<endl;exit(2);}
                    z.lowE=min(z.lowE,e);z.eq+=e==0;
                }
            }
        }
        L+=pop(present);D+=nf;x+=width;
    }
    if(gcd(gcd(m,a),b)>1)z.common+=z.n-previous;
}
static void all(int d) {
    Totals z;
    Series base,H;
    for(int m=2;m+d+2<=2048;m++){
        int a=m+d;
        base.init(2048+m);
        base.extend(m);
        bool oka=!base.at(a);
        base.extend(a);
        for(int b=a+1;b<2048;b++){
            z.raw+=2048-b;
            if(!oka||base.at(b)){z.nonprim+=2048-b;continue;}
            H=base;
            H.extend(b);
            interval<true>(H,m,a,b,b+1,2048,z);
        }
    }
    z.show("all",d);
}
// Small side of 08 and 10. Derive the cap by trying a boundary count
// directly, independent of the submitted minimized closed form.
int floor_cap(int d,int m,int q) {
    int maxb=0;
    for(int width=2;width<=min(m,q+1);width++) {
        int minimum=width*max(0,q-((width-1)*(m+d)+m-1)/m);
        for(int count=1; count<=width && count*(count+1)<=2*m; count++) {
            if(minimum+width-count>=d*(d-1))continue;
            int t=q*m-1;
            if(count>1)t=min(t,((q+1)*m-1)/(count-1));
            maxb=max(t,maxb);
            break;
        }
    }
    return maxb;
}
static void bounded(int d) {
    Totals A,B,C,S;
    Series base,H;
    for(int m=2;m<87*(d+23);m++) {
        int a=m+d;
        int last=m<=44*d?44*m-1:a+23;
        int bounds[100]={};int top=m<=44*d?44:87;
        if(d>=2 && m<=99*d)for(int q=max(4,(m+d-1)/d);q<=99;q++) {
            bounds[q]=floor_cap(d,m,q);
            if(bounds[q]>a) {
                last=max(last,bounds[q]);
                top=max(top,q);
            }
        }
        base.init((top+1)*m);base.extend(m);
        if(base.at(a))continue;
        base.extend(a);
        for(int b=a+1;b<=last;b++){
            if(base.at(b))continue;
            H=base;H.extend(b);
            int lo=max(b+1,((m-1)/d)*m+1);
            if(m<=44*d)interval(H,m,a,b,lo,44*m,A);
            if(d>=2 && m<=42*d)interval(H,m,a,b,lo,42*m,C);
            if(b<=a+23) {
                int left=max(b+1,(m/(b-m))*m+1);
                int right=min(87,(m-1)/d)*m;
                interval(H,m,a,b,left,right,B);
            }
            if(d>=2 && m<=99*d) {
                int firstq=max({4,(m+d-1)/d,b/m+1});
                for(int q=firstq;q<=99;q++)if(b<=bounds[q]){
                    int start=q;
                    while(q<99&&b<=bounds[q+1])q++;
                    interval(H,m,a,b,max(b+1,(start-1)*m+1),q*m,S);
                }
            }
        }
    }
    A.show("A",d);B.show("B",d);
    if(d>=2){C.show("09-small",d);S.show("08+10-small",d);}
}
// Enumerate the large side in 09 using bands of b independently.
// For j,l and K, the requirement (K-1)d < l*a-j*b <= K*d
// is a closed integer interval in b. A repeated K gives two bands.
static void bands(int d) {
    Totals z;
    Series base,H;
    const int top=42,limit=d*top*top;
    vector<int> firstK(limit+1);
    vector<word> present(limit+1);
    for(int m=2;m+d<limit;m++) {
        int a=m+d,Q=min(top,(m-1)/d),lastB=min(limit,Q*m-1);
        if(Q<4||lastB<=a)continue;
        fill(firstK.begin()+a+1,firstK.begin()+lastB+1,Q+1);
        fill(present.begin()+a+1,present.begin()+lastB+1,0);
        for(int j=1;j<Q;j++)for(int ell=j+1;ell<Q;ell++) {
            int first=max(a+1,(ell*a-Q*d+j-1)/j);
            int last=min(lastB,(ell*a-ell*d-1)/j);
            for(int b=first;b<=last;b++) {
                int K=(ell*a-j*b+d-1)/d;
                assert(ell<K&&K<=Q);
                word key=word(1)<<K;
                if(present[b]&key)firstK[b]=min(firstK[b],K);
                present[b]|=key;
            }
        }
        base.init((Q+1)*m);base.extend(m);
        if(base.at(a))continue;
        base.extend(a);
        for(int b=a+1;b<=lastB;b++)if(firstK[b]<=Q&&!base.at(b)){
            H=base;H.extend(b);
            interval(H,m,a,b,max(b+1,(firstK[b]-1)*m+1),Q*m,z);
        }
    }
    z.show("09-large",d);
}
static void tables() {
    int d,m,b,Q,minE;
    Z cnt,sumL,sumD,sumE;
    Z total=0,rows=0;
    while(cin>>d>>m>>b>>Q>>cnt>>sumL>>sumD>>sumE>>minE) {
        assert(d>=3&&d<=6 && m>1 && m<80000 && b>m+d && b<Q*m && Q<=307);
        Series G;
        G.init((Q+1)*m);G.extend(m);assert(!G.at(m+d));G.extend(m+d);assert(!G.at(b));G.extend(b);
        Totals z;
        interval(G,m,m+d,b,b+1,Q*m,z);
        assert(z.n==cnt&&z.sumL==sumL&&z.sumD==sumD&&z.sumE==sumE&&z.lowE==minE);
        total+=z.n;rows++;
    }
    cout<<"22 verified rows "<<rows<<" total eligible "<<total<<endl;
    assert(cin.eof()&&rows==8059&&total==51916828);
}
int main(int argc,char**argv) {
    if(argc<2)return 1;
    string job=argv[1];
    if(job=="tables"){tables();return 0;}
    int lo=argc>2?stoi(argv[2]):1,hi=argc>3?stoi(argv[3]):6;
    for(int d=lo;d<=hi;d++) {
        if(job=="all")all(d);
        else if(job=="bounded")bounded(d);
        else if(job=="bands"){if(d>=3)bands(d);}
        else return 1;
    }
    return 0;
}
