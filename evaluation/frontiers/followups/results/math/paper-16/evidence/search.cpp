// Finite test after the reduction. All bounds inclusive except Cend.
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int MMAX=4055;
struct Counts {
    long long triples=0,primitive=0,buckets=0,expanded=0,checked=0;
    int minE=1000000,mm=0,aa=0,bb=0,cc=0;
};
int best[MMAX+1], freq[512];
int seen[MMAX*112+1000];
void test(int m,int d,int b,int N,Counts& z){
    ++z.triples;
    const int a=m+d, Cend=(N-1)*a+d*m;
    if(b+m>=Cend) return;
    fill(best,best+m,Cend);
    // May stop an entire row once dominated by a smaller or equally
    // weighted representation from an earlier row or current row.
    for(int y=0;y<Cend;y+=b){
        bool added=false;
        for(int w=y,r=y%m;w<Cend;w+=a){
            if(best[r]<=w) break;
            best[r]=w; added=true;
            r+=d%m; if(r>=m) r-=m;
        }
        if(!added) break;
    }
    if(best[a%m]!=a || best[b%m]!=b) return;
    // b may tie a multiple of a.
    if(b%a==0) return;
    ++z.primitive;
    int last=(Cend-1)/m;
    assert(last<512);
    fill(freq,freq+last+1,0);
    for(int r=0;r<m;++r) if(best[r]<Cend) ++freq[best[r]/m];
    int P=0,S=0;
    for(int q=0;q<=last;++q){
        if((q+1)*m>b+m){
            ++z.buckets;
            if(3*S-2*(q-1)*P+q*freq[q]>0){
                ++z.expanded;
                int left=P,cur=0;
                for(int r=0;r<m && q*m+r<Cend;++r){
                    const int C=q*m+r;
                    if(best[r]<C){--left;continue;}
                    if(best[r]==C) ++cur;
                    if(C<b+m)continue;
                    int L=q*P-S-left, D=P+cur, E=3*L-q*D+m-1-r;
                    ++z.checked;
                    if(E<z.minE) {z.minE=E;z.mm=m;z.aa=a;z.bb=b;z.cc=C-m+1;}
                    if(E<0){cerr<<"NEG "<<m<<" "<<a<<" "<<b<<" "<<C-m+1<<" "<<L<<" "<<q<<" "<<D<<" "<<E<<"\n";exit(2);}
                }
            }
        }
        P+=freq[q]; S+=q*freq[q];
    }
}
int main(int argc,char**argv){
    int lo=argc>1?atoi(argv[1]):2,hi=argc>2?atoi(argv[2]):6,end=argc>3?atoi(argv[3]):MMAX;
    assert(2<=lo && lo<=hi && hi<=6 && 1<=end && end<=MMAX);
    for(int d=lo;d<=hi;++d){
        Counts z;
        for(int m=2;m<=end;++m){
            int a=m+d,id=d*(MMAX+1)+m;
            int P=m<=4*d*106?105:15;
            for(int p=1;p<=P;++p)for(int l=1;l<=p;++l){
                for(int b=max(a+1,(p*a-d)/l+1); b<=(p*a+d-1)/l;++b){
                    if(p*a==l*b || seen[b]==id)continue;
                    if(b>=2*a && m>4*d*71 && p>15)continue;
                    seen[b]=id;
                    test(m,d,b,106,z);
                }
            }
        }
        cout<<d<<" "<<z.triples<<" "<<z.primitive<<" "<<z.buckets<<" "<<z.expanded<<" "<<z.checked
            <<" "<<z.minE<<" ("<<z.mm<<","<<z.aa<<","<<z.bb<<","<<z.cc<<")"<<endl;
    }
}
