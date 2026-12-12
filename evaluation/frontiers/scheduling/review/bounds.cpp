// Separate Ta32 verifier for a text certificate and independently reconstructed
// machine-major data. Every propagation scan asks whether a proposed start
// can leave room for all work forced after it, in both time directions.
// c++ -O2 -std=c++17 bounds.cpp -o bounds
// ./bounds input.txt certificate.txt
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using namespace std;
constexpr int Machines=15, Jobs=30, N=Machines*Jobs;
using Mask=uint32_t;
constexpr Mask one(int a) { return Mask(1)<<a; }
constexpr Mask full=one(Machines)-1;
constexpr int row(int x) { return x/Jobs; }
constexpr int rankof(int x) { return x%Jobs; }
int pop(Mask a){ int k=0; while(a){a&=a-1;++k;}return k; }
void ensure(bool ok,const string& what){if(!ok) throw runtime_error(what);}
array<int,N> timecost, start, previousOp, followingOp, byPublicID;
array<Mask,Machines> eligible;
int horizon;
int closures, splits, positive, checkedRoots, scans;

void input(const string& path) {
    ifstream f(path);
    set<int> used;
    for(int j=0;j<Jobs;++j) {
        int previous=-1;
        Mask visited=0;
        for(int q=0;q<Machines;++q) {
            int x,p,s;
            ensure(bool(f>>x>>p>>s) && 0<=x && x<N && p>0 && s>=0 && p+s<=1783 &&
                   used.insert(x).second && !(visited&one(row(x))), "bad job");
            timecost[x]=p;
            start[x]=s;
            byPublicID[row(x)*Jobs+j]=x;
            visited|=one(row(x));
            previousOp[x]=previous;
            if(previous!=-1) {
                followingOp[previous]=x;
                ensure(start[previous]+timecost[previous]<=s,"job overlap");
            }
            followingOp[x]=-1;
            previous=x;
        }
    }
    int support=0, finish=0;
    for(int m=0;m<Machines;++m) {
        ensure(bool(f>>eligible[m]) && eligible[m]<one(Jobs-1),"bad eligibility mask");
        support+=pop(eligible[m]);
        int end=0;
        for(int i=0;i<Jobs;++i) {
            int x=m*Jobs+i;
            ensure(end<=start[x],"machine overlap");
            end=start[x]+timecost[x];
        }
        finish=max(finish,end);
    }
    f>>ws;
    ensure(f.eof() && finish==1783 && support==81 && !eligible[10],"data checks");
}

using Values=array<int,N>;
struct State {
    Values lo{},hi{};
    array<Mask,N> left{},right{};
    Mask dirty=full;
    State(){ hi.fill(horizon); }

    // Explicitly maintain the predecessor and successor sets of every rank.
    // Adding a<b makes each predecessor of a precede each successor of b.
    bool order(int a,int b) {
        if (left[b]&one(rankof(a))) return true;
        if (a==b || left[a]&one(rankof(b))) return false;
        if (horizon==1783 && start[a]+timecost[a]>start[b])
            throw runtime_error("control order");
        int base=row(a)*Jobs;
        const Mask A=left[a]|one(rankof(a)), B=right[b]|one(rankof(b));
        for(int i=0;i<Jobs;++i) {
            if(one(i)&A) right[base+i]|=B;
            if(one(i)&B) left[base+i]|=A;
        }
        dirty|=one(row(a));
        return true;
    }

    bool timebound(int x,int v,bool backwards) {
        while(x!=-1) {
            if(backwards) {
                if(hi[x]<=horizon-v) break;
                hi[x]=horizon-v;
            } else {
                if(lo[x]>=v) break;
                lo[x]=v;
            }
            if(lo[x]+timecost[x]>hi[x]) return false;
            if(horizon==1783 && (lo[x]>start[x] || hi[x]<start[x]+timecost[x]))
                throw runtime_error("control interval");
            dirty|=one(row(x));
            v+=timecost[x];
            x=backwards?previousOp[x]:followingOp[x];
        }
        return true;
    }

    bool initialize(int width,Mask selected) {
        for(int x=0;x<N;++x) {
            if (previousOp[x]<0 && !timebound(followingOp[x],timecost[x],false)) return false;
            if (followingOp[x]<0 && !timebound(previousOp[x],timecost[x],true)) return false;
        }
        for(int m=0;m<Machines;++m) if(selected&one(m)) {
            for(int i=0;i<Jobs;++i) for(int j=i+1;j<Jobs;++j) {
                bool free=width<0 ? (j==i+1 && (eligible[m]&one(i))) : (j-i<=width);
                if(!free && !order(m*Jobs+i,m*Jobs+j)) return false;
            }
        }
        return true;
    }

