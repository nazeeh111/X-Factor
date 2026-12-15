// C++17. Full polygon and remaining integer check for depths 4 through 198.
#include "apery.hpp"
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <set>
#include <stdexcept>

using namespace std;
using namespace small_gap;
using Int=long long;
static_assert(numeric_limits<int>::max()>=2147483647);
constexpr int Q=198;

void require(bool condition, const char* why) {
    if (!condition) throw runtime_error(why);
}
struct Point { int b,r,m; }; // coordinates (b/m,r/m)
struct Polygon {
    int n=0;
    Point v[16]{};
    void add(Point x) {
        require(n<16,"increase polygon capacity");
        v[n++]=x;
    }
};
struct Stats {
    Int cells=0, afterBudget=0, residualCells=0, direct=0, eligible=0;
    int bound=0, minE=numeric_limits<int>::max(), maxC=0;
} current, total;
Int tried[7]{}, eligible[7]{};
set<int> conductors;
ofstream ranges; // optional residual cell witness
Int sumL=0, sumD=0, sumE=0;

int q, s[Q+1], cost[Q+1][Q+2];

// Check twice the vertex inequality after multiplying by the denominator.
// For each vertex, best holds the six largest positive terms so far, padded by 0.
bool covered(const Polygon& poly, int len, int F, int M) {
    for (int h=0; h<poly.n; ++h) {
        Point x=poly.v[h];
        Int lhs=2LL*(Int(M)*x.r+Int(F)*x.m);
        if (lhs>=24LL*q*x.m) continue;
        Int best[6]{};
        for (int j=0; j<len && 3*s[j]<2*q; ++j) {
            int gap=(s[j]+1)*x.m-x.r-j*x.b;
            require(gap>=0,"vertex outside floor region");
            for (int w=0; w<6; ++w) {
                Int z=(4*q-6*s[j]-6*w)*x.m-Int(gap+w*x.m)*M;
                if (z<=best[5]) break;
                int t=5;
                while (t && z>best[t-1]) {
                    best[t]=best[t-1];
                    --t;
                }
                best[t]=z;
            }
        }
        if (lhs<accumulate(best,best+6,0LL)) return false;
    }
    return true;
}

// Enumerate all remaining integer inputs. len is the first j with s_j>q.
// Every upper and lower bound is an integer translation of a floor condition
// or the given ordering, except the proven F+p and small-m exclusions.
void exactRange(int len, int F, int firstM, int lastM) {
    ++current.residualCells;
    if (ranges.is_open()) {
        ranges<<q<<' '<<firstM<<' '<<lastM<<' '<<len;
        for (int j=0; j<len; ++j) ranges<<' '<<s[j];
        ranges<<'\n';
    }
    current.bound=max(current.bound,lastM);
    for (int m=firstM; m<=lastM; ++m) {
        for (int p=0; p<m && F+p<6*(2*q-3); ++p) {
            int c=q*m-p;
            int bottom=max(m+2,((q+1)*m-p+len-1)/len);
            int top=c-1;
            for (int j=1; j<len && bottom<=top; ++j) {
                bottom=max(bottom,(s[j]*m-p+j-1)/j);
                top=min(top,((s[j]+1)*m-p-1)/j);
            }
            if (bottom>top) continue;
            for (int b=bottom; b<=top; ++b) {
                require((q-1)*b>=c,"excluded depth regime");
                for (int d=1; d<=6 && d<m && m+d<b; ++d) {
                    if (F+p>=d*(2*q-3)) continue;
                    ++tried[d];
                    ++current.direct;
                    auto result=evaluate(m,m+d,b,c);
                    if (result.status!=valid) continue;
                    ++current.eligible;
                    ++eligible[d];
                    sumL+=result.L;
                    sumD+=result.D;
                    sumE+=result.E;
                    current.maxC=max(current.maxC,c);
                    current.minE=min(current.minE,result.E);
                    conductors.insert(c);
                    if (result.E<0) {
                        cerr<<"Counterexample "<<m<<" "<<m+d<<" "<<b<<" "<<c<<" "<<result.E<<"\n";
                        throw runtime_error("negative result");
                    }
                }
            }
        }
    }
}

void check(const Polygon& poly, int len, int F, int D0) {
    ++current.cells;
    if (F>=6*(2*q-3)) return;
    Point lowR=poly.v[0], highB=poly.v[0];
    for (int j=1; j<poly.n; ++j) {
        Point x=poly.v[j];
        if (x.r*lowR.m<lowR.r*x.m) lowR=x;
        if (x.b*highB.m>highB.b*x.m) highB=x;
    }
    int B=F+(q>=15 ? lowR.r*D0/lowR.m : 0);
    int U=12*(q-1)-B;
    if (U<=0) return;
    ++current.afterBudget;
    int step=(highB.b+highB.m-1)/highB.m;
    require(step>=1 && step<=q,"step outside table");
    int k=q/3+1+(q>=15);
    while (k<=q && cost[step][k]>=2*U) ++k;
    int M=max(4,3*(k-1)*(k-1)*highB.m/(4*highB.b)-6);
    if (covered(poly,len,F,M)) return;

    // Proof checks this endpoint. Binary search only reduces the direct work.
    int hi=1000, lo=M;
    require(lo<hi && covered(poly,len,F,hi),"uncovered large multiplicities");
    while (hi>lo+1) {
        int mid=(lo+hi)/2;
        if (covered(poly,len,F,mid)) hi=mid;
        else lo=mid;
    }
    exactRange(len,F,M,hi-1);
}

