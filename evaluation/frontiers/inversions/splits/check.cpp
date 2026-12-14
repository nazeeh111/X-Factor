// Independent check of a split tree. Reverse time and all incumbent chains.
// The local DP charges inversions on their second endpoint and computes
// suffixes first. This translation unit shares no solver code with bound.cpp.
#include <algorithm>
#include <array>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;
constexpr int A=15, R=30, N=A*R, T=1782;
using Counts=array<int,A>;
using Times=array<int,N>;

void check(bool ok, const char* message) {
    if (!ok) throw runtime_error(message);
}

struct Network {
    struct Arc { int job, next; };
    struct State { int begin, end, full_cost; };
    vector<State> states;
    vector<Arc> links;
    vector<int> early, late;
    int root=0, cap=0;
    map<pair<unsigned,int>,int> id;

    // A depth-first construction stores each state AFTER its children.
    int make(unsigned done, int spent, int unavoidable) {
        auto key=make_pair(done,spent);
        auto found=id.find(key);
        if (found!=id.end()) return found->second;
        vector<Arc> outgoing;
        int higher=0;
        for (int j=R-1;j>=0;--j) {
            unsigned bit=1u<<j;
            if (done&bit) {
                ++higher;
                continue;
            }
            int lower=0;
            for (int i=0;i<j;++i) lower+=!(done&(1u<<i));
            int paid=spent+higher;
            int cross=unavoidable+lower-higher;
            if (paid+cross<=cap)
                outgoing.push_back({j,make(done|bit,paid,cross)});
        }
        int i=int(states.size());
        id.emplace(key,i);
        int left=int(links.size());
        links.insert(links.end(),outgoing.begin(),outgoing.end());
        states.push_back({left,int(links.size()),done==(1u<<R)-1?spent:-1});
        return i;
    }

    void build(int k) {
        cap=k;
        root=make(0,0,0);
        id.clear();
        check(root==int(states.size())-1,"Wrong network root");
        early.resize(states.size());
        late.resize(states.size());
    }

    // Here r and z bound STARTS. Only suffixes on admissible terminal
    // costs contribute. The forward pass retains only extendible prefixes.
    int infer(int floor, const int* p, int* r, int* z) {
        for (int i=0;i<=root;++i) {
            auto [first,last,c]=states[i];
            int t=(c>=floor?T:-1);
            for (int k=first;k<last;++k) {
                auto [j,to]=links[k];
                int start=min(z[j],late[to]-p[j]);
                if (start>=r[j]) t=max(t,start);
            }
            late[i]=t;
        }
        if (late[root]<0) return -1;
        fill(early.begin(),early.end(),T+1);
        early[root]=0;
        array<int,R> low{},high{};
        low.fill(T+1);
        high.fill(-1);
        int cheapest=cap+1;
        for (int i=root;i>=0;--i) {
            if (early[i]>late[i]) continue;
            auto [first,last,c]=states[i];
            if (c>=0) cheapest=min(cheapest,c);
            for (int k=first;k<last;++k) {
                auto [j,to]=links[k];
                int a=max(early[i],r[j]), b=min(z[j],late[to]-p[j]);
                if (a>b) continue;
                low[j]=min(low[j],a);
                high[j]=max(high[j],b);
                early[to]=min(early[to],a+p[j]);
            }
        }
        check(cheapest<=cap,"Missing extendible path");
        for (int j=0;j<R;++j) {
            check(low[j]<=high[j],"Missing supported start");
            r[j]=low[j];
            z[j]=high[j];
        }
        return cheapest;
    }
};

struct Box {
    Counts lo{},hi{};
    Times r{},z{};
    array<bool,A> changed{};
};

struct Checker {
    Times duration{},before{},after{};
    int budget;
    vector<Network> dp;
    string tree;
    size_t pos=0;
    long long visited=0,failed=0,calls=0,ignored=0;

    Checker(const string& data, int b, const string& path):budget(b),dp(b-21) {
        ifstream file(data), trace(path);
        string extra;
        check(bool(trace>>tree)&&!(trace>>extra),"Unreadable split tree");
        array<vector<pair<int,int>>,A> rows;
        Times length{},ids{};
        for (int i=0;i<N;++i) {
            int m,start;
            check(bool(file>>m>>length[i]>>start),"Missing operation");
            check(0<=m && m<A && length[i]>0 && length[i]<=T+1 &&
                  start>=0 && start<=T+1,"Invalid operation");
            rows[m].emplace_back(-start,i);
        }
        check(!(file>>extra),"Extra operation data");
        for (int m=0;m<A;++m) {
            check(rows[m].size()==R,"Wrong machine size");
            sort(rows[m].begin(),rows[m].end());
            for (int j=0;j<R;++j) {
                int i=rows[m][j].second;
                ids[i]=m*R+j;
                duration[ids[i]]=length[i];
            }
        }
        for (int i=0;i<N;++i) {
            before[ids[i]]=i%A==A-1?-1:ids[i+1];
            after[ids[i]]=i%A==0?-1:ids[i-1];
        }
        for (int k=0;k<int(dp.size());++k) dp[k].build(k);
    }

