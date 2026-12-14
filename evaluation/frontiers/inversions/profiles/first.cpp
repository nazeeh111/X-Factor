// A feasibility relaxation for the equality strata of the Ta32 inversion bound.
#include <algorithm>
#include <array>
#include <iostream>
#include <cstdlib>
#include <string>
#include <vector>
#include <unordered_map>
#include <ctime>
using namespace std;
constexpr int J=30,M=15,N=J*M,inf=99999;
constexpr unsigned full=(1u<<J)-1;
constexpr int horizon=1783;
static_assert(sizeof(unsigned)==4);
struct Data {
    int p[N],starts[N],m[N];
    array<int,J> ops[M]{};
    void read(){
        int count[M]{};
        for(int i=0;i<N;i++){
            if(!(cin>>m[i]>>p[i]>>starts[i])||m[i]<0||m[i]>=M||count[m[i]]>=J||p[i]<=0||p[i]>horizon||starts[i]<0||starts[i]>horizon)exit(2);
            ops[m[i]][count[m[i]]++]=i;
        }
        string extra;
        if(cin>>extra)exit(2);
        for(auto& ord:ops)sort(ord.begin(),ord.end(),[this](int x,int y){return starts[x]<starts[y];});
    }
} data_set;


constexpr int K=12;
int maxcost, budget;
const int demand[K+1]={15,14,8,3,1};
struct Arc { unsigned child; int job; };
struct Node {
    unsigned mask;
    int cost;
    unsigned first=0;
    int accepts=0;
};
struct Graph {
    vector<Node> nodes;
    vector<Arc> arcs;
    unsigned end;
    vector<int> e,l;
    void build(int cap){
        nodes={{0,0}};
        unordered_map<unsigned long long,unsigned> seen;
        for(unsigned i=0;i<nodes.size()&&nodes[i].mask!=full;++i){
            nodes[i].first=arcs.size();
            unsigned s=nodes[i].mask,left=full^s;
            int cost=nodes[i].cost;
            for(;left && cost<=cap;left&=left-1,++cost){
                int j=__builtin_ctz(left);
                unsigned next=s|(1u<<j);
                auto key=(static_cast<unsigned long long>(cost)<<J)|next;
                auto item=seen.emplace(key,nodes.size());
                if(item.second)nodes.push_back({next,cost});
                arcs.push_back({item.first->second,j});
            }
        }
        end=nodes.size();
        while(end&&nodes[end-1].mask==full)--end;
        for(unsigned i=end;i<nodes.size();i++){
            nodes[i].accepts=1<<nodes[i].cost;
            nodes[i].first=arcs.size();
        }
        for(unsigned i=end;i-->0;){
            for(unsigned t=nodes[i].first;t<nodes[i+1].first;++t)
                nodes[i].accepts|=nodes[arcs[t].child].accepts;
        }
        e.resize(nodes.size()); l.resize(nodes.size());
    }
};
Graph graph[K+1];
long long branches,contradictions,lookups;

