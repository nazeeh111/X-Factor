// Independent Q4 reference by disjoint sets, without using the verifier's
// adjacency tables. Compare all reachable and first impossible thresholds.
#define CONTROL_ONLY
#include "verify.cpp"

struct Oracle {
    int parent[256]{},mass[256]{},degree[256]{},used[8]{},edges=0,tiny=0;
    int root(int x){return x==parent[x]?x:parent[x]=root(parent[x]);}
    bool inspect(W a,W b,int n){
        int half=1<<n;
        auto occupied=[&](int x){return ((x<half?a:b)>>(x%half))&1;};
        for(int i=0;i<2*half;i++){parent[i]=i;mass[i]=1;}
        for(int i=0;i<2*half;i++)if(occupied(i)){
            for(int j=0;j<=n;j++){
                int z=i^(1<<j);
                if(z<=i || !occupied(z))continue;
                if(++degree[z]>2 || ++degree[i]>2)return false;
                int u=root(z),v=root(i);
                if(u==v)return false;
                parent[u]=v;mass[v]+=mass[u];
                ++used[j];++edges;
            }
        }
        for(int i=0;i<2*half;i++)if(occupied(i) && parent[i]==i)tiny+=mass[i]<=2;
        return true;
    }
    bool least(int n){
        for(int j=0;j<n;j++)if(used[j]<used[n])return false;
        return true;
    }
};

int main(){
    init();face_table();join::setup();
    for(int x=0;x<128;x++){
        W u=W(1)<<x;
        require(((u&EVEN)!=0)==(size(U(x))%2==0),"parity");
        require(join::unfold(join::fold(u,size(U(x))%2),size(U(x))%2)==u,"round trip");
        W actual=join::unfold(join::neighbours[x%64],1-size(U(x))%2);
        require(actual==full_adj[x],"folded adjacency");
    }
    join::Search s;
    s.n=3;s.space=255;
    int valid=0,accepted=0,queries=0,positive=0,breaks=0;
    for(int a=0;a<256;a++){
        int best[3][9][4];
        for(auto& quota:best)for(auto& row:quota)for(auto& e:row)e=-1;
        for(int b=0;b<256;b++){
            Oracle o;
            bool yes=o.inspect(a,b,3);
            U inner;
            require(yes==forest(U(a|(b<<8)),adj[4],inner),"forest mismatch");
            if(!yes)continue;
            ++valid;
            if(!o.least(3) || o.tiny>2)continue;
            int t=o.used[3];
            ++accepted;
            for(int q=o.tiny;q<=2;q++){
                int& m=best[q][size(U(b))][t];
                m=max(m,o.edges);
            }
            s.tinyCap=o.tiny;s.total=size(U(a))+size(U(b));s.goal=o.edges;
            s.example=b;s.exact=true;
            require(s.test(a,t,t) && s.answer==W(b),"lost exact Q4 pair");
            if(o.tiny){
                s.tinyCap=o.tiny-1;
                require(!s.test(a,t,t),"accepted too few tiny components");
                breaks++;
            }
        }
        Oracle oa;
        if(!oa.inspect(a,0,3))continue;
        s.exact=false;
        for(int q=0;q<=2;q++)for(int v=0;v<=8;v++)for(int lo=0;lo<=3;lo++)for(int hi=lo;hi<=3;hi++){
            s.total=size(U(a))+v;
            s.tinyCap=q;
            int optimum=-1;
            for(int t=lo;t<=hi;t++)optimum=max(optimum,best[q][v][t]);
            for(int delta=0;delta<=1;delta++){
                s.goal=optimum+delta;
                if(s.goal<0)continue;
                bool yes=s.test(a,lo,hi);
                if(yes!=(delta==0)){
                    cout<<"mismatch "<<a<<" v="<<v<<" t="<<lo<<".."<<hi<<" goal="<<s.goal
                        <<" cap="<<q<<" oracle="<<optimum<<" search="<<yes<<std::endl;
                    return 1;
                }
                ++queries;positive+=yes;
            }
        }
    }
    require(valid==14911 && breaks>0,"Q4 counts");
    cout<<"Q4 labelled="<<valid<<" exact masks="<<accepted<<" negative quota="<<breaks
        <<" range checks="<<queries<<" positives="<<positive<<std::endl;
    controls();
    return 0;
}
