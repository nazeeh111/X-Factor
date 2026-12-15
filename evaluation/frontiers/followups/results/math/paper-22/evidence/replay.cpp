// Alternative computation. Direct finite m loops, congruence inverses for y,
// then a residue-based count in decreasing order of conductor in each layer.
// This file shares no code or data files with search.cpp.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <tuple>
#include <vector>
using namespace std;
using I=long long;
using List=map<pair<I,I>,I>;
constexpr I B=42;

I inverse(I a,I m) {
    I x=0,y=1,r=m,s=a%m;
    while (s) {
        I q=r/s;
        I z=x-q*y; x=y; y=z;
        z=r-q*s; r=s; s=z;
    }
    if (r!=1) abort();
    return (x%m+m)%m;
}

struct Rep {
    I cost=0, y=0, x=0;
};

// Make intervals for all multiples of b that a candidate offset could approach.
I allowance(I a,I b,I d,I n,I u,I x) {
    const I s=d*x-u, limit=x+n*(d-1)-2;
    bool possible[80]={};
    for (I k=0;k<=limit*a+s-1;k+=b) {
        I lo=(max(0LL,k-s+1)+a-1)/a;
        I hi=min(limit,(k+s-1)/a);
        for (I j=lo;j<=hi;++j) possible[j]=true;
    }
    I f=0, available=s+n*(d-1)-1;
    for (I j=0;j<=limit;++j) {
        if (!possible[j]) continue;
        if (j+1>available) break;
        available-=j+1;
        ++f;
    }
    return min(d-1,f-x);
}

// Direct m limit comes from z>=1, t<=42, delta>=1, j<=J-H.
List classes(I d) {
    List found;
    const I r=d-1;
    for (I T=1;T<B;++T) for (I H=1;H<=T;++H) {
        const I J=d*H+d+r*r, Q=d*T+d*d+r*r;
        for (I e=-(d-2);e<=d-2;++e) {
            if (e==0) continue;
            I mMax=(d*B-1)*H+(J-H)*(d*T+e);
            for (I m=2;m<=mMax;++m) {
                I a=m+d;
                if ((T*a+e)%H!=0) continue;
                I b=(T*a+e)/H;
                if (b<=a) continue;
                I g=gcd(b,m), mod=m/g, inv=inverse(b/g,mod);
                array<Rep,7> low{};
                I n=0;
                for (I u=1;u<d;++u) {
                    for (I x=1;x<=B;++x) {
                        I target=u-d*x;
                        if (target%g!=0) continue;
                        I y=((target/g)*inv%mod+mod)%mod;
                        if (y>J) continue;
                        I v=x*a+y*b;
                        if (v/m>Q) continue;
                        if (!low[u].x || tie(v,y)<tie(low[u].cost,low[u].y))
                            low[u]={v,y,x};
                    }
                    if (low[u].x) ++n;
                }
                if (n<2) continue;
                for (I u=1;u<d;++u) {
                    I v=u+e;
                    if (v<1 || v>=d || !low[u].x || !low[v].x) continue;
                    if (low[u].x-low[v].x!=T || low[v].y-low[u].y!=H) continue;
                    if ((low[u].x+1)*(low[u].y+1)+(low[v].x+1)*H>m) continue;
                    I sum=0;
                    for (I h=1;h<d;++h) if (low[h].x) {
                        I value=allowance(a,b,d,n,h,low[h].x);
                        if (h==u || h==v || value>0) sum+=value;
                    }
                    if (sum>0) {
                        I& depth=found[make_pair(m,b)];
                        if (depth<Q) depth=Q;
                        break;
                    }
                }
            }
        }
    }
    return found;
}

bool primitive(I m,I a,I b) {
    if (!(1<m && m<a && a<b)) return false;
    if (a/m*m==a) return false;
    for (I x=b/m;x>=0;--x) if ((b-x*m)%a==0) return false;
    return true;
}

// A residue is born at quotient p once. At c=qm it contributes
// max(q-p,0) to L and [p<=q] to D. Move backwards inside each layer.
void check(I m,I a,I b,I Q,ostream& out) {
    out<<a-m<<' '<<m<<' '<<b<<' '<<Q;
    if (!primitive(m,a,b)) { out<<" invalid\n"; return; }
    vector<I> birth(m,Q+1);
    for (I i=0;i*a<(Q+1)*m;++i) {
        for (I t=i*a;t<(Q+1)*m;t+=b) {
            I p=t/m, idx=t-p*m;
            if (p<birth[idx]) birth[idx]=p;
        }
    }
    I N=0,SL=0,SD=0,SE=0,minimum=numeric_limits<I>::max();
    for (I q=Q;q*m>b;--q) {
        I L=0,D=0;
        for (I p:birth) {
            L+=max(q-p,0LL);
            D+=(p<=q);
        }
        for (I u=m;u>0;--u) {
            I c=(q-1)*m+u, p=birth[u-1];
            if (p>=q && c>b) {
                I E=3*L-q*D+m-u;
                if (E<0) {
                    cerr<<"Negative "<<m<<' '<<a<<' '<<b<<' '<<c<<" E="<<E<<'\n';
                    exit(1);
                }
                ++N; SL+=L; SD+=D; SE+=E;
                minimum=min(minimum,E);
            }
            L-=(p<q);
            D-=(p==q);
        }
    }
    out<<' '<<N<<' '<<SL<<' '<<SD<<' '<<SE<<' '<<(N?minimum:-1)<<'\n';
}

int main(int argc,char** argv) {
    if (argc!=2) { cerr<<"Specify one output table path\n";return 2; }
    ofstream out(argv[1]);
    if (!out) return 2;
    for (I d=3;d<=6;++d) {
        const List ls=classes(d);
        for (auto [pair0,Q]:ls) {
            auto [m,b]=pair0;
            check(m,m+d,b,Q,out);
        }
        cout<<"d="<<d<<" replayed="<<ls.size()<<endl;
    }
    out.close();
    return out?0:2;
}