    bool sweep(int m,bool backwards) {
        if(++scans>3000000) throw runtime_error("resource scan budget");
        using Line=array<int,Jobs>;
        int base=m*Jobs;
        auto& predecessors=backwards?right:left;
        auto& successors=backwards?left:right;
        auto precedes=[&](int a,int b) {
            return backwards?order(base+b,base+a):order(base+a,base+b);
        };
        Line r,d,arrivals,due,slack;
        const int* p=timecost.data()+base;
        for(int i=0;i<Jobs;++i) {
            int x=base+i;
            r[i]=backwards?horizon-hi[x]:lo[x];
            d[i]=backwards?horizon-lo[x]:hi[x];
            arrivals[i]=due[i]=i;
        }
        sort(arrivals.begin(),arrivals.end(),[&](int a,int b){return r[a]<r[b];});
        sort(due.begin(),due.end(),[&](int a,int b){return d[a]<d[b];});

        // For each candidate x, maintain the minimum remaining capacity at
        // each deadline over all windows just inspected, whose left endpoint
        // is <= r[x]. If p[x] cannot also fit, x finishes later than that
        // deadline. Every task due by the deadline must therefore precede x.
        slack.fill(horizon);
        for(int x:arrivals) {
            int work=0;
            int force=-1;
            for(int y:due) {
                const int D=d[y];
                if(r[y]>=r[x]) work+=p[y];
                if(work && work>D-r[x]) return false;
                slack[y]=min(slack[y],D-r[x]-work);
                if(d[x]>D && slack[y]<p[x]) force=D;
                if(x!=y && r[x]+p[x]+p[y]>D && !precedes(y,x)) return false;
            }
            if(force>=0) for(int y:due) {
                if(d[y]>force) break;
                if(!precedes(y,x)) return false;
            }
        }

        // At a candidate start t, all tasks whose earliest finish exceeds t
        // have to run later, as do known successors. Pack those by deadline
        // after t+p[x], dropping their releases. If they overflow, postpone x
        // until at least one optional successor could have finished before x.
        for(int x=0;x<Jobs;++x) {
            int t=0;
            for(int y:arrivals) if(predecessors[base+x]&one(y))
                t=max(t,r[y])+p[y];
            t=max(t,r[x]);
            int total=t+p[x], escape=horizon+1;
            if(total>d[x]) return false;
            for(int y:due) if(y!=x) {
                if(!(successors[base+x]&one(y))) {
                    if(r[y]+p[y]<=t) continue;
                    escape=min(escape,r[y]+p[y]);
                }
                total+=p[y];
                if(total>d[y]) {
                    if(escape>horizon) return false;
                    t=escape;
                    break;
                }
            }
            if(!timebound(base+x,t,backwards)) return false;
        }
        return true;
    }

    bool feasible_relaxation() {
        while(dirty) for(int m=Machines-1;m>=0;--m) if(dirty&one(m)) {
            dirty^=one(m);
            if(!sweep(m,false) || !sweep(m,true)) return false;
        }
        return true;
    }
};

struct Node{int a,b,l,r;};
struct Proof{
    int w;
    Mask mask;
    vector<Node> tree;
    int parse(istringstream& in,int depth=0) {
        string word;
        ensure(depth<=512 && tree.size()<10000 && bool(in>>word),"missing child or too deep");
        int id=int(tree.size());
        tree.push_back({-1,-1,-1,-1});
        if(word==".") return id;
        istringstream split(word);
        int a,b;
        char comma;
        ensure(bool(split>>a>>comma>>b) && comma==',' && split.eof() &&
               0<=a && a<N && 0<=b && b<N && a!=b && row(a)==row(b),"illegal split");
        int l=parse(in,depth+1),r=parse(in,depth+1);
        tree[id]={byPublicID[a],byPublicID[b],l,r};
        return id;
    }
    explicit Proof(const string& line) {
        istringstream in(line);
        int beam,rule;
        ensure(bool(in>>w>>mask>>beam>>rule) && -1<=w && w<=3 && mask && mask<=full,
               "invalid case");
        parse(in);
        string extra;
        ensure(!(in>>extra),"surplus proof");
    }
    void run(int id,State s,bool consistent) const {
        if(!consistent || !s.feasible_relaxation()) {
            ensure(horizon==1782,"false pruning at 1783");
            ++closures;
            return;
        }
        auto n=tree[id];
        if(n.a<0) {
            ensure(horizon==1783,"unjustified contradiction");
            ++positive;
            return;
        }
        ++splits;
        for(int branch=0;branch<2;++branch) {
            int x=branch?n.b:n.a, y=branch?n.a:n.b;
            if(horizon==1783 && start[x]>start[y]) continue;
            State child=s;
            bool ok=child.order(x,y);
            run(branch?n.r:n.l,child,ok);
        }
    }
    void verify() const {
        State root;
        bool ok=root.initialize(w,mask);
        try { run(0,root,ok); }
        catch(const exception& err) {
            cerr<<"w="<<w<<" mask="<<mask<<" H="<<horizon<<" ";
            throw;
        }
        ++checkedRoots;
    }
};

} // namespace

int main(int argc,char**argv) {
    using namespace std;
    try {
        ensure(argc==3,"usage: bounds input.txt certificate.txt");
        input(argv[1]);
        ifstream in(argv[2]);
        vector<Proof> cases;
        set<pair<int,Mask>> keys;
        string line;
        size_t total=0;
        while(getline(in,line)) {
            cases.emplace_back(line);
            const auto& item=cases.back();
            ensure(keys.emplace(item.w,item.mask).second,"duplicate root");
            total+=item.tree.size();
        }
        ensure(in.eof() && !cases.empty(),"empty proof");
        cout<<"Parsed "<<cases.size()<<" roots and "<<total<<" nodes"<<endl;
        for(int H:{1783,1782}) {
            horizon=H;
            closures=splits=positive=checkedRoots=scans=0;
            for(const Proof& item:cases) item.verify();
            ensure(H==1783?positive==checkedRoots:closures==splits+checkedRoots,"tree incompleteness");
            cout<<"H "<<H<<" roots "<<checkedRoots<<" splits "<<splits<<" closed "<<closures
                <<" controls "<<positive<<" sweeps "<<scans<<endl;
        }
    } catch(const exception& e) {
        cerr<<e.what()<<endl;
        return 1;
    }
}
