// Independent proof-region check for paper 08, large-m branch.
// Enumerate two physical cells and their SMALL RESIDUES rather than
// eps, K or the difference in row indices. Group by (N,m,b). Compute
// chosen cells by direct weight minimization against all competitors.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Z=int64_t;
struct Counts {
    Z raw=0,groups=0,diagrams=0,probes=0,invalid=0,checked=0;
    int maxq=0,maxm=0,maxc=0,minE=1000000000;
};
int required(int d,int q,int B) {
    int points=max(0,q-B);
    return max(d*q+1,points*(points+1)/2);
}
struct Award {int weight=0, row=0,stamp=0;};
static Award least[60000];
static int clockId;
struct Mark {int j,p;};
void inspect(int N,int d,int m,int b,Counts& z) {
    ++z.groups;
    const int a=m+d,B=d*(d-2)-1,limit=min(99,(m-1)/d);
    assert(m<=d*99*99 && N<=limit && b<N*m);
    for(int w=0;w<=b;w+=a)if((b-w)%m==0)return;
    // For these inputs a mark at (i,j) means ia+jb=Nm+p,
    // so p and j determine i uniquely. First count without
    // testing least representatives to avoid most large triangles.
    array<Mark,100> potential;
    unsigned mask=0;
    int used=0;
    for(int j=1;j*b<N*m;j++) {
        int w=N*m-j*b;
        int i=(w+a-1)/a;
        int p=i*a-w;
        if(p>0 && p<=B && p<i*d) {
            potential[used++]={j,p};
            mask|=1u<<p;
        }
    }
    if(used<2)return;
    bool viable=false;
    for(int v=2;v<m && v<=B+1;v++)
        if(__builtin_popcount(mask&((1u<<v)-1))>(v+d-1)/d)viable=true;
    if(!viable)return;
    ++z.diagrams;
    const int stamp=++clockId;
    // Row order supplies the tie break. Stamps avoid clearing full
    // vectors for the many triples with large m and short prefixes.
    array<int,5200> reached;
    int Dmax=0;
    for(int j=0;j*b<(limit+1)*m;j++) {
        for(int w=j*b;w<(limit+1)*m;w+=a) {
            int r=w%m;
            auto& best=least[r];
            if(best.stamp!=stamp) {
                reached[Dmax++]=r;
                best={w,j,stamp};
            } else if(w<best.weight)best={w,j,stamp};
        }
    }
    auto chosen=[&](int w,int j){
        Award best=least[w%m];
        return best.stamp==stamp && best.weight==w&&best.row==j;
    };
    array<Mark,24> active;
    int n=0;
    for(int k=0;k<used;k++) {
        auto [j,p]=potential[k];
        if(chosen(N*m+p,j))active[n++]={j,p};
    }
    if(n<2)return;
    assert(n<=B);
    // With the same N and (m,b), process each v and each possible
    // reflected row only once. Ordered pairs j1<j2 with nearby p
    // provide the multiplicity of the corresponding witness record.
    for(int v=2;v<=B+1&&v<m;v++) {
        int total=0;
        for(int h=0;h<n;h++)total+=active[h].p<v;
        if(total<=(v+d-1)/d)continue;
        for(int k=0;k+N<=limit;k++) {
            int end=N*m+k*b+v;
            int c=end-m,q=1+(c-1)/m,t=q*m-c;
            if(q>limit||m<required(d,q,B))break;
            if(t>(q+1)*(q+2)/2+B)continue;
            if(q>B+1) {
                int index=q-B-1;
                if(index*b>=end || !chosen(index*b,index) || !chosen((q-1)*a,0))continue;
            }
            int mult=0;
            unsigned available=0;
            for(int h=0;h<n;h++) {
                auto [j,p]=active[h];
                if(p>=v || !chosen(N*m+p+k*b,j+k))continue;
                int left=max(0,p-d+1),right=p+d;
                mult+=__builtin_popcount(available&(((1u<<right)-1)^((1u<<left)-1)));
                assert(!(available&(1u<<p)));
                available|=1u<<p;
            }
            if(!mult)continue;
            z.probes+=mult;
            auto w=least[(c-1)%m];
            if(c<=b||(w.stamp==stamp&&w.weight<c)) {
                z.invalid+=mult;
                continue;
            }
            int D=0,L=0;
            for(int h=0;h<Dmax;h++) {
                int value=least[reached[h]].weight;
                if(value>=end)continue;
                D++;
                L+=(end-1-value)/m;
            }
            int E=3*L-q*D+t;
            if(E<0) {
                cerr<<"Negative "<<m<<" "<<a<<" "<<b<<" "<<c<<" "<<E<<endl;
                exit(2);
            }
            z.checked+=mult;
            z.minE=min(z.minE,E);z.maxq=max(z.maxq,q);
            z.maxm=max(z.maxm,m);z.maxc=max(z.maxc,c);
        }
    }
}
void countGap(int d) {
    Counts z;
    const int B=d*(d-2)-1;
    for(int N=4;N<=99;N++) {
        const int minm=required(d,N,B);
        vector<pair<int,int>> groups;
        // For the two indices i1>i2, j1<j2 define r_t=N-i_t.
        // The two equations r_t*m-j_t*b=i_t*d-p_t recover both
        // integers by a positive determinant. The width difference
        // need only enforce i1-i2>=j2-j1.
        for(int i1=2;i1<N-1;i1++)for(int i2=1;i2<i1;i2++) {
            int r1=N-i1,r2=N-i2;
            for(int j1=1;j1<r1;j1++) {
                int last=j1+i1-i2;
                for(int j2=j1*r2/r1+1;j2<=last;j2++) {
                    int det=j2*r1-j1*r2;
                    // This test remains impossible at larger j2,
                    // since r1*minm > i1*d-1.
                    if(det*minm>j2*(i1*d-1)-j1*max(1,i2*d-B))break;
                    for(int p2=1;p2<=B && p2<i2*d;p2++) {
                        int y=i2*d-p2;
                        for(int p1=max(1,p2-d+1);p1<=B&&p1<p2+d&&p1<i1*d;p1++){
                            if(p1==p2)continue;
                            int x=i1*d-p1;
                            int mnum=j2*x-j1*y;
                            if(mnum<det*minm || mnum%det)continue;
                            int bnum=r2*x-r1*y;
                            if(bnum%det)continue;
                            int m=mnum/det,b=bnum/det;
                            if(b<=m+d)continue;
                            ++z.raw;
                            if(N>=B+2 && (N-B-1)*b>=(N+1)*m)continue;
                            groups.emplace_back(m,b);
                        }
                    }
                }
            }
        }
        sort(groups.begin(),groups.end());
        groups.erase(unique(groups.begin(),groups.end()),groups.end());
        for(auto [m,b]:groups)inspect(N,d,m,b,z);
    }
    cout<<d<<" raw "<<z.raw<<" groups "<<z.groups<<" diagrams "<<z.diagrams
        <<" probes "<<z.probes<<" invalid "<<z.invalid<<" tested "<<z.checked
        <<" min_E "<<z.minE<<" max_q "<<z.maxq<<" max_c "<<z.maxc<<" max_m "<<z.maxm<<endl;
}
int main(int argc,char**argv){
    for(int d=argc>1?stoi(argv[1]):3;d<=(argc>2?stoi(argv[2]):6);d++)countGap(d);
}