    // Necessary tests on order statistics, including both interval endpoints.
    bool possible(Counts lo, Counts hi) const {
        static constexpr Counts minimum{0,1,1,1,1,1,1,2,2,2,2,2,3,3,4};
        sort(lo.begin(),lo.end());
        sort(hi.begin(),hi.end());
        int sum=0;
        for (int i=0;i<A;++i) {
            if (hi[i]<minimum[i]) return false;
            sum+=max(lo[i],minimum[i]);
        }
        return sum<=budget;
    }

    bool restrict_cost(Box& b) const {
        for (int m=0;m<A;++m) {
            int l=b.lo[m],h=b.hi[m];
            if (l>h) return false;
            while (l<=h) {
                Counts high=b.hi;
                high[m]=l;
                if (possible(b.lo,high)) break;
                ++l;
            }
            while (l<=h) {
                Counts low=b.lo;
                low[m]=h;
                if (possible(low,b.hi)) break;
                --h;
            }
            if (l>h) return false;
            if (l!=b.lo[m]||h!=b.hi[m]) {
                b.changed[m]=true;
                b.lo[m]=l;
                b.hi[m]=h;
            }
        }
        return true;
    }

    bool reduce(Box& b) {
        if (!restrict_cost(b)) return false;
        bool work=true;
        while (work) {
            work=false;
            for (int m=A-1;m>=0;--m) {
                if (!b.changed[m]) continue;
                work=true;
                b.changed[m]=false;
                int base=m*R;
                ++calls;
                int need=dp[b.hi[m]].infer(b.lo[m],duration.data()+base,
                                          b.r.data()+base,b.z.data()+base);
                if (need<0) return false;
                if (need>b.lo[m]) {
                    b.lo[m]=need;
                    if (!restrict_cost(b)) return false;
                }
                for (int u=base;u<base+R;++u) {
                    int t=b.r[u]+duration[u];
                    for (int v=after[u];v>=0 && b.r[v]<t;v=after[v]) {
                        if (t>b.z[v]) return false;
                        b.r[v]=t;
                        t+=duration[v];
                        b.changed[v/R]=true;
                    }
                    t=b.z[u];
                    for (int v=before[u];v>=0;v=before[v]) {
                        t-=duration[v];
                        if (b.z[v]<=t) break;
                        if (b.r[v]>t) return false;
                        b.z[v]=t;
                        b.changed[v/R]=true;
                    }
                }
            }
        }
        return true;
    }

    int number() {
        check(pos<tree.size() && '0'<=tree[pos] && tree[pos]<='9',
              "Expected decimal digits");
        int value=0;
        while (pos<tree.size() && '0'<=tree[pos] && tree[pos]<='9') {
            value=10*value+(tree[pos++]-'0');
            check(value<=T,"Oversized time field");
        }
        check(pos<tree.size() && tree[pos++]==',',"Expected comma");
        return value;
    }

    // Read preorder. An independently rejected ancestor certifies every
    // descendant. Still check syntax and reject every unresolved marker.
    void visit(Box b, bool redundant=false, int depth=0) {
        check(depth<=A*(budget-22)+100,"Tree too deep");
        check(pos<tree.size(),"Truncated tree");
        char c=tree[pos++];
        ++visited;
        if (redundant) ++ignored;
        else if (!reduce(b)) {
            ++failed;
            redundant=true;
        }
        if (c=='.') {
            check(redundant,"Unsupported leaf");
            return;
        }
        if (c=='@') {
            int u=number(), t=number();
            check(0<=u && u<N && 0<=t && t<T,"Bad time split");
            int m=u/R, v=m*R+(R-1-u%R);
            int lower=T-duration[v]-t;
            Box left=b;
            left.r[v]=max(left.r[v],lower);
            b.z[v]=min(b.z[v],lower-1);
            left.changed[m]=b.changed[m]=true;
            visit(left,redundant,depth+1);
            visit(b,redundant,depth+1);
            return;
        }
        check('A'<=c&&c<='O'&&pos<tree.size(),"Invalid or unresolved branch");
        int m=c-'A',cut=tree[pos++]-'a';
        check(0<=cut&&cut<budget-22,"Bad threshold");
        Box left=b;
        left.hi[m]=min(left.hi[m],cut);
        left.changed[m]=true;
        b.lo[m]=max(b.lo[m],cut+1);
        b.changed[m]=true;
        visit(left,redundant,depth+1);
        visit(b,redundant,depth+1);
    }

    void run() {
        Box b;
        b.hi.fill(budget-22);
        b.changed.fill(true);
        for (int i=0;i<N;++i) b.z[i]=T-duration[i];
        visit(b);
        check(pos==tree.size(),"Trailing tree data");
        cout << "Verified H " << T << " budget " << budget << " nodes " << visited
             << " rejections " << failed << " redundant " << ignored
             << " calls " << calls << "\nCPU seconds " << double(clock())/CLOCKS_PER_SEC << '\n';
    }
};

int main(int argc,char** argv) {
    try {
        check(argc==4,"Usage: check input.txt budget tree");
        size_t n=0;
        int b=stoi(argv[2],&n);
        check(n==string(argv[2]).size()&&26<=b&&b<=35,"Invalid budget");
        Checker verifier(argv[1],b,argv[3]);
        verifier.run();
        return 0;
    } catch (const exception& e) {
        cerr<<e.what()<<'\n';
        return 1;
    }
}
