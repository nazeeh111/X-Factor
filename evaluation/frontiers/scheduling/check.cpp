// Independent split verifier. Operation IDs here are 15 * job + position.
// The proof contains no time bounds, propagation results or claimed contradictions
// other than "." asking us to derive an inconsistency from scratch.
#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int J = 30, M = 15, N = J*M;
using Set = bitset<J>;
using Times = array<int,N>;
using Row = array<int,J>;
int flexible[M], machine[N], duration[N], start[N], H;
array<Row,M> jobs;
int checked, leaves, controls, cases;

void require(bool ok, const char* message) {
    if (!ok) throw runtime_error(message);
}

struct State {
    // Index by job-major operation. Each bit identifies another job on its machine.
    array<Set,N> pred{}, succ{};
    Times head{}, tail{};
    bitset<M> pending{}, changed{};

    void edge(int u,int v) {
        if (pred[v][u/M]) return;
        if (H==1783) require(start[u]+duration[u]<=start[v],"control precedence violated");
        pred[v].set(u/M);
        succ[u].set(v/M);
        pending.set(machine[u]);
        changed.set(machine[u]);
    }

    // In reverse time the head is a lower bound on time after completion.
    bool raise(int i,int v,bool reverse) {
        auto& r = reverse ? tail : head;
        while (v>r[i]) {
            r[i]=v;
            if (head[i]+tail[i]+duration[i]>H) return false;
            if (H==1783) require(head[i]<=start[i] && start[i]+duration[i]<=H-tail[i],
                                 "control time violated");
            pending.set(machine[i]);
            if (i%M==(reverse?0:M-1)) break;
            v+=duration[i];
            i+=reverse?-1:1;
        }
        return true;
    }

    bool analyze(const Row& row, bool reverse) {
        const auto& r = reverse ? tail : head;
        const auto& q = reverse ? head : tail;
        const auto& before = reverse ? succ : pred;
        const auto& after = reverse ? pred : succ;
        auto due = [&](int x){return H-q[x];};
        auto completion = [&](int x){return r[x]+duration[x];};
        auto precede = [&](int i,int j){if (reverse) edge(j,i); else edge(i,j);};
        Row by_r=row, by_d=row, by_c=row;
        sort(by_r.begin(),by_r.end(),[&](int a,int b){return r[a]>r[b];});
        sort(by_d.begin(),by_d.end(),[&](int a,int b){return due(a)<due(b);});
        sort(by_c.begin(),by_c.end(),[&](int a,int b){return completion(a)>completion(b);});
        Row proposed{};
        Row finishes{};
        for (int x:row) finishes[x/M]=completion(x);
        for (int x:row) {
            for (int y:row) if (x!=y && completion(x)+duration[y]>due(y))
                precede(y,x);
            int load=0;
            for (int y:by_r) if (before[x][y/M]) {
                load+=duration[y];
                proposed[x/M]=max(proposed[x/M],r[y]+load);
            }
        }

        // Deadline prefix S. For x outside S, all of S precedes x if S and x
        // cannot finish together by D. Check every release threshold <= r[x].
        Set S;
        for (int y:by_d) {
            S.set(y/M);
            const int D=due(y);
            Row envelope;
            int load=0;
            for (int k=0;k<J;k++) {
                int u=by_r[k];
                if (S[u/M]) {
                    load+=duration[u];
                    if (r[u]+load>D) return false;
                }
                envelope[k]=r[u]+load;
            }
            int max_work=0;
            for (int k=J-1;k>=0;k--) {
                max_work=max(max_work,envelope[k]);
                int x=by_r[k];
                if (S[x/M] || max_work+duration[x]<=D) continue;
                if ((after[x]&S).any()) return false;
                if ((S & ~before[x]).any())
                    for (int u:row) if (S[u/M]) precede(u,x);
            }

            // If x cannot run before every other selected operation, it
            // starts after at least one completion. Check literal subsets
            // of S in descending order of their earliest completion.

            Row prefix,earliest;
            int n=0;
            load=0;
            for (int u:by_c) if (S[u/M]) {
                load+=duration[u];
                prefix[n]=load;
                earliest[n++]=finishes[u/M];
            }

            // The first prefix exceeding the available time is monotone
            // in the order of the target bounds. Excluding x is automatic
            // for an earlier prefix in completion order. Charging p[x]
            // once less is conservative for all remaining prefixes.
            int k=0;
            for (int x:by_c) {
                while (k<n && prefix[k]<=D-finishes[x/M]) ++k;
                if (k==n) break;
                if (!S[x/M] || earliest[k]>finishes[x/M])
                    proposed[x/M]=max(proposed[x/M],earliest[k]);
            }
            k=0;
            for (int x:by_r) {
                while (k<n && prefix[k]<=D-r[x]) ++k;
                if (k==n) break;
                proposed[x/M]=max(proposed[x/M],earliest[k]);
            }
        }
        for (int x:row) if (!raise(x,proposed[x/M],reverse)) return false;
        return true;
    }

