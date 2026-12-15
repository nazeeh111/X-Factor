// Independent bounded check by direct reachability. Does not use the
// Apéry diagram, the finite reduction, or any prior search.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <numeric>
using namespace std;

constexpr int maxc=2048;
unsigned char pairIn[2*maxc], inH[2*maxc];
int pre[2*maxc+1];

void run(int d,int top) {
    long long valid=0, noncoprime=0, deep=0, outside=0, nonmultiple=0;
    long long byC[maxc+1]={};
    int maxq=0,minE=1000000000;
    for(int m=2;m+d+1<top;++m) {
        int a=m+d;
        if(a%m==0) continue;
        pairIn[0]=1; pre[1]=1;
        for(int x=1;x<top+m;++x) {
            pairIn[x]=(x>=m && pairIn[x-m]) || (x>=a && pairIn[x-a]);
            pre[x+1]=pre[x]+pairIn[x];
        }
        for(int b=a+1;b<top;++b) if(!pairIn[b]) {
            copy(pairIn,pairIn+b,inH);
            for(int x=b;x<top+m;++x) inH[x]=pairIn[x] | inH[x-b];
            // First window at c=b+1. Among values newly reached using
            // b, only b and possibly b+m enter through b+m.
            int L=pre[b+1]+1;
            int D=pre[b+m+1]-pre[b+1]+1-pairIn[b+m];
            int q=b/m+1,next=q*m;
            int count=0;
            for(int c=b+1;c<=top;++c) {
                if(c>next) { ++q; next+=m; }
                if(!inH[c-1]) {
                    int E=3*L-q*D+next-c;
                    if(E<0) {
                        cerr<<"negative "<<m<<" "<<a<<" "<<b<<" "<<c
                            <<" L="<<L<<" q="<<q<<" D="<<D<<" E="<<E<<"\n";
                        exit(2);
                    }
                    minE=min(minE,E);
                    maxq=max(maxq,q);
                    ++byC[c];
                    ++count;
                    deep+=q>=4;
                    nonmultiple+=c!=next;
                    if(c>400 && q>=4 && L>12 && 3*L<c && 3*a<c+m
                       && b<c+m-a && (q-1)*b>=c) ++outside;
                }
                if(c<top) {
                    L+=inH[c];
                    D+=inH[c+m]-inH[c];
                }
            }
            valid+=count;
            if(gcd(gcd(m,a),b)>1) noncoprime+=count;
        }
    }
    cout<<d<<" "<<valid<<" "<<noncoprime<<" "<<nonmultiple<<" "<<deep<<" "
        <<outside<<" "<<maxq<<" "<<minE<<" "<<byC[top]<<" ";
    for(int c=1;c<=top;++c) if(byC[c]) {
        int start=c;
        while(c<top && byC[c+1]) ++c;
        cout<<start;
        if(c>start) cout<<"-"<<c;
        if(c<top) cout<<",";
    }
    cout<<endl;
}
int main(int argc,char**argv) {
    int top=argc>1?atoi(argv[1]):maxc;
    int lo=argc>2?atoi(argv[2]):1,hi=argc>3?atoi(argv[3]):6;
    if(top<20 || top>maxc || lo<1 || hi>6 || hi<lo) return 1;
    cout<<"gap valid gcd_gt_1 nonmultiple_c q_ge_4 outside max_q min_E valid_at_"
        <<top<<" attained_conductors\n";
    for(int d=lo;d<=hi;++d) run(d,top);
}
