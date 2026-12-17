// A feasibility relaxation for the equality strata of the Ta32 inversion bound.
#include <algorithm>
#include <array>
#include <iostream>
#include <cstdlib>
#include <vector>
#include <unordered_map>

using namespace std;
constexpr int J=30,M=15,N=J*M,inf=99999;
constexpr unsigned full=(1u<<J)-1;
struct Data {
    int p[N],starts[N],m[N];
    array<int,J> ops[M]{};
    void read(){
        int count[M]{};
        for(int i=0;i<N;i++){
            if(!(cin>>m[i]>>p[i]>>starts[i])||m[i]<0||m[i]>=M||count[m[i]]>=J||p[i]<=0)exit(2);
            ops[m[i]][count[m[i]]++]=i;
        }
        for(auto& ord:ops)sort(ord.begin(),ord.end(),[this](int x,int y){return starts[x]<starts[y];});
    }
} data_set;


int quota[5];
struct Arc { unsigned child; int job; };
struct Node {
    unsigned mask;
    int cost, span;
    unsigned first=0;
    int accepts=0;
};
struct Graph {
    vector<Node> nodes;
    vector<Arc> arcs;
    unsigned end;
    vector<int> e,l;
    void build(int extra){
        // A transition charges all inversions with the dispatched job that
        // have not yet been paid. Only the first four span thresholds matter.
        nodes={{0,0,0}};
        unordered_map<unsigned long long,unsigned> seen;
        for(unsigned i=0;i<nodes.size()&&nodes[i].mask!=full;++i){
            nodes[i].first=arcs.size();
            unsigned s=nodes[i].mask,left=full^s;
            int start=__builtin_ctz(left), cost=nodes[i].cost;
            for(;left && cost<=4+extra;left&=left-1,++cost){
                int j=__builtin_ctz(left);
                int span=max(nodes[i].span,min(4,j-start));
                unsigned next=s|(1u<<j);
                auto key=((5ULL*cost+span)<<J)|next;
                auto item=seen.emplace(key,nodes.size());
                if(item.second)nodes.push_back({next,cost,span});
                arcs.push_back({item.first->second,j});
            }
        }
        end=nodes.size();
        while(end&&nodes[end-1].mask==full)--end;
        for(unsigned i=end;i<nodes.size();i++){
            int rank=nodes[i].cost-extra;
            if(rank>=0 && rank<=nodes[i].span)nodes[i].accepts=1<<rank;
            nodes[i].first=arcs.size();
        }
        for(unsigned i=end;i-->0;){
            for(unsigned t=nodes[i].first;t<nodes[i+1].first;++t)
                nodes[i].accepts|=nodes[arcs[t].child].accepts;
        }
        // Compact dead ends without identifying any two distinct states.
        unsigned keep=0,edges=0;
        vector<unsigned> idx(nodes.size(),~0u);
        for(unsigned i=0;i<nodes.size();++i){
            if(!nodes[i].accepts)continue;
            idx[i]=keep;
            unsigned a=nodes[i].first,b=i+1<nodes.size()?nodes[i+1].first:arcs.size();
            nodes[keep]=nodes[i];nodes[keep++].first=edges;
            for(unsigned t=a;t<b;++t)if(nodes[arcs[t].child].accepts)arcs[edges++]=arcs[t];
        }
        nodes.resize(keep);arcs.resize(edges);
        end=keep;while(end&&nodes[end-1].mask==full)--end;
        for(auto& edge:arcs)edge.child=idx[edge.child];
        e.resize(keep);l.resize(keep);
        cerr<<"slack "<<extra<<" nodes "<<keep<<" arcs "<<edges<<"\n";
    }
};
Graph graph[2];
long long branches,contradictions,lookups;