    bool propagate() {
        int m=0;
        while (pending.any()) {
            while (!pending[m]) m=(m+1)%M;
            pending.reset(m);
            auto& row=jobs[m];
            if (changed[m]) {
                changed.reset(m);
                // Warshall closure confined to this machine.
                for (int y:row) for (int x:row) if (pred[x][y/M]) pred[x]|=pred[y];
                for (int y:row) for (int x:row) if (succ[x][y/M]) succ[x]|=succ[y];
                for (int x:row) if (pred[x][x/M]) return false;
            }
            Row chain{};
            bool total=true;
            for (int x:row) {
                if ((pred[x]|succ[x]).count()!=J-1) {total=false; break;}
                chain[pred[x].count()]=x;
            }
            if (total) {
                for (int j=1;j<J;j++) {
                    int a=chain[j-1], b=chain[J-j];
                    if (!raise(chain[j],head[a]+duration[a],false) ||
                        !raise(chain[J-j-1],tail[b]+duration[b],true)) return false;
                }
            } else if (!analyze(row,false) || !analyze(row,true)) return false;
            m=(m+1)%M;
        }
        return true;
    }
};

struct Node {int u,v,right;};
vector<Node> tree;
int read_tree(int depth,int& remaining) {
    require(depth<=1024 && --remaining>=0,"bad tree length");
    int x,y;
    require(bool(cin>>x>>y),"truncated tree");
    int n=int(tree.size());
    tree.push_back({x,y,-1});
    if (x==-1 && y==-1) return n;
    require(0<=x && x<N && 0<=y && y<N && x!=y && machine[x]==machine[y],
            "invalid split");
    read_tree(depth+1,remaining);
    tree[n].right=read_tree(depth+1,remaining);
    return n;
}
void verify(int n, State& s) {
    if (!s.propagate()) {
        require(H==1782,"excluded feasible incumbent");
        ++leaves;
        return;
    }
    auto [u,v,right]=tree[n];
    if (u==-1) {
        require(H==1783,"unsupported leaf");
        ++controls;
        return;
    }
    ++checked;
    if (H==1782 || start[u]<start[v]) {
        auto left=make_unique<State>(s);
        left->edge(u,v);
        verify(n+1,*left);
    }
    if (H==1782 || start[v]<start[u]) {
        s.edge(v,u);
        verify(right,s);
    }
}

int main() {
    try {
        require(bool(cin>>H>>cases) && (H==1782 || H==1783) && cases>0, "header");
        for (int i=0;i<N;i++) {
            require(bool(cin>>machine[i]>>duration[i]>>start[i]),"bad input");
            jobs.at(machine[i]).at(i/M)=i;
        }
        for (int& skipped:flexible) require(bool(cin>>skipped),"missing swap mask");
        for (int i=0;i<cases;i++) {
            int width,mask,len;
            require(bool(cin>>width>>mask>>len) && width>=-1 && width<J && mask>=0 &&
                    mask<(1<<M) && len>0,"bad case");
            tree.clear();
            read_tree(0,len);
            require(len==0,"surplus nodes");
            State s;
            s.pending.set();
            for (int j=0;j<J;j++) {
                int a=j*M,b=a+M-1;
                require(s.raise(a+1,duration[a],false) && s.raise(b-1,duration[b],true),"job too long");
            }
            for (int m=0;m<M;m++) if (mask&(1<<m)) {
                auto row=jobs[m];
                sort(row.begin(),row.end(),[](int x,int y){return start[x]<start[y];});
                for (int k=0;k<J;k++) for (int l=k+1;l<J;l++) {
                    // Width -1 allows the pairs surviving the 1783 row test.
                    if (width==-1 && l==k+1 && (flexible[m]&(1<<k))) continue;
                    if (l-k>width) s.edge(row[k],row[l]);
                }
            }
            try { verify(0,s); } catch (const exception& e) {
                cerr<<"width="<<width<<" mask="<<mask<<" ";
                throw;
            }
        }
        cin>>ws;
        require(cin.eof(),"extra input");
        require(H==1782 ? leaves==checked+cases : controls==cases,"incomplete verification");
        cout<<"H="<<H<<" roots="<<cases<<" splits="<<checked<<" contradictions="<<leaves
            <<" witness_paths="<<controls<<"\n";
    } catch (const exception& e) { cerr<<e.what()<<"\n"; return 1; }
}
