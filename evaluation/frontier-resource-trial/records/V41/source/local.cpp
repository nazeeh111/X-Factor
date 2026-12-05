#define main anneal_main
#include "solve.cpp"
#undef main
using Mask = uint64_t;
struct Arc {
    int from,to,rev;
    array<Mask,64> support{};
};
vector<Point> domains[64];
vector<int> incoming[64],outgoing[64];
vector<Arc> arcs;
int n,remainingNodes;
bool propagate(array<Mask,64>& state,vector<int> queue){
    size_t k=0;
    while(k<queue.size()){
        const Arc& a=arcs[queue[k++]];
        Mask old=state[a.from],keep=old;
        for(Mask m=old;m;m&=m-1){
            int v=__builtin_ctzll(m);
            if((a.support[v]&state[a.to])==0)keep&=~(Mask(1)<<v);
        }
        if(keep==old)continue;
        if(!keep)return false;
        state[a.from]=keep;
        for(int next:incoming[a.from])if(next!=a.rev)queue.push_back(next);
    }
    return true;
}
bool search(array<Mask,64>& state){
    if(--remainingNodes<0)return false;
    int i=-1, best=65,degree=-1;
    for(int j=0;j<n;++j){
        int s=__builtin_popcountll(state[j]),d=0;
        if(s<=1||s>best)continue;
        for(int a:outgoing[j])d+=__builtin_popcountll(state[arcs[a].to])>1;
        if(s<best||d>degree){i=j;best=s;degree=d;}
    }
    if(i<0)return true;
    vector<pair<int,int>> order;
    for(Mask m=state[i];m;m&=m-1){
        int v=__builtin_ctzll(m), penalty=0;
        for(int a:outgoing[i]){
            const Arc& edge=arcs[a];
            penalty+=__builtin_popcountll(state[edge.to]&~edge.support[v]);
        }
        order.emplace_back(4*penalty+rand32()%4,v);
    }
    sort(order.begin(),order.end());
    for(auto [penalty,v]:order){
        if(remainingNodes<0)break;
        auto branch=state;
        branch[i]=Mask(1)<<v;
        if(propagate(branch,incoming[i])&&search(branch)){state=branch;return true;}
    }
    return false;
}
int main(int argc,char**argv){
    auto in=nums("instance.json"),init=nums(argv[1]);
    int side=in[0];n=in[1];
    int rounds=atoi(argv[2]), target=atoi(argv[3]);
    vector<Point> best;
    for(int i=1;i<(int)init.size();i+=2)best.push_back({init[i],init[i+1]});
    int qb=quality(best);
    for(int r=0;r<rounds;++r){
        if(target<=qb)target=qb+1;
        while(true){bool ok=false;for(int a=0;a*a<=target;++a){int b=sqrt(target-a*a);if(a*a+b*b==target){ok=true;break;}}if(ok)break;++target;}
        int radius=r%6<4?3:4;
        arcs.clear();
        array<Mask,64> state{};
        for(int j=0;j<n;++j){
            domains[j].clear();incoming[j].clear();outgoing[j].clear();
            Point center=best[j];
            vector<Point> extra;
            for(int dx=-radius;dx<=radius;++dx)for(int dy=-radius;dy<=radius;++dy){
                Point p={center.x+dx,center.y+dy};
                if(p.x<0||p.y<0||p.x>=side||p.y>=side)continue;
                bool ok=true;
                for(int k=2;k<(int)in.size();k+=3) if(dist(p,{in[k],in[k+1]})<=in[k+2]*in[k+2])ok=false;
                if(!ok)continue;
                if(radius==4 && abs(dx)+abs(dy)>5 && rand32()%2==0)continue;
                extra.push_back(p);
            }
            if(extra.size()>64){
                for(int t=extra.size()-1;t>0;--t)swap(extra[t],extra[rand32()%(t+1)]);
                extra.resize(64);
            }
            domains[j]=extra;
            state[j]=extra.size()==64?~Mask(0):(Mask(1)<<extra.size())-1;
        }
        for(int i=0;i<n;++i)for(int j=0;j<i;++j){
            if(dist(best[i],best[j])>pow(sqrt(target)+2*sqrt(2)*radius,2))continue;
            int id=arcs.size();
            Arc a{i,j,id+1},b{j,i,id};
            bool hasConflict=false;
            for(int x=0;x<(int)domains[i].size();++x)for(int y=0;y<(int)domains[j].size();++y){
                if(dist(domains[i][x],domains[j][y])>=target){a.support[x]|=Mask(1)<<y;b.support[y]|=Mask(1)<<x;}
                else hasConflict=true;
            }
            if(hasConflict){
                arcs.push_back(a);arcs.push_back(b);
                incoming[i].push_back(id+1);incoming[j].push_back(id);
                outgoing[i].push_back(id);outgoing[j].push_back(id+1);
            }
        }
        vector<int> queue;
        for(int i=0;i<(int)arcs.size();++i)queue.push_back(i);
        remainingNodes=40000;
        bool sat=propagate(state,queue)&&search(state);
        if(sat){
            for(int j=0;j<n;++j)best[j]=domains[j][__builtin_ctzll(state[j])];
            qb=quality(best);save(best,qb);
        }
        cerr<<"round "<<r+1<<" target "<<target<<" sat "<<sat<<" nodes "<<40000-remainingNodes<<endl;
    }
}
