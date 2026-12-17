// Optional deterministic reconstruction of the branching certificates.
// A timeout never emits a proof. Only the separate checker is trusted.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <tuple>
#include <vector>
using namespace std;
using Bits=uint32_t;
constexpr int J=30, M=15, N=M*J, H=1782;
constexpr Bits all=(1u<<J)-1;
int p[N], inc[N], nextOp[2][N], jobOrder[N], rankOf[N];
int restricted, width, beam, rule, calls, flexible[M];
long long total;
struct Cut { int x,y; };
vector<Cut> trace;
int first(Bits b) { return __builtin_ctz(b); }
Bits bit(int j) { return 1u<<j; }

// Operations are grouped by machine. A bit represents one job in that row.
// z=1 reverses time, the order of every job and each machine precedence.
struct State {
    int r[2][N]{};
    Bits before[2][N]{};
    Bits dirty=0;
    int score=0; // sum of increases in both sets of time bounds

    bool impose(int x,int y) {
        int b=x/J*J, i=x-b, j=y-b;
        if ((before[0][x]&bit(j)) || i==j) return false;
        if (before[0][y]&bit(i)) return true;
        Bits left=before[0][x]|bit(i), right=before[1][y]|bit(j);
        for (Bits t=left;t;t&=t-1) before[1][b+first(t)]|=right;
        for (Bits t=right;t;t&=t-1) before[0][b+first(t)]|=left;
        dirty|=bit(x/J);
        return true;
    }

    bool push(int z,int x,int val) {
        for (;x>=0 && r[z][x]<val;x=nextOp[z][x]) {
            if (val+r[1-z][x]+p[x]>H) return false;
            score+=val-r[z][x];
            r[z][x]=val;
            val+=p[x];
            dirty|=bit(x/J);
        }
        return true;
    }

    bool scan(int m,int z) {
        int b=m*J;
        const auto R=r[z]+b, Q=r[1-z]+b, P=p+b;
        const auto A=before[z]+b, B=before[1-z]+b;
        int rel[J], ddl[J], comp[J], bound[J];
        auto orderPair=[&](int i,int j){return z?impose(b+j,b+i):impose(b+i,b+j);};
        const bool fixed=width==0 && (restricted&bit(m));
        for (int i=0;i<J;i++) {
            rel[i]=ddl[i]=i;
            comp[i]=R[i]+P[i];
            bound[i]=R[i];
        }
        sort(rel,rel+J,[&](int i,int j){return R[i]<R[j];});
        sort(ddl,ddl+J,[&](int i,int j){return Q[i]>Q[j];});
        if (!fixed) for (int i=0;i<J;i++) {
            Bits unknown=all^(A[i]|B[i]|bit(i));
            int latest=H-Q[i]-P[i];
            for (Bits t=unknown;t;t&=t-1) {
                int j=first(t);
                if (comp[j]>latest && !orderPair(i,j)) return false;
            }
        }
        for (int i=0;i<J;i++) {
            int end=0;
            for (int u:rel) if (A[i]&bit(u)) end=max(end,R[u])+P[u];
            if (end>H-Q[i]-P[i]) return false;
            bound[i]=max(bound[i],end);
        }
        if (!fixed) {
            // Deadline prefixes. Scan release thresholds in increasing order.
            int work=0;
            Bits prefix=0;
            for (int d=0;d<J;d++) {
                int y=ddl[d];
                work+=P[y];
                prefix|=bit(y);
                if (d+1<J && Q[y]==Q[ddl[d+1]]) continue;
                int D=H-Q[y], rest=work, finish=0;
                for (int x:rel) {
                    finish=max(finish,R[x]+rest);
                    if (prefix&bit(x)) {
                        if (finish>D) return false;
                        rest-=P[x];
                    } else if (finish+P[x]>D) {
                        for (Bits t=prefix&~A[x];t;t&=t-1)
                            if (!orderPair(first(t),x)) return false;
                    }
                }
            }

            // Not-first inference. For each completion threshold, accumulate
            // qualifying work by deadline, skipping empty prefixes. Deduct
            // x's processing when it belongs to the set under consideration.
            int orders[J], duePos[J], sums[J]{};
            for (int i=0;i<J;i++) {orders[i]=i; duePos[ddl[i]]=i;}
            sort(orders,orders+J,[&](int a,int c){return comp[a]>comp[c];});
            Bits taken=0;
            for (int u:orders) {
                int left[J], best=H;
                for (int i=0;i<J;i++) {
                    left[i]=best;
                    if (i>=duePos[u]) sums[i]+=P[u];
                    if (sums[i]) best=min(best,H-Q[ddl[i]]-sums[i]);
                }
                if (best<0) return false;
                int right=H;
                taken|=bit(u);
                for (int i=J-1;i>=0;i--) {
                    int x=ddl[i];
                    if (sums[i]) right=min(right,H-Q[x]-sums[i]);
                    if (comp[x]>left[i] || comp[x]>right+((taken&bit(x))?P[x]:0))
                        bound[x]=max(bound[x],comp[u]);
                }
            }
        }
        for (int i=0;i<J;i++) if (bound[i]>R[i] && !push(z,b+i,bound[i])) return false;
        return true;
    }

    bool propagate() {
        calls++;
        int last=0;
        while (dirty) {
            Bits later=dirty>>last;
            int m=later?last+first(later):first(dirty);
            last=m+1;
            dirty^=bit(m);
            if (!scan(m,0) || !scan(m,1)) return false;
        }
        return true;
    }