constexpr int order[]={9,4,1,6,3,10,0,7,8,11,2,14,12,13,5};
int priority[5]={0,4,3,1,2};
struct Relaxation {
    int l[N]{},u[N]{};
    int mask[M],extra[M]{};
    bool dirty[M];
    int H=1782;
    Relaxation(){
        fill(u,u+N,H);fill(mask,mask+M,31);fill(dirty,dirty+M,true);
    }
    bool narrow(int m,int choices){
        if(!(mask[m]&choices))return false;
        if(mask[m]&~choices){mask[m]&=choices;dirty[m]=true;}
        return true;
    }
    bool capacity(){
        for(int subset=1;subset<31;subset++){
            int demand=0,seats=0;
            for(int k=0;k<5;k++)if(subset>>k&1)seats+=quota[k];
            for(int seen:mask)demand+=((seen&~subset)==0);
            if(demand>seats)return false;
            if(demand==seats)
                for(int m=0;m<M;m++)if((mask[m]&~subset)&&!narrow(m,~subset))return false;
        }
        return true;
    }
    bool machine(int m){
        ++lookups;
        auto& g=graph[extra[m]];
        auto& e=g.e;auto& latest=g.l;
        const auto& row=data_set.ops[m];
        int a[J],z[J],R[J],U[J],D[J];
        for(int j=0;j<J;j++){
            a[j]=inf;z[j]=-1;
            int i=row[j];R[j]=l[i];U[j]=u[i];D[j]=data_set.p[i];
            if(R[j]+D[j]>U[j])return false;
        }
        fill(e.begin(),e.end(),inf);
        e[0]=0;
        for(unsigned i=0;i<g.end;++i)if(e[i]<=H&&(g.nodes[i].accepts&mask[m])){
            for(unsigned t=g.nodes[i].first;t<g.nodes[i+1].first;t++){
                auto [d,j]=g.arcs[t];
                int finish=max(e[i],R[j])+D[j];
                if(finish<=U[j])e[d]=min(e[d],finish);
            }
        }
        int good=0;
        for(unsigned i=g.end;i<g.nodes.size();++i){
            int usable= e[i]<=H ? g.nodes[i].accepts&mask[m] : 0;
            good|=usable;
            latest[i]=usable?H:-1;
        }
        if(!good)return false;
        mask[m]=good;
        for(unsigned i=g.end;i-->0;){
            latest[i]=-1;
            if(e[i]>H)continue;
            for(unsigned t=g.nodes[i].first;t<g.nodes[i+1].first;t++){
                auto [d,j]=g.arcs[t];
                int x=max(R[j],e[i]),y=min(U[j],latest[d]);
                if(y-x<D[j])continue;
                latest[i]=max(latest[i],y-D[j]);
                a[j]=min(a[j],x);
                z[j]=max(z[j],y);
            }
        }
        if(latest[0]<0)return false;
        for(int j=0;j<J;j++){
            if(a[j]+D[j]>z[j])return false;
            l[row[j]]=a[j];u[row[j]]=z[j];
        }
        return true;
    }
    bool propagate(){
        for(;;){
            if(!capacity())return false;
            for(int x=1;x<N;++x)if(x%M){
                int t=l[x-1]+data_set.p[x-1];
                if(t>l[x]){l[x]=t;dirty[data_set.m[x]]=true;}
            }
            for(int x=N-1;x>0;--x)if(x%M){
                int t=u[x]-data_set.p[x];
                if(t<u[x-1]){u[x-1]=t;dirty[data_set.m[x-1]]=true;}
            }
            bool any=false;
            for(int m=0;m<M;++m)if(dirty[m]){
                if(!machine(m))return false;
                dirty[m]=false;any=true;
            }
            if(!any)return true;
        }
    }
};

bool solve(Relaxation s){
    ++branches;
    if(!s.propagate()){++contradictions;return true;}
    for(int rank:priority){
        int m=-1, flex=10;
        for(int i:order){
            int n=__builtin_popcount(s.mask[i]);
            if((s.mask[i]>>rank&1)&&n>1&&n<flex){flex=n;m=i;}
        }
        if(m<0)continue;
        Relaxation yes=s;
        yes.narrow(m,1<<rank);s.narrow(m,~(1<<rank));
        return solve(yes) && solve(s);
    }
    cout<<"unresolved";
    for(int i=0;i<M;i++)cout<<' '<<__builtin_ctz(s.mask[i])<<'+'<<s.extra[i];
    cout<<endl;
    return false;
}

// Fixed-order control, followed by every possible placement of one excess inversion.
int main(){
    data_set.read();
    graph[0].build(0);
    graph[1].build(1);
    // Bucket zero, no surplus, leaves the posted order on every machine.
    fill(quota,quota+5,0);
    quota[0]=M;
    for(int h : {1782,1783}){
        Relaxation fixed;
        fixed.H=h;
        fill(fixed.u,fixed.u+N,h);
        fill(fixed.mask,fixed.mask+M,1);
        if(fixed.propagate() != (h==1783))return 2;
        if(h==1783)for(int i=0;i<N;i++){
            int t=data_set.starts[i];
            if(t<fixed.l[i]||t+data_set.p[i]>fixed.u[i])return 2;
        }
    }
    cout<<"Posted order rejected at 1782 and retained at 1783."<<endl;
    const int need[]={1,6,5,2,1};
    copy(need,need+5,quota);
    for(int m=-1;m<M;++m){
        Relaxation s;
        if(m>=0)s.extra[m]=1;
        branches=contradictions=lookups=0;
        if(!solve(s)||branches!=2*contradictions-1)return 1;
        cout<<"extra_machine="<<m<<" branches="<<branches<<" contradictions="<<contradictions
            <<" row_scans="<<lookups<<endl;
    }
}
