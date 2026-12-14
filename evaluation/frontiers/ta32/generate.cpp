// Rebuild the Ta32 certificates. C++17 with Clang or GCC.
// Based on evaluation/frontiers/scheduling/search.cpp. The original separate
// checker is unmodified. Every search and compaction choice is untrusted.
//
// Input: 450 job-major triples (machine, duration, posted start), 15 allowed
// swap masks, then width, selected mask, probe count, rule, propagation limit.
// The arguments are the frozen archive (for ranking only) and the final
// continuation recipe. --raw as a third argument skips simplification.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Bits=uint32_t;
constexpr int J=30, M=15, N=M*J, H=1782;
constexpr Bits all=(1u<<J)-1;
int p[N], inc[N], nextOp[2][N], jobOrder[N], rankOf[N], chain[N];
int restricted, beam, calls, width, flexible[M];
struct Cut {int x,y;};
vector<Cut> trace;
int first(Bits b){return __builtin_ctz(b);}
Bits bit(int j){return 1u<<j;}

struct State {
    // Coordinates are 30 times machine plus job. Direction 1 is reversed
    // time, so r[1] lower-bounds required work after completion.
    int r[2][N]{};
    Bits before[2][N]{};
    Bits dirty=0;
    int score=0;

    // Keep the transitive closure of each row in both directions.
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
    bool scan(int m,int z){
        int b=m*J;
        const auto R=r[z]+b, Q=r[1-z]+b, P=p+b;
        const auto A=before[z]+b, B=before[1-z]+b;
        if(width==0&&(restricted&bit(m))){
            int prev=chain[b+(z?J-1:0)];
            for(int i=1;i<J;i++){
                int x=chain[b+(z?J-1-i:i)];
                if(!push(z,x,r[z][prev]+p[prev]))return false;
                prev=x;
            }
            return true;
        }
        // Two dummy columns let the compiler vectorize these scans.
        // Even release + all row work is below 3600 on the pinned data.
        constexpr int V=32;
        using Short=int16_t;
        int rel[J],ddl[J],comp[J],due[J];
        Short bound[V]{};
        Bits prior[V]{};
        auto orderPair=[&](int i,int j){return z?impose(b+j,b+i):impose(b+i,b+j);};
        for(int i=0;i<J;i++){
            rel[i]=ddl[i]=i;
            comp[i]=R[i]+P[i];
            due[i]=H-Q[i];
        }
        sort(rel,rel+J,[&](int i,int j){return R[i]<R[j];});
        sort(ddl,ddl+J,[&](int i,int j){return due[i]<due[j];});
        // Completion and deadline test, valid also when time is reversed.
        if(!z)for(int i=0;i<J;i++){
            Bits unknown=all^(A[i]|B[i]|bit(i));
            int latest=due[i]-P[i];
            for(Bits t=unknown;t;t&=t-1){
                int j=first(t);
                if(comp[j]>latest&&!orderPair(i,j))return false;
            }
        }
        // Pack each known predecessor set by release. This is the earliest
        // completion even before considering any more machine constraints.
        for(int i=0;i<J;i++)prior[i]=A[i];
        for(int u:rel){
            Short v=R[u],w=P[u]; Bits mask=bit(u);
            for(int i=0;i<V;i++) bound[i]=(prior[i]&mask)?Short(max(bound[i],v)+w):bound[i];
        }
        // Compare cumulative work at each deadline with available time.
        // While releases advance keep the minimum slack over earlier cuts.
        Short slack[V]{},remain[V]{},D[V]{};Bits prefix[J];
        int work=0;Bits mask=0;
        for(int k=0;k<J;k++){
            int y=ddl[k];
            D[k]=due[y]; slack[k]=H;work+=P[y];remain[k]=work;
            mask|=bit(y);prefix[k]=mask;
        }
        // Equal deadlines all refer to their complete group.
        for(int k=J-2;k>=0;k--)if(D[k]==D[k+1]){
            remain[k]=remain[k+1]; prefix[k]=prefix[k+1];
        }
        for(int i=J;i<V;i++)D[i]=10000,slack[i]=10000;
        for(int x:rel){
            Short tight=-1, minslack=H;
            Short d=due[x],w=P[x],a=R[x];
            for(Short k=0;k<V;k++){
                Short left=D[k]-a-remain[k];
                slack[k]=min(slack[k],left);
                tight=max(tight,Short((slack[k]<w&&d>D[k])?k:-1));
                remain[k]-=d<=D[k]?w:0;
                minslack=min(minslack,Short(d<=D[k]?left:H));
            }
            if(minslack<0)return false;
            if(tight>=0) for(Bits t=prefix[tight]&~A[x];t;t&=t-1)
                if(!orderPair(first(t),x))return false;
        }
        // At an asserted start, all operations whose earliest completion
        // exceeds that start have to come later. If they do not fit, wait
        // for at least one. Repeat to a fixed point with the other rules.
        Short t[V]{},sum[V]{},escape[V]{};
        for(int x=0;x<J;x++){
            t[x]=bound[x]=max(Short(R[x]),bound[x]);
            sum[x]=t[x]+P[x];escape[x]=H+1;
        }
        for(int y:ddl){
            Short finish=comp[y],d=due[y],w=P[y];
            for(Short x=0;x<V;x++){
                bool take=bool((Short(y)!=x)&(finish>t[x]));
                sum[x]+=take?w:0;
                escape[x]=min(escape[x],Short(take?finish:H+1));
                bound[x]=max(bound[x],Short((take&(sum[x]>d))?escape[x]:0));
            }
        }
        for(int x=0;x<J;x++)if(bound[x]>R[x]&&!push(z,b+x,bound[x]))return false;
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
    bool initialize(){
        dirty=bit(M)-1;
        for(int i=0;i<N;i++){
            for(int z:{0,1}) if(nextOp[z][i]!=-1&&!push(z,nextOp[z][i],p[i]))return false;
            if(restricted&bit(i/J)){
                int b=i/J*J;
                for(int j=b;j<b+J;j++){
                    int gap=rankOf[j]-rankOf[i];
                    if(gap<=0||gap<=width)continue;
                    if(width==-1&&gap==1&&(flexible[i/J]&bit(rankOf[i])))continue;
                    if(!impose(i,j))return false;
                }
            }
        }
        return true;
    }
};
using LL=long long;
int maxcalls, nodes;

// Only priority changes between requests. None of the rules fixes an order.
struct Rule {
    bool sum=false, paths=false, reuse=false, task=false;
    bool early=false, compatible=false, larger=false, reverse=false;
    bool archive=false, strong=false;
    void parse(string name){
        *this={};
        istringstream in(name);
        string option;
        if(!getline(in,option,'+')||(option!="sum"&&option!="product"))
            throw runtime_error("missing score");
        sum=option=="sum";
        while(getline(in,option,'+')){
            if(option=="paths")paths=true;
            else if(option=="larger")larger=true;
            else if(option=="reverse")reverse=true;
            else if(option=="reuse")reuse=true;
            else if(option=="task")task=true;
            else if(option=="early")early=true;
            else if(option=="compatible")compatible=true;
            else if(option=="archive")archive=true;
            else if(option=="strong")strong=true;
            else throw runtime_error("unknown score option");
        }
    }
} rule;
struct Ranked {
    LL score;
    int x,y;
    bool operator<(const Ranked& o)const {
        return score!=o.score ? score>o.score : (x!=o.x ? x<o.x : y<o.y);
    }
};
int activity[N][J];

// Archive counts only guide the choice of cuts. No archived leaf enters
// the proof of a new case.
int prior[N][J]{},heat[N]{};
void catalog(const char* path){
    ifstream input(path);
    if(!input){fprintf(stderr,"missing archive\n");exit(2);}
    string line;
    while(getline(input,line)){
        istringstream in(line);string token;
        Bits seen[N]{};
        for(int i=0;i<4;i++)if(!(in>>token))throw runtime_error("incomplete archive header");

        while(in>>token)if(token!="."){
            int x,y;
            if(sscanf(token.c_str(),"%d,%d",&x,&y)!=2||x<0||x>=N||y<0||y>=N||x/J!=y/J)exit(2);
            if(x>y)swap(x,y);
            if(!(seen[x]&bit(y%J))){
                prior[x][y%J]++;
            }
            seen[x]|=bit(y%J);
        }
    }
}
// Priority of x before y. Delay the start of y and the reverse start of x,
// using the slack that the delay would consume in each job direction.
struct Ranker {
    int jscore[2][N];
    const State& s;
    const int* R;
    const int* Q;
    // Optional delay weights including the strongest successor on the row.
    int influence(int z,int x){
        auto& sc=jscore[z][x];
        if(sc)return sc;
        auto rel=s.r[z];
        int end=rel[x]+p[x],b=x/J*J,job=0,machine=0;
        int u=nextOp[z][x];
        if(u>=0&&rel[u]<end+100)job=(100+end-rel[u])*influence(z,u)/100;
        for(Bits t=s.before[1-z][x];t;t&=t-1){
            int y=b+first(t);
            if(rel[y]<end+100)machine=max(machine,(100+end-rel[y])*influence(z,y)/100);
        }
        return sc=min(6000,100+max(job,machine)+min(job,machine)*2/3);
    }
    Ranker(const State& s):s(s),R(s.r[0]),Q(s.r[1]){
        if(rule.paths){
            for(int d=0;d<2;d++)fill(jscore[d],jscore[d]+N,0);
            for(int d=0;d<2;d++)for(int x=0;x<N;x++)influence(d,x);
            return;
        }
        for(int d=0;d<2;d++){
            const int* rel=s.r[d];
            for(int x=0;x<N;x++){
                int t=rel[x],sc=0,y=x;
                while(y>=0&&t+100>rel[y]){
                    int delta=t+100-rel[y];
                    sc+=delta;
                    t+=p[y]; y=nextOp[d][y];
                }
                jscore[d][x]=sc;
            }
        }
    }
    int gain(int x,int y) const {
        int u=max(0,R[x]+p[x]-R[y]),v=max(0,Q[y]+p[y]-Q[x]);
        return (u*jscore[0][y]+v*jscore[1][x])/100;
    }
    LL score(int x,int y) const{
        int a=H-(R[x]+p[x]+p[y]+Q[y]), b=H-(R[y]+p[y]+p[x]+Q[x]);
        int l=gain(x,y),r=gain(y,x);
        LL value=LL(l+15)*(r+15);
        if(rule.sum)value=value*100000/(100+a+b);
        else value=value*1000000/(50+min(a,b))/(50+max(a,b));
        if(rule.reuse)value=value*(100+activity[x][y%J])/100;
        if(rule.early)value=value*(400+2*H-inc[x]-inc[y])/2000;
        int count=prior[x][y%J];
        if(rule.archive)value=value*(10+count)/10;
        if(rule.strong)value=value*(1+count);
        if(rule.task)value=value*(100+heat[x]+heat[y])/100;
        if(rule.compatible){
            int e=inc[x]<inc[y]?l:r, f=inc[x]<inc[y]?r:l;
            value=value*(100+min(e,1000))/(100+min(f,1000));
        }
        return value;
    }
    vector<Ranked> candidates(int k) const{
        vector<Ranked> opts;opts.reserve(3600);
        for(int x=0;x<N;x++){
            Bits other=all&~(s.before[0][x]|s.before[1][x]|(bit(x%J+1)-1));
            for(Bits t=other;t;t&=t-1){
                int y=x/J*J+first(t);
                opts.push_back({score(x,y),x,y});
            }
        }
        k=min(k,int(opts.size()));
        partial_sort(opts.begin(),opts.begin()+k,opts.end());
        opts.resize(k);return opts;
    }
};

// A search can close, reach its request limit, or leave a possible schedule.
// Only the first outcome is allowed to emit a certificate.
enum Result { closed, limit, candidate };

Result solve(const State& s,int depth=0){
    if(calls>=maxcalls||depth>=400)return limit;
    Ranker rank(s);
    auto opts=rank.candidates(beam);
    if(opts.empty()){
        fprintf(stderr,"candidate");
        for(int v:jobOrder)fprintf(stderr," %d",s.r[0][v]);
        fprintf(stderr,"\n");
        return candidate;
    }
    nodes++;
    LL best=-1;
    auto L=make_unique<State>(),R=make_unique<State>();
    auto l=make_unique<State>(),r=make_unique<State>();
    int X=-1,Y=-1;
    bool a=false,b=false;
    for(auto pair:opts){
        int x=pair.x,y=pair.y;
        if(inc[x]>inc[y])swap(x,y);
        *l=s; *r=s;
        bool p1=l->impose(x,y)&&l->propagate();
        bool p2=r->impose(y,x)&&r->propagate();
        if(!p1&&!p2){
            if(rule.task){
                heat[x]=min(1000,heat[x]+300);
                heat[y]=min(1000,heat[y]+300);
            }
            trace.insert(trace.end(),{{x,y},{-1,-1},{-1,-1}});
            return closed;
        }
        int g1=p1?l->score-s.score:50000,g2=p2?r->score-s.score:50000;
        LL product=LL(g1+20)*(g2+20);
        if(product>best){
            best=product; X=x; Y=y; swap(L,l); swap(R,r); a=p1; b=p2;
        }
        if(product>=90000000&&(!p1||!p2))break;
    }
    // Visiting either child first is exhaustive. A complete child can be
    // retained as part of a longer proof under the same assumptions.
    if(a&&b&&((rule.larger&&L->score<R->score)||rule.reverse)){
        swap(X,Y);
        swap(L,R);
    }
    if(rule.reuse){
        int& gain=activity[min(X,Y)][max(X,Y)%J];
        gain=min(600,gain+int(min(150LL,best/1000000))+20);
    }
    if(rule.task){
        int boost=(!a||!b)?40:10;
        heat[X]=min(1000,heat[X]+boost);
        heat[Y]=min(1000,heat[Y]+boost);
        if((nodes&31)==0)for(int& g:heat)g=g*4/5;
    }
    trace.push_back({X,Y});
    if(!a)trace.push_back({-1,-1});
    else if(auto result=solve(*L,depth+1);result!=closed)return result;
    if(!b){trace.push_back({-1,-1});return closed;}
    return solve(*R,depth+1);
}

// Can a completed subtree already close the current parent without its
// incoming decision? Replay under the weaker assumptions, dropping entailed
// tests. Inconclusive attempts are discarded.
int avoid(int id){
    int need=1;
    while(need){need+=trace[id].x<0?-1:1;id++;}
    return id;
}
bool lift(const State& s,int& id,int end,vector<Cut>& out,int budget){
    if(id>=end || trace[id].x<0 || calls>=budget)return false;
    auto [x,y]=trace[id++];
    if(s.before[0][y]&bit(x%J)){
        if(!lift(s,id,end,out,budget)) return false;
        id=avoid(id);
        return true;
    }
    if(s.before[0][x]&bit(y%J)){
        id=avoid(id);
        return lift(s,id,end,out,budget);
    }
    out.push_back({x,y});
    auto t=make_unique<State>();
    for(int i=0;i<2;i++){
        *t=s;
        if(!t->impose(x,y)||!t->propagate()){
            id=avoid(id);
            out.push_back({-1,-1});
        }else if(!lift(*t,id,end,out,budget))return false;
        swap(x,y);
    }
    return true;
}

// When the same orientation repeatedly fails below the current node,
// try it again at the node. It can be moved up only on a fresh failure.
constexpr int trial=16;
vector<Cut> rolled;
vector<int> after;
int size_tree(int n){
    return after[n]=trace[n].x<0?n+1:size_tree(size_tree(n+1));
}
Cut common(const State& s,int n){
    if(after[n]-n<23)return {-1,-1};
    map<int,int> freq;
    for(int i=n+1;i<after[n];i++){
        auto [x,y]=trace[i];
        if(x<0||(x==trace[n].x&&y==trace[n].y))continue;
        if((s.before[0][x]|s.before[1][x])&bit(y%J))continue;
        if(trace[i+1].x<0)freq[x*N+y]++;
        if(trace[after[i+1]].x<0)freq[y*N+x]++;
    }
    vector<pair<int,int>> scores;
    for(auto [v,f]:freq)if(f>=2)scores.push_back({-f,v});
    sort(scores.begin(),scores.end());
    auto t=make_unique<State>();
    for(int j=0;j<min(4,(int)scores.size());j++){
        int x=scores[j].second/N,y=scores[j].second%N;

        *t=s;
        if(!t->impose(x,y)||!t->propagate())return {x,y};
    }
    return {-1,-1};
}

void shrink(const State& s,int n){
    if(trace[n].x<0)throw runtime_error("unsupported terminal");
    int left=n+1,right=after[left];
    auto [x,y]=trace[n];
    if(s.before[0][y]&bit(x%J)){shrink(s,left);return;}
    if(s.before[0][x]&bit(y%J)){shrink(s,right);return;}
    auto alternative=common(s,n);
    if(alternative.x>=0){
        rolled.push_back(alternative);
        rolled.push_back({-1,-1});
        auto t=make_unique<State>(s);
        if(!t->impose(alternative.y,alternative.x)||!t->propagate())rolled.push_back({-1,-1});
        else shrink(*t,n);
        return;
    }
    for(int child:{left,right}) if(trace[child].x>=0){
        vector<Cut> tmp;
        int id=child;
        if(lift(s,id,trace.size(),tmp,calls+trial)){
            rolled.insert(rolled.end(),tmp.begin(),tmp.end());
            return;
        }
    }
    auto t=make_unique<State>();
    rolled.push_back({x,y});

    for(int child:{left,right}){
        *t=s;
        if(!t->impose(x,y)||!t->propagate())rolled.push_back({-1,-1});
        else shrink(*t,child);
        swap(x,y);
    }
}
void compact(const State& root){
    if(trace.size()<=1)return;
    rolled.clear();
    after.assign(trace.size(),0);
    if(size_tree(0)!=int(trace.size()))throw runtime_error("bad search tree");
    shrink(root,0);
    if(rolled.size()<trace.size())trace.swap(rolled);
}

// Specialized continuation for a case with strongly asymmetric subtrees.
// A closed child is retained. Its sibling is the only remaining case at
// that split. An incomplete search never justifies a contradiction.
using Tree=vector<Cut>;

int childEnd(const Tree& t,int n){
    int pending=1;
    while(pending && n<int(t.size()))pending+=t[n++].x<0?-1:1;
    return pending?-1:n;
}

void resetScores(){
    nodes=0;
    fill(heat,heat+N,0);
    for(auto& row:activity)fill(row,row+J,0);
}

bool consumePrefix(State& s,Tree& history){
    int n=0;
    while(n<int(trace.size())&&trace[n].x>=0){
        auto [x,y]=trace[n];
        int right=childEnd(trace,n+1);
        if(right<0){
            // The left side is not finished. The right side might already
            // be impossible by propagation, so check before continuing.
            State test=s;
            if(test.impose(y,x)&&test.propagate())break;
            history.push_back({y,x});
            history.push_back({-1,-1});
            swap(x,y);
            n++;
        }else{
            history.insert(history.end(),trace.begin()+n,trace.begin()+right);
            n=right;
        }
        if(!s.impose(y,x)||!s.propagate()){
            history.push_back({-1,-1});
            return true;
        }
    }
    return false;
}

bool follow(const State& root,const char* path){
    ifstream commands(path);
    if(!commands)throw runtime_error("missing continuation");
    State s=root;
    Tree history;
    int spent=calls;
    string action;
    bool complete=false;
    while(commands>>action){
        if(complete)throw runtime_error("surplus continuation");
        trace.clear();calls=0;resetScores();
        if(action=="direct"||action=="close"){
            int x,y;
            if(!(commands>>x>>y)||x<0||x>=N||y<0||y>=N||x/J!=y/J||x==y)
                throw runtime_error("bad continuation split");
            State left=s;
            bool live=left.impose(x,y)&&left.propagate();
            if(!s.impose(y,x)||!s.propagate())
                throw runtime_error("continuation after an impossible sibling");
            if(action=="direct"){
                if(live)throw runtime_error("unsound direct step");
                trace.push_back({-1,-1});
            }else{
                string score;int splits;
                if(!(commands>>score>>beam>>maxcalls>>splits)||!live)
                    throw runtime_error("bad subtree request");
                rule.parse(score);
                if(solve(left)!=closed||int(trace.size())!=2*splits+1)
                    throw runtime_error("missing subtree");
            }
            history.push_back({x,y});
            history.insert(history.end(),trace.begin(),trace.end());
        }else if(action=="peel"||action=="finish"){
            string score;int length;
            if(!(commands>>score>>beam>>maxcalls>>length))
                throw runtime_error("bad search request");
            int previous=int(history.size());
            rule.parse(score);
            auto result=solve(s);
            if(result==closed){
                history.insert(history.end(),trace.begin(),trace.end());
                complete=true;
            }else if(result==limit)complete=consumePrefix(s,history);
            else throw runtime_error("candidate instead of refutation");
            if(int(history.size())-previous!=length||complete!=(action=="finish"))
                throw runtime_error("different continuation");
        }else throw runtime_error("unknown continuation");
        spent+=calls;
    }
    calls=spent;
    trace.swap(history);
    return complete;
}

int main(int argc,char**argv){
    if(argc<3||argc>4||(argc==4&&string(argv[3])!="--raw")){
        fprintf(stderr,"usage: generate ARCHIVE CONTINUATION [--raw]\n");
        return 2;
    }
    catalog(argv[1]);
    for(int i=0;i<N;i++){
        int m,d,t;
        if(scanf("%d%d%d",&m,&d,&t)!=3 || m<0 || m>=M || d<1 || d>99)return 2;
        int x=m*J+i/M;
        p[x]=d;
        inc[x]=t;
        jobOrder[i]=x;
        nextOp[0][x]=-1;
        nextOp[1][x]=i%M?jobOrder[i-1]:-1;
        if(i%M)nextOp[0][jobOrder[i-1]]=x;
    }
    for(int x=0;x<N;x++)for(int y=x/J*J;y<x/J*J+J;y++)
        if(inc[y]<inc[x])rankOf[x]++;
    for(int x=0;x<N;x++)chain[x/J*J+rankOf[x]]=x;
    for(int& f:flexible)if(scanf("%d",&f)!=1)return 2;
    long long search=0,cleanup=0,raw=0,retained=0;
    int roots=0;
    char label[160];
    while(scanf("%d%d%d%159s%d",&width,&restricted,&beam,label,&maxcalls)==5){
        if(width < -1 || width>1 || restricted<=0 || restricted>=(1<<M) ||
           beam<1 || beam>1000 || (string(label)=="segments" ? maxcalls!=0 : maxcalls<1))return 2;
        const bool segments=string(label)=="segments";
        if(!segments)rule.parse(label);
        calls=nodes=0;
        trace.clear();
        fill(heat,heat+N,0);
        for(auto& row:activity)fill(row,row+J,0);
        State s;
        const int declared=beam;
        if(!s.initialize()||!s.propagate())trace.push_back({-1,-1});
        else if(segments ? !follow(s,argv[2]) : solve(s)!=closed){
            fprintf(stderr,"Incomplete root %d. No proof emitted for this request.\n",restricted);
            return 1;
        }
        int spent=calls;
        search+=spent;
        raw+=trace.size()/2;
        if(argc==3){
            compact(s);
            if(trace.size()/2>=1000)compact(s);
            if(trace.size()/2>=5000)compact(s);
        }
        cleanup+=calls-spent;
        retained+=trace.size()/2;
        roots++;
        printf("%d %d %d 15",width,restricted,declared);
        for(auto [x,y]:trace){if(x<0)printf(" .");else printf(" %d,%d",x,y);}
        printf("\n");fflush(stdout);
    }
    fprintf(stderr,"Rebuilt %d roots in %lld search and %lld simplification calls. "
                   "Splits before %lld, after %lld.\n",roots,search,cleanup,raw,retained);
    return roots>0&&feof(stdin)?0:2;
}