    bool initialize() {
        dirty=bit(M)-1;
        for (int i=0;i<N;i++) {
            for (int z:{0,1}) if (nextOp[z][i]!=-1 && !push(z,nextOp[z][i],p[i])) return false;
            if (restricted&bit(i/J)) for (int j=i/J*J;j<i/J*J+J;j++) {
                int gap=rankOf[j]-rankOf[i];
                if (gap<=0) continue;
                if (width==-1 && gap==1 && (flexible[i/J]&bit(rankOf[i]))) continue;
                if (gap>width && !impose(i,j)) return false;
            }
        }
        return true;
    }
};

// Rank undetermined pairs using residual slack for both orientations,
// overlap in the earliest and latest schedules, and the incumbent gap.
using Option=tuple<int,int,int>;
vector<Option> picks(const State& s) {
    auto R=s.r[0], Q=s.r[1];
    vector<Option> opts;
    for (int x=0;x<N;x++) {
        Bits other=all&~(s.before[0][x]|s.before[1][x]|(bit(x%J+1)-1));
        for (Bits t=other;t;t&=t-1) {
            int y=x/J*J+first(t);
            int a=H-(R[x]+p[x]+p[y]+Q[y]), b=H-(R[y]+p[y]+p[x]+Q[x]);
            int over=min(R[x]+p[x],R[y]+p[y])-max(R[x],R[y]);
            int rev=min(Q[x]+p[x],Q[y]+p[y])-max(Q[x],Q[y]);
            int cost=rule==1 ? 8*min(a,b)+max(a,b)-max(over,rev)
                : a+b-6*(p[x]+p[y])-2*(over+rev)+abs(inc[x]-inc[y]);
            opts.emplace_back(cost,x,y);
        }
    }
    return opts;
}

// Return -1 for an exhaustive refutation, 0 for cutoff, +1 for a witness.
int search(State& s,int depth=0) {
    if (calls>1000000 || depth>1000) return 0;
    auto opts=picks(s);
    if (rule==18 && depth==0) {
        // Try an optional pair on a restricted machine first.
        vector<Option> anchored;
        for (auto [cost,x,y]:opts) {
            if ((restricted&bit(x/J)) && abs(rankOf[x]-rankOf[y])==1)
                anchored.emplace_back(cost,x,y);
        }
        if (!anchored.empty()) opts.swap(anchored);
    }
    if (opts.empty()) {
        fprintf(stderr,"Candidate schedule");
        for (int v:jobOrder) fprintf(stderr," %d",s.r[0][v]);
        fprintf(stderr,"\n");
        return 1;
    }
    int K=min(int(opts.size()),beam);
    partial_sort(opts.begin(),opts.begin()+K,opts.end());
    long long best=-1;
    auto L=make_unique<State>(), R=make_unique<State>();
    auto l=make_unique<State>(), r=make_unique<State>();
    int X=-1, Y=-1;
    bool closed1=false, closed2=false;
    for (int k=0;k<K;k++) {
        auto [cost,x,y]=opts[k];
        if (inc[x]>inc[y]) swap(x,y);
        *l=s;
        *r=s;
        bool a=l->impose(x,y) && l->propagate();
        bool b=r->impose(y,x) && r->propagate();
        if (!a && !b) {
            trace.insert(trace.end(),{{x,y},{-1,-1},{-1,-1}});
            return -1;
        }
        // Favour splits whose two children tighten many start or end times.
        long long product=1LL*(a?l->score-s.score+5:20000)*(b?r->score-s.score+5:20000);
        if (product>best) {
            best=product;
            X=x;
            Y=y;
            swap(L,l);
            swap(R,r);
            closed1=!a;
            closed2=!b;
        }
        if (best>=120000000 && (closed1 || closed2)) break;
    }
    trace.push_back({X,Y});
    if (closed1) trace.push_back({-1,-1});
    else if (int a=search(*L,depth+1); a>=0) return a;
    if (closed2) {trace.push_back({-1,-1}); return -1;}
    return search(*R,depth+1);
}

int main() {
    for (int i=0;i<N;i++) {
        int m,d,t;
        if (scanf("%d%d%d",&m,&d,&t)!=3 || m<0 || m>=M) return 2;
        int x=m*J+i/M;
        p[x]=d;
        inc[x]=t;
        jobOrder[i]=x;
        nextOp[0][x]=-1;
        nextOp[1][x]=i%M ? jobOrder[i-1] : -1;
        if (i%M) nextOp[0][jobOrder[i-1]]=x;
    }
    for (int x=0;x<N;x++) for (int y=x/J*J;y<x/J*J+J;y++)
        if (inc[y]<inc[x]) rankOf[x]++;
    for (int& skipped:flexible) if (scanf("%d",&skipped)!=1) return 2;
    while (scanf("%d%d%d%d",&width,&restricted,&beam,&rule)==4) {
        if (beam<1 || (rule!=1 && rule!=15 && rule!=18)) return 2;
        calls=0;
        trace.clear();
        State s;
        if (!s.initialize() || !s.propagate()) trace.push_back({-1,-1});
        else if (search(s)!=-1) return 1;
        total+=calls;
        printf("%d %d %d %d",width,restricted,beam,rule);
        for (auto [x,y]:trace) {
            if (x<0) printf(" ."); else printf(" %d,%d",x,y);
        }
        printf("\n");
    }
    fprintf(stderr,"Regeneration used %lld propagation calls.\n",total);
}