// Intersection with r+j*beta=k, for opposite signs on a polygon edge.
Point meet(Point x,Point y,Int vx,Int vy) {
    Int m=x.m*vy-y.m*vx;
    Int b=x.b*vy-y.b*vx;
    Int r=x.r*vy-y.r*vx;
    require(m!=0,"parallel crossing");
    Int g=gcd(m,gcd(b,r));
    if (m<0) g=-g;
    m/=g;
    b/=g;
    r/=g;
    require(1<=m && m<=q && m<=b && b<=q*m && 0<=r && r<=m,
            "unexpected rational vertex");
    return {int(b),int(r),int(m)};
}

void split(Polygon& poly, Polygon& upper, int j, int k) {
    Polygon lower;
    for (int h=0; h<poly.n; ++h) {
        Point x=poly.v[h], y=poly.v[(h+1)%poly.n];
        int vx=x.r+j*x.b-k*x.m, vy=y.r+j*y.b-k*y.m;
        if (vx<=0) lower.add(x);
        if (vx>=0) upper.add(x);
        if ((vx<0 && vy>0) || (vx>0 && vy<0)) {
            Point z=meet(x,y,vx,vy);
            lower.add(z);
            upper.add(z);
        }
    }
    require(upper.n>=3 && lower.n>=3,"degenerate cut");
    poly=lower;
}

// Recursively partition the open cell by the next floor. Closures are used
// to test inequalities. Increasing r infinitesimally covers every admissible
// floor boundary by one of the full-dimensional cells.
void visit(Polygon& poly, int j, int F, int D0) {
    int lo=q+1, hi=-1;
    for (int h=0; h<poly.n; ++h) {
        Point x=poly.v[h];
        lo=min(lo,(x.r+j*x.b)/x.m);
        hi=max(hi,(x.r+j*x.b-1)/x.m);
    }
    hi=min(hi,q+1);
    require(lo<=hi && lo>=j && j<=q,"invalid floor span");
    for (int t=lo; t<=hi; ++t) {
        if (t>q) {
            check(poly,j,F,D0);
            return;
        }
        bool use=(j!=q-1 || t>=q); // complement handled by the small-b theorem
        int f=F+(q+1-t)*(q-3*t)/2;
        int d=D0+q+1-t;
        s[j]=t;
        if (t==hi) {
            if (use) visit(poly,j+1,f,d);
            return;
        }
        Polygon upper;
        split(poly,upper,j,t+1);
        if (use) visit(poly,j+1,f,d);
        poly=upper;
    }
}

void computeDepth() {
    current=Stats{};
    // Twice the minimum cost along a strictly increasing record path.
    for (int step=1; step<=q; ++step) {
        for (int t=q; t>=q/3+1+(q>=15); --t) {
            cost[step][t]=(q+1-t)*(3*t-q-2*(q>=15));
            if (t+step<=q)
                cost[step][t]+=*min_element(cost[step]+t+1,cost[step]+t+step+1);
        }
    }
    Polygon root;
    root.add({1,0,1});
    root.add({q,0,1});
    root.add({q,1,1});
    root.add({1,1,1});
    s[0]=0;
    visit(root,1,q*(q+1)/2,q+1);
    require(current.cells>0,"empty depth");
    cout<<q<<" "<<current.cells<<" "<<current.afterBudget<<" "<<current.residualCells
        <<" "<<current.bound<<" "<<current.direct<<" "<<current.eligible<<" "
        <<(current.eligible? current.minE:-1)<<" "<<current.maxC<<"\n";
    total.cells+=current.cells;
    total.afterBudget+=current.afterBudget;
    total.residualCells+=current.residualCells;
    total.direct+=current.direct;
    total.eligible+=current.eligible;
    total.bound=max(total.bound,current.bound);
    total.maxC=max(total.maxC,current.maxC);
    total.minE=min(total.minE,current.minE);
}

int main(int argc, char** argv) {
    require(argc<=2,"usage: cover [ranges_file]");
    if (argc==2) {
        ranges.exceptions(ios::badbit|ios::failbit);
        ranges.open(argv[1]);
    }
    cout<<"q cells afterBudget residualCells maxM direct eligible minE maxC\n";
    for (q=4; q<=Q; ++q) computeDepth();
    cout<<"total "<<total.cells<<" "<<total.afterBudget<<" "<<total.residualCells
        <<" "<<total.bound<<" "<<total.direct<<" "<<total.eligible<<" "
        <<total.minE<<" "<<total.maxC<<"\n";
    for (int d=1; d<=6; ++d) cout<<"gap "<<d<<" "<<tried[d]<<" "<<eligible[d]<<"\n";
    require(!conductors.empty(),"no direct checks");
    cout<<"direct conductors "<<conductors.size()<<" "<<*conductors.begin()<<" "
        <<*conductors.rbegin()<<"\n";
    cout<<"sums "<<sumL<<" "<<sumD<<" "<<sumE<<"\n";
    if (ranges.is_open()) ranges.close();
    cout<<"PASS\n";
}