constexpr int order[]={9,4,1,6,3,10,0,7,8,11,2,14,12,13,5};
struct Record{
    int label=0;
    unsigned short release[J],deadline[J],a[J],z[J],accepts;
} memo[65536];
long long reused=0;
constexpr int h=1782;
bool time_splits=true;
struct Relaxation {
    int l[N]{},u[N]{};
    int mask[M];
    bool dirty[M];
    int H=h;
    Relaxation(){
        fill(u,u+N,H);fill(mask,mask+M,(1<<(maxcost+1))-1);fill(dirty,dirty+M,true);
    }
    bool narrow(int m,int choices){
        if(!(mask[m]&choices))return false;
        if(mask[m]&~choices){mask[m]&=choices;dirty[m]=true;}
        return true;
    }
    bool capacity(){
        // A total inversion budget and nested quotas. Each machine contributes
        // one unit per level up to its cost. Use separate safe lower bounds.
        int required[K+1]{},possible[K+1]{};
        for(int x:mask){
            for(int k=1;(1<<k)<=x;++k){
                possible[k]++;
                if((x&((1<<k)-1))==0)required[k]++;
            }
        }
        int low=0, slack[K+1]{};
        for(int k=1;k<=maxcost;k++){
            if(possible[k]<demand[k])return false;
            low+=max(demand[k],required[k]);
            slack[k]=required[k]>=demand[k];
        }
        if(low>budget)return false;
        for(int m=0;m<M;m++){
            int a=__builtin_ctz(mask[m]),b=31-__builtin_clz(mask[m]);
            if(a==b)continue;
            int force=a,value=low;
            for(int k=a+1;k<=b;k++){
                if(possible[k]==demand[k])force=k;
                value+=slack[k];
                if(value>budget){
                    if(!narrow(m,(1<<k)-1))return false;
                    break;
                }
            }
            if(!narrow(m,~((1<<force)-1)))return false;
        }
        return true;
    }
    bool machine(int m){
        ++lookups;
        auto& g=graph[31-__builtin_clz(mask[m])];
        auto& e=g.e;auto& latest=g.l;
        const auto& row=data_set.ops[m];
        int a[J],z[J],R[J],U[J],D[J];
        for(int j=0;j<J;j++){
            a[j]=inf;z[j]=-1;
            int i=row[j];R[j]=l[i];U[j]=u[i];D[j]=data_set.p[i];
            if(R[j]+D[j]>U[j])return false;
        }
        int label=(m<<(K+1))|mask[m];
        unsigned h=label*8297u;
        for(int j=0;j<J;j++)h=(h^((R[j]<<12)+U[j]))*16777619u;
        auto& rec=memo[(h^(h>>16))&65535u];
        if(label==rec.label&&equal(R,R+J,rec.release)&&equal(U,U+J,rec.deadline)){
            ++reused;
            if(!rec.accepts)return false;
            mask[m]=rec.accepts;
            for(int j=0;j<J;j++){
                l[row[j]]=rec.a[j];u[row[j]]=rec.z[j];
            }
            return true;
        }
        rec.label=label;rec.accepts=0;
        copy(R,R+J,rec.release);copy(U,U+J,rec.deadline);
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
        copy(a,a+J,rec.a);copy(z,z+J,rec.z);rec.accepts=good;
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

int limit=30;
long long resolved=0;
bool solve(Relaxation s){
    if(!(branches++%32) && double(clock())/CLOCKS_PER_SEC>limit){
        cout<<"limit cpu reached branches="<<branches<<" conflicts="<<contradictions<<endl;
        exit(3);
    }
    if(!s.propagate()){++contradictions;return true;}
    int c=-1, cut=0;
    constexpr int priority[K]={1,4,3,2,5,6,7,8,9,10,11,12};
    for(int k:priority){
        cut=(1<<k)-1;
        for(int i:order)if((s.mask[i]&cut)&&(s.mask[i]&~cut)){c=i;break;}
        if(c!=-1)break;
    }
    if(c==-1){
        // The earliest assignment already meets all job and horizon constraints.
        // Split overlapping starts by the two necessary orderings.
        int a=-1,b=-1,tight=100000000;
        for(auto& row:data_set.ops)for(int i:row)for(int j:row)if(i<j){
            int p=data_set.p[i],q=data_set.p[j];
            if(s.l[i]+p<=s.l[j]||s.l[j]+q<=s.l[i])continue;
            int gap=min(s.u[i]-s.l[j],s.u[j]-s.l[i])-p-q;
            if(gap<tight){tight=gap;a=i;b=j;}
        }
        if(time_splits && a!=-1){
            ++resolved;
            auto after=[&](int x,int y){
                Relaxation child=s;
                child.l[x]=s.l[y]+data_set.p[y];
                child.u[y]=min(s.u[y],s.u[x]-data_set.p[x]);
                child.dirty[data_set.m[x]]=true;
                return solve(child);
            };
            return after(a,b)&&after(b,a);
        }
        cout<<"unresolved";
        for(int i=0;i<M;i++)cout<<' '<<__builtin_ctz(s.mask[i]);
        cout<<endl;
        return false;
    }
    Relaxation t=s;
    if(!s.narrow(c,cut)||!t.narrow(c,~cut))abort();
    return solve(s) && solve(t);
}
// The replay driver verifies this instance and witness before invoking the search.
int main(int argc,char**argv){
    if(argc!=4)return 2;
    auto integer=[](const string& s){
        if(s.empty()||s.size()>6||s.find_first_not_of("0123456789")!=string::npos)exit(2);
        return stoi(s);
    };
    budget=integer(argv[1]);
    limit=integer(argv[2]);
    if(budget<26||budget>33||limit<1)return 2;
    if(string(argv[3])=="profiles")time_splits=false;
    else if(string(argv[3])!="pairs")return 2;
    data_set.read();
    maxcost=4+budget-26;
    for(int k=0;k<=maxcost;k++)graph[k].build(k);
    bool closed=solve(Relaxation());
    cout<<"pair splits="<<resolved<<endl;
    cout<<"budget="<<budget<<" closed="<<closed<<" nodes="<<branches<<" leaves="<<contradictions
        <<" lookups="<<lookups<<" hits="<<reused<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    return closed?0:1;
}
