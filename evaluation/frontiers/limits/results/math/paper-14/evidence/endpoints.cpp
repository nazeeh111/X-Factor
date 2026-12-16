// C++17. Search with exact endpoints and incremental residue counts.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>

using namespace std;
constexpr int K = 343;
constexpr int MAXLEVELS = 64;
using Set = bitset<192>;
using Costs = array<unsigned char,MAXLEVELS>;
using Ends = array<int,4>;
using Counter = unsigned long long;
array<int,K> q;
bool deleted[K];
int upper, lower;
double time_limit;
Counter calls, cases, roots, leaves;
vector<int> outside;
int residue(int x,int p) { return (x%p+p)%p; }
bool prime(int p) {
    for(int t=2;t*t<=p;t++) if(p%t==0) return false;
    return p>1;
}
struct Prime {int p,empty;};
vector<Prime> fixed_primes, free_primes;
bool possible(int x) {
    for(auto [p,r]:fixed_primes) if(residue(x,p)==r) return false;
    return true;
}

struct Choice {
    Set block;
    vector<int> members;
    int cost=0;
};
struct Level {
    int p;
    Choice *ref[K]{};  // A pointer per old point to its eligible alternative
    Set base;
    bool base_allowed=false;
    vector<Choice> changes;
};
Level lev[MAXLEVELS];
int depth;

void fail_leaf(int d,Set avail) {
    ++leaves;
    cerr<<"Unexcluded branch, lost "<<d<<" other slots "<<avail.count()<<"\n";
    for(int j=0;j<K;j++) if(!deleted[j]) cerr<<q[j]<<" ";
    for(int j=0;j<(int)outside.size();j++) if(avail[j]) cerr<<outside[j]<<" ";
    cerr<<"\n";
    exit(1);
}

void search(int i, int d, Set avail, Costs cheapest) {
    ++calls;
    if((calls&1048575)==0 && double(clock())/CLOCKS_PER_SEC>time_limit) {
        cerr<<"Stopped at "<<calls<<" calls\n";
        exit(2);
    }
    // A non-reference omission that is too costly now cannot be used later.
    for(int a=i;a<depth;a++) if(cheapest[a]>upper-d) {
        if(!lev[a].base_allowed) return;
        avail &= ~lev[a].base;
    }
    const int need=max(d,lower);
    int n=int(avail.count());
    if(n<need) return;
    for(; i<depth; i++) {
        Level &l=lev[i];
        if(l.base_allowed && (avail & l.base).none()) continue;
        // If some other class is empty we can keep all current survivors.
        if(!cheapest[i] && any_of(l.changes.begin(),l.changes.end(),
               [&](const Choice &c){return !c.cost && (avail & c.block).none();})) continue;
        int room=min(upper,n)-d;
        if(cheapest[i]<=room) for(auto &ch:l.changes) {
            if(ch.cost>room) continue;
            int nd=d+ch.cost;
            Set next=avail & ~ch.block;
            if(int(next.count())<max(nd,lower)) continue;
            Costs costs=cheapest;
            int log[K], len=0;
            for(int k:ch.members) if(!deleted[k]) {
                log[len++]=k;
                deleted[k]=true;
                for(int a=i+1;a<depth;a++) if(auto *c=lev[a].ref[k]) {
                    if(--c->cost<costs[a]) costs[a]=c->cost;
                }
            }
            assert(len==ch.cost);
            search(i+1,nd,next,costs);
            for(int h=0;h<len;h++) {
                int k=log[h];
                deleted[k]=false;
                for(int a=i+1;a<depth;a++) if(auto *c=lev[a].ref[k]) ++c->cost;
            }
        }
        // Unchanged original omission is the final branch, taken in place.
        if(!l.base_allowed) return;
        avail &= ~l.base;
        n=int(avail.count());
        if(n<need) return;
    }
    fail_leaf(d,avail);
}

void solve(Ends e) {
    cases++;
    const int s=e[0],u=e[1],v=e[2],t=e[3];
    auto inside=[&](int x){return x==s||x==t||(u<=x&&x<=v);};
    int d=0;
    for(int k=0;k<K;k++){
        deleted[k]=!inside(q[k]);
        d+=deleted[k];
    }
    if(d>upper) return;
    outside.clear();
    Set avail;
    for(int x=s;x<=t;x++)
        if(inside(x)&&possible(x)&&!binary_search(q.begin(),q.end(),x)){
            avail.set(outside.size());
            outside.push_back(x);
        }
    depth=0;
    Costs cheapest{};
    for(auto [p,r]:free_primes) {
        vector<Choice> C(p);
        vector<bool> forbidden(p,false);
        for(int x:e) forbidden[residue(x,p)]=true;
        for(int k=0;k<K;k++) if(!deleted[k]) {
            auto &c=C[q[k]%p];
            c.cost++;
            c.members.push_back(k);
        }
        for(int k=0;k<(int)outside.size();k++)
            C[residue(outside[k],p)].block.set(k);
        if(any_of(C.begin(),C.end(),
                    [](const Choice &c){return !c.cost&&c.block.none();})) continue;
        assert(depth<MAXLEVELS);
        Level &l=lev[depth];
        l=Level{};
        l.p=p;
        l.base=C[r].block;
        l.base_allowed=!forbidden[r];
        cheapest[depth]=255;
        for(int a=0;a<p;a++) if(a!=r&&!forbidden[a]&&C[a].cost<=upper-d) {
            if(C[a].cost<cheapest[depth]) cheapest[depth]=C[a].cost;
            l.changes.push_back(C[a]);
        }
        if(!l.base_allowed && l.changes.empty()) return;
        // No further vector modifications until all recursive calls finish.
        for(auto &c:l.changes) for(int k:c.members) l.ref[k]=&c;
        depth++;
    }
    roots++;
    search(0,d,avail,cheapest);
}

int main(int argc,char **argv) {
    if(argc!=4){cerr<<"usage: endpoints max_loss min_loss cpu_limit_seconds\n";return 3;}
    upper=atoi(argv[1]); lower=atoi(argv[2]); time_limit=atof(argv[3]);
    assert(0<=lower&&lower<=upper&&upper<=29&&time_limit>0);
    ifstream f("support/engelsma.txt");
    for(int &x:q){
        if(!(f>>x)||x%2!=0) return 3;
        x/=2;
    }
    int extra;
    if(f>>extra) return 3;
    assert(q.front()==0&&q.back()==1170);
    for(int i=1;i<K;i++) assert(q[i]>q[i-1]);
    for(int p=3;p<=K;p++) if(prime(p)) {
        vector<int> C(p);
        for(int x:q) C[x%p]++;
        assert(count(C.begin(),C.end(),0)>=1);
        if(count(C.begin(),C.end(),0)!=1) continue;
        int r=int(find(C.begin(),C.end(),0)-C.begin());
        C[r]=K+1;
        auto &list=*min_element(C.begin(),C.end())>upper?fixed_primes:free_primes;
        list.push_back({p,r});
    }
    for(int s=q[K-1-upper]-1169;s<=q[upper];s++) if(possible(s))
        for(int t=s+1167;t<=s+1169;t++) if(possible(t))
            for(int u=s+1;u<=t-1165;u++) if(possible(u))
                for(int v=s+1165;v<t;v++) if(possible(v))
                    solve({s,u,v,t});
    cout<<"loss interval "<<lower<<".."<<upper<<" cases "<<cases<<" roots "<<roots
        <<" calls "<<calls<<" leaves "<<leaves<<"\n";
}
