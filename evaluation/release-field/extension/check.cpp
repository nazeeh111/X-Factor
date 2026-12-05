// Check a finite binary refutation for a job shop under a makespan horizon.
// Input provides only splits. This checker independently derives every contradiction.
#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int N=450, M=15;
using Row=bitset<N>;
using Graph=array<vector<int>,N>;
using Clock=array<int,N>;
int h, releaseMask, machine[N], duration[N], witness[N];
array<vector<int>,M> machines;
long long closed=0, splitCount=0, checkedControl=0;

void require(bool condition, const string& msg){if(!condition)throw runtime_error(msg);}
struct Reach {array<Row,N> before,after;};

// Insert an operation into a machine list ordered by its (current) release.
// Topological order ensures all releases of its ancestors are final in this sweep.
Clock sweep(const Graph& edges,const array<Row,N>& ancestors,vector<int> order){
    Clock lower{};
    array<vector<int>,M> seen;
    for(int v:order){
        for(int m=0;m<M;++m) if(releaseMask&(1<<m)){
            int finish=0;
            for(int u:seen[m]) if(ancestors[v].test(u))
                finish=max(finish,lower[u])+duration[u];
            lower[v]=max(lower[v],finish);
        }
        auto& row=seen[machine[v]];
        row.insert(lower_bound(row.begin(),row.end(),v,[&](int a,int b){return lower[a]<lower[b];}),v);
        for(int next:edges[v])lower[next]=max(lower[next],lower[v]+duration[v]);
    }
    return lower;
}

// Inspect every interval [a,D] with endpoints in a release/deadline set.
// The base set S contains all machine operations due by D. If S cannot fit,
// the node is impossible. If S plus x cannot fit by D, x must follow all S.
bool intervals(const vector<int>& row,const Clock& r,const Clock& q,bool reverse,
               const Reach& reach,array<Row,N>& extra){
    vector<int> byRelease=row,dates;
    sort(byRelease.begin(),byRelease.end(),[&](int i,int j){return r[i]<r[j];});
    for(int i:row)dates.push_back(h-q[i]);
    sort(dates.begin(),dates.end());
    dates.erase(unique(dates.begin(),dates.end()),dates.end());
    for(int d:dates){
        Row base;
        int work=0;
        for(int i:row)if(h-q[i]<=d){base.set(i);work+=duration[i];}
        int envelope=0;
        for(size_t pos=0;pos<byRelease.size();){
            int a=r[byRelease[pos]];
            if(work>0 && a+work>d)return false;
            envelope=max(envelope,a+work);
            size_t end=pos;
            while(end<byRelease.size()&&r[byRelease[end]]==a)++end;
            for(size_t z=pos;z<end;++z){
                int x=byRelease[z];
                if(!base.test(x)&&envelope+duration[x]>d){
                    if(reverse){
                        if((base&reach.before[x]).any())return false;
                        extra[x]|=base&~reach.after[x];
                    }else{
                        if((base&reach.after[x]).any())return false;
                        for(int y:row)if(base.test(y)&&!reach.before[x].test(y))extra[y].set(x);
                    }
                }
            }
            for(size_t z=pos;z<end;++z){int x=byRelease[z];if(base.test(x))work-=duration[x];}
            pos=end;
        }
    }
    return true;
}

