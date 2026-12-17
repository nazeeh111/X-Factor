// Verify a subdivision of the parameter prism by cutting edges and
// reconstructing the new polygon. All geometric comparisons use integers.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <ctime>
#include <utility>
#include <vector>
using namespace std;

namespace certificate {

void insist(bool valid, const string& problem) {
    if (!valid) throw runtime_error(problem);
}

using I = int64_t;
using Point = array<I,4>;  // X, Y, Z, positive denominator
using Segment = pair<Point,Point>;
using Hull = vector<Segment>;
using Cut = array<int,4>;

Hull prism() {
    array<Point,4> lower{{{1,1,0,1}, {2,2,0,1}, {2,3,0,1}, {1,3,0,1}}};
    Hull out;
    for (int i=0; i<4; ++i) {
        Point a=lower[i], b=lower[(i+1)%4];
        out.emplace_back(a,b);
        Point u=a, v=b;
        u[2]=v[2]=1;
        out.emplace_back(a,u);
        out.emplace_back(u,v);
    }
    return out;
}

I distance(const Cut& c, const Point& p) {
    return p[0]*c[0] + p[1]*c[1] + p[2]*c[2] - p[3]*c[3];
}

I orient(const Point& x, const Point& y, const Point& z, int i, int j) {
    // Signed area times twice the product of the three denominators.
    return x[i]*(y[j]*z[3]-z[j]*y[3]) + y[i]*(z[j]*x[3]-x[j]*z[3]) +
           z[i]*(x[j]*y[3]-y[j]*x[3]);
}

pair<Hull,Hull> split(const Hull& input, const Cut& c) {
    Hull minus, plus;
    vector<Point> boundary;
    bool left=false, right=false;
    for (auto [a,b] : input) {
        I u=distance(c,a), v=distance(c,b);
        if (u>v) {swap(u,v); swap(a,b);}
        left|=u<0;
        right|=v>0;
        if (u==0) boundary.push_back(a);
        if (v==0) boundary.push_back(b);
        if (u<0 && v>0) {
            Point p{};
            for (int i=0; i<4; ++i) p[i]=v*a[i]-u*b[i];
            I d=0;
            for (auto x:p) d=gcd(d,x);
            insist(d>0,"No intersection");
            for (auto& x:p) x/=d;
            // Each vertex solves three plane equations. Every two-by-two
            // minor of the first two columns is at most q^2 in magnitude.
            insist(p[3]>0 && p[3]<=3*35*35 && distance(c,p)==0 &&
                p[0]>=p[3] && p[0]<=2*p[3] && p[1]>=p[0] && p[1]<=3*p[3] &&
                p[2]>=0 && p[2]<=p[3],"Invalid intersection");
            minus.emplace_back(a,p);
            plus.emplace_back(p,b);
            boundary.push_back(p);
        } else if (u<0) {
            minus.emplace_back(a,b);
        } else if (v>0) {
            plus.emplace_back(a,b);
        }
        // Edges in the plane are recovered from the polygon below.
    }
    insist(left && right, "Cut does not divide the interior");
    int i=(c[0]!=0) ? 1 : 0;
    int j=(c[2]!=0 && !c[0] && !c[1]) ? 1 : 2;
    sort(boundary.begin(),boundary.end(),[=](const Point& a,const Point& b) {
        I x=a[i]*b[3]-b[i]*a[3];
        return x==0 ? a[j]*b[3]<b[j]*a[3] : x<0;
    });
    boundary.erase(unique(boundary.begin(),boundary.end()),boundary.end());
    int count=0;
    for (int round=0; round<2; ++round) {
        vector<Point> line;
        for (auto p:boundary) {
            while (line.size()>=2 && orient(line[line.size()-2],line.back(),p,i,j)<=0) line.pop_back();
            line.push_back(p);
        }
        for (size_t k=1; k<line.size(); ++k) {
            minus.emplace_back(line[k-1],line[k]);
            plus.emplace_back(line[k-1],line[k]);
            ++count;
        }
        reverse(boundary.begin(),boundary.end());
    }
    insist(count>=3,"Flat polygon");
    return {std::move(minus),std::move(plus)};
}

struct Node {
    int price;
    array<int,3> parent;
    array<int,3> payments{};
    array<int,3> position;
};

// A nonnegative payment goes from a cell to a coordinate predecessor.
// It allocates that predecessor's spare weight to this successor. Validate
// the inequalities again independently of how the payments were found.
void validate(const vector<Node>& nodes) {
    vector<I> rest;
    for (auto& x:nodes) rest.push_back(x.price);
    for (size_t v=0; v<nodes.size(); ++v) {
        for (int i=0; i<3; ++i) {
            int u=nodes[v].parent[i], y=nodes[v].payments[i];
            if (y==0) continue;
            insist(y>0 && u>=0 && size_t(u)<v,"Invalid payment");
            auto expected=nodes[v].position;
            if (--expected[i]<0 || nodes[u].position!=expected)
                throw runtime_error("Payment to a non-predecessor");
            rest[v]+=y;
            rest[u]-=y;
        }
    }
    insist(all_of(rest.begin(),rest.end(),[](I x){return x>=0;}),"Unpaid deficit");
}

struct Link {
    int target;
    int* value;
    int direction;
    bool available() const {return direction>0 || *value>0;}
};

void fund(vector<Node>& nodes) {
    int n=int(nodes.size());
    vector<array<Link,6>> next(n);
    vector<int> sizes(n,0), debt(n), height(n,n);
    deque<int> queue;
    for (int v=0; v<n; ++v) {
        auto& x=nodes[v];
        debt[v]=-x.price;
        if (x.price>0) {
            height[v]=0;
            queue.push_back(v);
        }
        for (int i=0; i<3; ++i) if (int u=x.parent[i]; u>=0) {
            next[v][sizes[v]++]={u,&x.payments[i],1};
            next[u][sizes[u]++]={v,&x.payments[i],-1};
        }
    }
    // Distances from the available surplus, using unpaid edges in reverse.
    while (!queue.empty()) {
        int u=queue.front(); queue.pop_front();
        for (int i=0; i<sizes[u]; ++i) {
            auto e=next[u][i];
            if (e.direction<0 && height[e.target]==n) {
                height[e.target]=height[u]+1;
                queue.push_back(e.target);
            }
        }
    }
    for (int v=n-1; v>=0; --v) if (debt[v]>0) queue.push_back(v);
    while (!queue.empty()) {
        int v=queue.front(); queue.pop_front();
        while (debt[v]>0) {
            insist(height[v]<n, "Infeasible leaf");
            int minimum=n;
            for (int i=0; i<sizes[v] && debt[v]>0; ++i) {
                auto e=next[v][i];
                if (!e.available()) continue;
                int u=e.target;
                if (height[v]==height[u]+1) {
                    int amount=(e.direction>0 ? debt[v] : min(debt[v],*e.value));
                    if (debt[u]<=0 && debt[u]+amount>0) queue.push_back(u);
                    debt[u]+=amount;
                    debt[v]-=amount;
                    *e.value+=e.direction*amount;
                }
                if (e.available()) minimum=min(minimum,height[u]);
            }
            if (debt[v]>0) height[v]=minimum+1;
        }
    }
    validate(nodes);
}

long long base=0, strict=0;
void certify(const Hull& h, int q) {
    vector<Point> points;
    for (auto& edge:h) {
        points.push_back(edge.first);
        points.push_back(edge.second);
    }
    sort(points.begin(),points.end());
    points.erase(unique(points.begin(),points.end()),points.end());
    insist(points.size()>=4,"Missing polyhedron");
    vector<Node> nodes;
    int first[36][36];
    bool free=true;
    // Reverse coordinate nesting relative to the proposer.
    for (int k=0; k<=q; ++k) for (int j=0; j+k<=q; ++j) {
        int least=q+1, high=0, plain=0;
        for (auto p:points) {
            I whole=k*p[1]+j*p[0], shifted=whole+p[2];
            int ceiling=int((shifted+p[3]-1)/p[3]);
            int prior=int((whole+p[3]-1)/p[3]);
            high=max(high,ceiling-1);
            plain=max(plain,prior-1);
            least=min(least,int(shifted/p[3]));
        }
        first[k][j]=int(nodes.size());
        for (int i=0; i<=q-least; ++i) {
            const int earlier=j>0 ? first[k][j-1]+i : -1;
            const int previous=k>0 ? first[k-1][j]+i : -1;
            const int below=i>0 ? first[k][j]+i-1 : -1;
            int level=i+min(high,q-i);
            int penalty=min(high,q-i)-min(plain,q-i);
            free &= (3*q-4*level+penalty==3*q-4*(i+j+k));
            nodes.push_back({3*q-4*level+penalty, {below,earlier,previous}, {}, {i,j,k}});
        }
    }
    if (free) {++base;return;}
    nodes.at(0).price--;
    fund(nodes);
    ++strict;
}

struct Proof {
    int q;
    ifstream in;
    size_t leaves=0, splits=0;
    void read(const Hull& h, int depth=0) {
        insist(depth<=512,"Excess depth");
        string op;
        insist(bool(in>>op),"Missing leaf");
        if (op==".") {
            certify(h,q);
            ++leaves;
            return;
        }
        ++splits;
        Cut c;
        c[0]=stoi(op);
        insist(op==to_string(c[0]) && bool(in>>c[1]>>c[2]>>c[3]),"Invalid cut");
        insist(c[0]>=0 && c[0]<=q && c[1]>=0 && c[1]<=q-c[0] && c[0]+c[1]>0 &&
               (c[2]==0||c[2]==1) && c[3]>=1 && c[3]<=3*q+1,"Invalid cut support");
        auto pair=split(h,c);
        read(pair.first,depth+1);
        read(pair.second,depth+1);
    }
};
} // namespace certificate
int main(int argc,char** argv){
    using namespace certificate;
    try {
        insist(argc==3,"Expected first and last depth");
        int a=stoi(argv[1]),b=stoi(argv[2]);
        insist(1<=a && a<=b && b<=35,"Bad depth");
        for (int q=a; q<=b; ++q) {
            base=strict=0;
            auto tick=clock();
            Proof proof{q,ifstream(to_string(q)+".proof")};
            proof.read(prism());
            string s;
            insist(!(proof.in>>s) && proof.in.eof() && proof.leaves==proof.splits+1,"Extra input");
            insist(base+strict==static_cast<I>(proof.leaves),"Lost cases");
            cout<<"Verified q "<<q<<" base "<<base<<" strict "<<strict<<" sum "<<proof.leaves<<" CPU "<<double(clock()-tick)/CLOCKS_PER_SEC<<endl;
        }
    } catch (const exception& err) {
        cerr<<err.what()<<endl;
        return 1;
    }
}
