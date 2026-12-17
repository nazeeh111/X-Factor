// Independent literal semigroup and positive-pair counts compared with the
// production Apéry scan, without any reduction on (m,a,b,c).
#define SEARCH_LIBRARY
#include "search.cpp"
#include <array>
#include <set>
#include <tuple>
using Record = tuple<int,int,int,int>; // L q D E. All zero means invalid.
constexpr int MAXC=1600;
struct Collector {
    long long tested=0,buckets=0,expanded=0;
    array<Record,MAXC+1> values{};
    void observe(int,int,int,int c,int L,int q,int D,int E) {
        if(c>MAXC || values[c]!=Record{}) abort();
        values[c]={L,q,D,E};
    }
};

Record literal(int m,int a,int b,int c) {
    // Generate exactly the proposed left part by forward closure.
    bool in[2*MAXC]={}, sum[2*MAXC]={};
    in[0]=true;
    for(int x=0;x<c;++x) if(in[x])
        for(int g:{m,a,b}) if(x+g<c) in[x+g]=true;
    if(in[c-1]) return {};
    for(int x=c;x<c+m;++x) in[x]=true;
    for(int x=1;x<c;++x) if(in[x])
        for(int y=x;x+y<c+m;++y) if(in[y]) sum[x+y]=true;
    int L=1, D=0;
    for(int x=1;x<c;++x) {
        if((in[x] && !sum[x]) != (x==m || x==a || x==b)) return {};
        L+=in[x];
    }
    for(int x=c;x<c+m;++x) D+=sum[x];
    int q=0;
    while(q*m<c) ++q;
    return {L,q,D,3*L-q*D+q*m-c};
}

Record compare(const Collector& found,int m,int a,int b,int c) {
    Record truth=literal(m,a,b,c);
    if(found.values[c]!=truth) {
        cerr<<"mismatch "<<m<<" "<<a<<" "<<b<<" "<<c<<"\n";
        exit(1);
    }
    return truth;
}

void control(int m,int a,int b,int c,int sign) {
    Collector out;
    scan<true>(m,a,b,b+m,c+m,out);
    auto value=compare(out,m,a,b,c);
    auto [L,q,D,E]=value;
    if((sign==0 && L) || (sign==1 && (!L || E<0)) || (sign==-1 && (!L || E>=0))) abort();
    cout<<"control "<<m<<" "<<a<<" "<<b<<" "<<c;
    if(!L) cout<<" invalid\n";
    else cout<<" L="<<L<<" q="<<q<<" D="<<D<<" E="<<E<<"\n";
}

int main() {
    control(5,6,11,15,0);  // b=m+a
    control(5,6,12,15,0);  // b=2a
    control(5,6,7,11,0);   // c-1=2m
    control(3,6,7,12,0);   // a=2m
    control(6,8,10,14,1);  // gcd=2, m does not divide c
    control(19,26,27,90,-1);
    control(360,366,480,1439,1);
    control(360,361,480,1440,1);
    constexpr int maxc=80;
    cout<<"gap compared valid gcd_gt_1 nonmultiple_c gap_ge_m min_c max_c c_count max_q min_E\n";
    for(int d=1;d<=6;++d) {
        long long compared=0,valid=0,noncoprime=0,nonmultiple=0,largegap=0;
        int maxq=0,minE=10000000;
        set<int> conductors;
        for(int m=2;m+d+1<maxc;++m) {
            int a=m+d;
            for(int b=a+1;b<maxc;++b) {
                Collector out;
                scan<true>(m,a,b,b+m,maxc+m,out);
                for(int c=b+1;c<=maxc;++c) {
                    ++compared;
                    auto [L,q,D,E]=compare(out,m,a,b,c);
                    if(!L) continue;
                    ++valid;
                    noncoprime+=gcd(gcd(m,a),b)>1;
                    nonmultiple+=c%m!=0;
                    largegap+=d>=m;
                    conductors.insert(c);
                    maxq=max(q,maxq);
                    minE=min(E,minE);
                    if(E<0) abort();
                }
            }
        }
        cout<<d<<" "<<compared<<" "<<valid<<" "<<noncoprime<<" "<<nonmultiple
            <<" "<<largegap<<" "<<*conductors.begin()<<" "<<*conductors.rbegin()
            <<" "<<conductors.size()<<" "<<maxq<<" "<<minE<<"\n";
    }
}