bool propagate(Graph& g){
    for(;;){
        Graph rev;
        array<int,N> degree{};
        for(int i=0;i<N;++i)for(int j:g[i]){rev[j].push_back(i);++degree[j];}
        vector<int> topo;
        for(int i=0;i<N;++i)if(!degree[i])topo.push_back(i);
        Reach reach{};
        for(size_t k=0;k<topo.size();++k){
            int v=topo[k];
            for(int u:g[v]){
                reach.before[u]|=reach.before[v];reach.before[u].set(v);
                if(!--degree[u])topo.push_back(u);
            }
        }
        if(topo.size()!=N)return false;
        vector<int> backward(topo.rbegin(),topo.rend());
        for(int v:backward)for(int u:g[v]){reach.after[v]|=reach.after[u];reach.after[v].set(u);}
        auto r=sweep(g,reach.before,topo),q=sweep(rev,reach.after,backward);
        for(int v:topo){
            if(h==1783)require(r[v]<=witness[v] && q[v]<=h-witness[v]-duration[v],"bound contradicts known witness");
            if(r[v]+duration[v]+q[v]>h)return false;
        }
        array<Row,N> extra{};
        for(int m=0;m<M;++m)if(releaseMask&(1<<m)){
            const auto& row=machines[m];
            for(int i:row)for(int j:row)if(i!=j&&!reach.before[i].test(j)&&r[i]+duration[i]+duration[j]+q[j]>h){
                if(reach.after[i].test(j))return false;
                extra[j].set(i);
            }
            if(!intervals(row,r,q,false,reach,extra)||!intervals(row,q,r,true,reach,extra))return false;
        }
        bool changed=false;
        for(int i=0;i<N;++i)if(extra[i].any())for(int j:machines[machine[i]])if(extra[i].test(j)){
            if(h==1783)require(witness[i]+duration[i]<=witness[j],"required order contradicts known witness");
            g[i].push_back(j); changed=true;
        }
        if(!changed)return true;
    }
}

struct Node {int i=-1,j=-1,left=-1,right=-1;};
vector<Node> tree;
int parse(int& remaining){
    require(remaining-->0,"truncated proof tree");
    string token;require(bool(cin>>token),"missing proof node");
    int pos=tree.size();tree.push_back({});
    if(token=="L")return pos;
    size_t comma=token.find(',');
    require(comma!=string::npos,"invalid split");
    int i=stoi(token.substr(0,comma)),j=stoi(token.substr(comma+1));
    require(i>=0&&j>=0&&i<N&&j<N&&i!=j&&machine[i]==machine[j]&&(releaseMask&(1<<machine[i])),"invalid disjunction");
    tree[pos].i=i;tree[pos].j=j;
    int left=parse(remaining),right=parse(remaining);
    tree[pos].left=left;tree[pos].right=right;return pos;
}
void check(int node,Graph graph){
    const auto& n=tree[node];
    bool consistent=propagate(graph);
    if(h==1782 && !consistent){++closed;return;}
    if(h==1783)require(consistent,"control excluded");
    if(n.i<0){
        if(h==1782)throw runtime_error("unproved leaf, release mask "+to_string(releaseMask));
        ++checkedControl;return;
    }
    ++splitCount;
    if(h==1782 || witness[n.i]<witness[n.j]){
        graph[n.i].push_back(n.j);check(n.left,graph);graph[n.i].pop_back();
    }
    if(h==1782 || witness[n.j]<witness[n.i]){
        graph[n.j].push_back(n.i);check(n.right,graph);
    }
}
int main(int argc,char**argv){
    try{
        require(argc==2,"horizon required");h=stoi(argv[1]);require(h==1782||h==1783,"unsupported horizon");
        for(int i=0;i<N;++i){require(bool(cin>>machine[i]>>duration[i]>>witness[i]),"truncated instance");machines.at(machine[i]).push_back(i);}
        for(auto& r:machines)sort(r.begin(),r.end(),[](int i,int j){return witness[i]<witness[j];});
        int size,count=0;
        while(cin>>releaseMask>>size){
            Graph g;
            for(int i=1;i<N;++i)if(i%M)g[i-1].push_back(i);
            for(int m=0;m<M;++m)if(!(releaseMask&(1<<m)))for(int i=1;i<30;++i)g[machines[m][i-1]].push_back(machines[m][i]);
            tree.clear();parse(size);require(size==0,"unused proof nodes");check(0,g);++count;
        }
        require(count==159,"expected 159 certificates");
        cout<<"H="<<h<<" cases="<<count<<" splits_visited="<<splitCount<<" contradiction_leaves="<<closed<<" incumbent_paths="<<checkedControl<<'\n';
    }catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
}
