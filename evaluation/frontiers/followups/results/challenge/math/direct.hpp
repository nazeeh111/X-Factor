// Independent finite oracle. Bits are actual members of <m,a,b> with no residue table.
// Binary shifts add every coefficient. Query both windows by bit rank in each block.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
using LL=long long;
using U=uint64_t;
inline int pop(U a) {return __builtin_popcountll(a);}
inline U low(int k) {return k==64 ? ~U(0) : (U(1)<<k)-1;}
struct Monoid {
    vector<U> h;
    void extend(int g,int end){
        for(int p=g;p<end;p*=2){
            int words=p>>6,t=p&63;
            if(!t) {for(int i=(int)h.size()-1; i>=words;--i)h[i]|=h[i-words];}
            else {
                for(int i=(int)h.size()-1; i>words;--i)
                    h[i]|=(h[i-words]<<t)|(h[i-words-1]>>(64-t));
                h[words]|=h[0]<<t;
            }
        }
    }
    Monoid(int m,int d,int b,int end) : h((end+63)/64+2) {
        h[0]=1;
        extend(m,end);
        extend(m+d,end);
        if (!at(b)) extend(b,end); else h.clear();
    }
    bool at(int i) const {return h[i>>6]&(U(1)<<(i&63));}
    U read(int i) const{
        return (i&63)?(h[i>>6]>>(i&63)) | (h[(i>>6)+1]<<(64-(i&63))):h[i>>6];
    }
    int before(int k) const{
        int z=0;
        for(int i=0;i<k/64;++i)z+=pop(h[i]);
        return z+pop(h[k/64]&low(k%64));
    }
};
struct Totals {
    LL input=0,primitive=0,cuts=0,hits=0,common=0,aligned=0,z=0,L=0,D=0,E=0;
    int maxm=0,maxq=0,maxc=0,minE=1000000000;
    array<int,6> wit{};
    vector<unsigned char> attained;
    void run(int m,int d,int b,int first,int last,int top=-1,bool track=false) {
        ++input;
        first=max(first,b/m+1);
        if (d%m==0 || last<first) return;
        int end=top<0?last*m:top;
        if (end<=b) return;
        Monoid g(m,d,b,end+m);
        if(g.h.empty())return;
        ++primitive;
        if(track && (int)attained.size()<=end)attained.resize(end+1);
        LL oldhits=hits;
        int base=(first-1)*m;
        int left=g.before(base);
        for(int q=first;q<=last;++q,base+=m){
            int right=g.before(base+m)-left;
            int lo=max(0,b-base),hi=min(m,end-base);
            if(hi>lo)cuts+=hi-lo;
            for(int i=0;i<hi;i+=64) {
                int n=min(64,hi-i);
                U enters=g.read(base+i),exits=g.read(base+m+i);
                U ok=~enters&low(n)&~low(min(n,max(0,lo-i)));
                if(ok) {
                    int cnt=pop(ok);
                    int cmax=base+i+64-__builtin_clzll(ok);
                    hits+=cnt;maxc=max(maxc,cmax);maxq=max(maxq,q);
                    aligned+=(cmax==base+m);
                    while(ok) {
                        int pos=__builtin_ctzll(ok);
                        int c=base+i+pos+1;
                        if(track)attained[c]=1;
                        U mask=low(pos+1);
                        int a=pop(mask&enters),l=left+a,w=right+pop(mask&exits)-a;
                        int score=q*(m-w)+3*l-c;
                        L+=l;D+=w;E+=score;z+=(score==0);
                        if(score<minE) {
                            minE=score;wit={m,m+d,b,c,l,w};
                            if(score<0){cerr<<"negative "<<score<<" "<<m<<" "<<m+d<<" "<<b<<" "<<c<<endl;abort();}
                        }
                        ok&=ok-1;
                    }
                }
                left+=pop(enters&low(n));
                right+=pop(exits&low(n))-pop(enters&low(n));
            }
        }
        if(hits>oldhits)maxm=max(maxm,m);
        if(gcd(gcd(m,d),b)>1)common+=hits-oldhits;
    }
    void report(string tag,int d) const {
        cout<<tag<<" "<<d<<" inputs "<<input<<" primitive "<<primitive<<" cuts "<<cuts<<" hits "<<hits
            <<" badcuts "<<cuts-hits<<" shared "<<common<<" aligned "<<aligned
            <<" zeros "<<z<<" sumL "<<L<<" sumD "<<D<<" sumE "<<E<<" maxm "<<maxm
            <<" maxq "<<maxq<<" maxc "<<maxc;
        if (!attained.empty())cout<<" attained "<<count(attained.begin(),attained.end(),1);
        if(hits){cout<<" min "<<minE;for(auto k:wit)cout<<" "<<k;}
        cout<<endl;
    }
};
