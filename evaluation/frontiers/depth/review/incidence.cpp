// C++17. Read one preorder tree on stdin. Vertices remember their tight
// inequalities. No polygon projection, sorting by angle or hull routines.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using Z = int64_t;
static_assert(numeric_limits<int>::digits>=31);
using Tuple = array<Z, 4>;
using Index = array<int, 3>;
void need(bool ok, const char* why) {
    if (!ok) throw runtime_error(why);
}

struct Vertex {
    Tuple x;
    bitset<128> tight;
};
using Cell = vector<Vertex>;
Z val(const Tuple& plane, const Tuple& p) {
    return inner_product(plane.begin(), plane.end(), p.begin(), Z(0));
}
Cell start() {
    const Tuple support[] = {
        {1,0,0,-1}, {-1,0,0,2}, {-1,1,0,0},
        {0,-1,0,3}, {0,0,1,0}, {0,0,-1,1}};
    Cell box;
    for (Z a : {1,2}) for (Z b : {a,Z(3)}) for (Z r : {0,1}) {
        Vertex v{{a,b,r,1},{}};
        for (int i=0;i<6;++i) v.tight[i]=(val(support[i], v.x)==0);
        box.push_back(v);
    }
    return box;
}
array<Cell,2> divide(const Cell& box, const Tuple& plane, unsigned level) {
    const unsigned bit=6+level;
    need(bit<128,"incidence depth");
    Cell negative, positive, wall;
    for (Vertex v:box) {
        const Z t=val(plane,v.x);
        if (t<0) negative.push_back(v);
        if (t>0) positive.push_back(v);
        if (!t) {
            v.tight.set(bit);
            wall.push_back(v);
        }
    }
    need(!negative.empty() && !positive.empty(),"empty child");
    for (const Vertex& u:negative) for (const Vertex& v:positive) {
        auto common=u.tight & v.tight;
        if (common.count()<2) continue;
        // Distinct tight planes through two vertices intersect in their edge.
        const Z left=-val(plane,u.x), right=val(plane,v.x);
        Tuple x{};
        Z d=0;
        for (int j=0;j<4;++j) {
            x[j]=left*v.x[j]+right*u.x[j];
            d=gcd(d,x[j]);
        }
        need(d>0,"bad divisor");
        for (Z& item:x) item/=d;
        need(x[3]>=1 && x[3]<=3*24*24 && x[0]>=x[3] && x[0]<=2*x[3] &&
             x[1]>=x[0] && x[1]<=3*x[3] && x[2]>=0 && x[2]<=x[3] &&
             val(plane,x)==0,"bad vertex");
        common.set(bit);
        for (const auto& other:wall) need(other.x!=x,"duplicate vertex");
        wall.push_back({x,common});
    }
    need(wall.size()>=3,"flat cut");
    negative.insert(negative.end(),wall.begin(),wall.end());
    positive.insert(positive.end(),wall.begin(),wall.end());
    return {std::move(negative),std::move(positive)};
}

// Index triples by rank. For a present vertex v, up[d] is its successor
// when present, down[d] is its predecessor, and f[d] is the contribution
// entering v from its predecessor. Reallocate supply up the diagram.
constexpr int N=2925;  // C(27,3)
struct Point {
    Index x, up, down, f;
    int price, cash, level, current;
    bool present;
};
struct Bounds { int lo, hi, plain; };
struct Audit {
    Point P[N];
    int ids[25][25][25];
    Bounds ranges[25][25];
    int q, n=0, count=0, vertices[N], fifo[N];
    Z interiors=0, ordinary=0, strict=0, total=0, rerouted=0, maxrank=0;
    explicit Audit(int q_) : q(q_) {
        for (int rank=0;rank<=q;++rank) for (int j=0;j<=rank;++j)
        for (int k=0;k<=rank-j;++k) {
            int i=rank-j-k;
            need(n<N,"simplex size");
            P[n].x={i,j,k};
            P[n].up=P[n].down={-1,-1,-1};
            P[n].present=false;
            ids[i][j][k]=n++;
        }
        for (int v=0;v<n;++v) {
            auto& p=P[v];
            for (int d=0;d<3;++d) if (p.x[d]>0) {
                Index z=p.x;
                --z[d];
                int u=ids[z[0]][z[1]][z[2]];
                need(u<v && P[u].up[d]<0,"wrong coordinate");
                p.down[d]=u;
                P[u].up[d]=v;
            }
        }
    }
    void bounds(const Cell& box) {
        for (int j=0;j<=q;++j) for (int k=0;k<=q-j;++k) {
            Bounds t{100,-1,0};
            for (const auto& v:box) {
                const auto& r=v.x;
                Z g=r[0]*j+r[1]*k, f=g+r[2];
                t.lo=min(t.lo,int(f/r[3]));
                t.hi=max(t.hi,int((f-1)/r[3]));  // vertex f=0 does not raise max
                if (g) t.plain=max(t.plain,int((g-1)/r[3]));
            }
            need(j+k<=t.lo && t.lo<=t.hi && j+k<=t.plain && t.plain<=t.hi,"bad bounds");
            ranges[j][k]=t;
        }
    }
    // First fund every deficit by borrowing in a single reverse rank sweep.
    // This may leave the origin overdrawn. Only the origin can now be in debt.
    void borrow() {
        for (int at=count-1;at>0;--at) {
            auto& p=P[vertices[at]];
            if (p.cash>=0) continue;
            // Split the initial debt approximately in proportion to
            // coordinate counts. The later residual search repairs this guess.
            int remaining=p.x[0]+p.x[1]+p.x[2];
            for (int d=0;d<3 && p.cash<0;++d) if (p.down[d]>=0) {
                need(P[p.down[d]].present,"missing predecessor");
                const int amount=(remaining/2-p.cash*p.x[d])/remaining;
                p.f[d]=amount;
                p.cash+=amount;
                P[p.down[d]].cash-=amount;
                remaining-=p.x[d];
            }
            need(!p.cash,"residual debt away from origin");
        }
    }
    // Distances to positive cash. A call to draw(v,t) follows these levels
    // to get up to t units at v. It may cancel an earlier contribution.
    void distances() {
        int head=0,tail=0;
        for (int i=0;i<count;++i) {
            const int v=vertices[i];
            auto& p=P[v];
            p.level=(p.cash>0?0:-1);
            p.current=0;
            if (p.cash>0) fifo[tail++]=v;
        }
        auto visit=[&](int u,int level) {
            if (u>=0 && P[u].present && P[u].level<0) {
                P[u].level=level;
                fifo[tail++]=u;
            }
        };
        while (head<tail && P[0].level<0) {
            auto& p=P[fifo[head++]];
            for (int d=0;d<3;++d) {
                visit(p.up[d],p.level+1);
                if (p.f[d]>0) visit(p.down[d],p.level+1);
            }
        }
        need(P[0].level>0,"no cash for origin");
    }
    int draw(int v,int amount) {
        auto& p=P[v];
        if (p.level==0) {
            int r=min(p.cash,amount);
            p.cash-=r;
            return r;
        }
        int left=amount;
        for (int& d=p.current;d<6;++d) {
            const int axis=d%3;
            const int u=d<3?p.down[axis]:p.up[axis];
            if (u<0 || !P[u].present || P[u].level!=p.level-1) continue;
            int& f=d<3?p.f[axis]:P[u].f[axis];
            int limit=d<3?left:min(f,left);
            if (!limit) continue;
            int got=draw(u,limit);
            f+=(d<3?got:-got);
            left-=got;
            if (!left) break;
        }
        return amount-left;
    }
    void validate() const {
        // Check the inequalities directly from each vertex's neighbours.
        for (int t=0;t<count;++t) {
            const int v=vertices[t];
            const Point& p=P[v];
            Z balance=p.price-(v==0);
            for (int d=0;d<3;++d) {
                const int u=p.down[d], w=p.up[d];
                if (p.f[d]!=0) {
                    Index target=p.x;
                    --target[d];
                    need(u>=0 && P[u].present && P[u].x==target && P[u].up[d]==v &&
                         p.f[d]>0,"illegal contribution");
                    balance+=p.f[d];
                }
                if (w>=0 && P[w].present) balance-=P[w].f[d];
            }
            need(balance>=0 && balance==p.cash,"budget violation");
        }
    }
    void terminal(const Cell& box) {
        bounds(box);
        bool plain=true;
        count=0;
        for (int v=0;v<n;++v) {
            auto& p=P[v];
            auto [i,j,k]=p.x;
            const auto& b=ranges[j][k];
            p.present=(b.lo<=q-i);
            if (!p.present) continue;
            int f=min(b.hi,q-i), g=min(b.plain,q-i);
            p.price=3*q-4*i-3*f-g;
            p.cash=p.price-(v==0);
            p.f={0,0,0};
            vertices[count++]=v;
            if (f!=j+k || g!=j+k) plain=false;
        }
        need(count>0 && vertices[0]==0,"absent origin");
        total+=count;
        if (plain) {
            ++ordinary;
            return;
        }
        borrow();
        if (P[0].cash<0) ++rerouted;
        while (P[0].cash<0) {
            distances();
            int got=draw(0,-P[0].cash);
            need(got>0,"no progress");
            P[0].cash+=got;
        }
        validate();
        ++strict;
    }
    void check(const Cell& box, unsigned level=0) {
        maxrank=max(maxrank,Z(level));
        string s;
        need(bool(cin>>s),"incomplete tree");
        if (s==".") {
            terminal(box);
            return;
        }
        Z j=stoll(s),k=0,r=0,h=0;
        need(to_string(j)==s && bool(cin>>k>>r>>h),"invalid record");
        need(j>=0 && j<=q && k>=0 && k<=q-j && j+k>=1 &&
             (r==0 || r==1) && h>0 && h<=3*q+1,"invalid cut");
        ++interiors;
        auto children=divide(box,{j,k,r,-h},level);
        for (const auto& sub:children) check(sub,level+1);
    }
};
int main(int argc,char** argv) {
    try {
        need(argc==2,"one depth required");
        const int q=stoi(argv[1]);
        need(q>=1 && q<=24,"unsupported depth");
        Audit a(q);
        const auto first=clock();
        a.check(start());
        string extra;
        need(cin.eof() || (!(cin>>extra) && cin.eof()),"trailing data");
        need(a.ordinary+a.strict==a.interiors+1,"tree shape");
        cout<<q<<" "<<a.interiors<<" "<<a.ordinary<<" "<<a.strict<<" "<<a.maxrank
            <<" "<<a.total<<" "<<a.rerouted<<" "<<double(clock()-first)/CLOCKS_PER_SEC<<"\n";
        return 0;
    } catch (const exception& e) {
        cerr<<e.what()<<"\n";
        return 1;
    }
}
