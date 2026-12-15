// Lower bounds for the four-face recursion at 111+110.
// A fixed A row and B row and the missing A tips restrict the other
// two rows of this six-cube, even before closing any low direction.
namespace joint {
#ifdef ROW_CHECK
bool neutral=false;
#endif
using namespace ind;
constexpr int K=4;
constexpr int lam[K]={6,4,8,9},mu[K]={0,1,0,-2},nu[K]={0,0,-2,0};
struct Sym {
    int img[16]={},best=-1;
    int transform(int b)const{
        int x=0;
        for(;b;b&=b-1)x|=img[__builtin_ctz(unsigned(b))];
        return x;
    }
    void compute(int a){
        int order[4]={0,1,2,3};
        do{
            int perm[16]={};
            for(int x=1;x<16;x++)perm[x]=perm[x&(x-1)]|(1<<order[__builtin_ctz(x)]);
            for(int v=0;v<16;v++){
                int z=0;
                for(int s=a;s;s&=s-1)z|=1<<(perm[__builtin_ctz(unsigned(s))]^v);
                if(z>best){
                    best=z;
                    for(int x=0;x<16;x++)img[x]=1<<(perm[x]^v);
                }
            }
        }while(next_permutation(order,order+4));
        ensure(best==transform(a),"mapping");
    }
} orient[65536];
struct Piece {int m,n,e,full,hit;};
struct Pocket {
    vector<Piece> list;
    int floor[9][K]={};
    bool ready=false;
} candidates[65536];
int E[65536],full[65536],once[65536];
vector<int> legal;
void initialize(){
    for(int a=0;a<65536;a++)if(q4.ok(a)){
        legal.push_back(a);
        E[a]=q4.count(a);
        for(int j=0;j<4;j++){
            int v=q4.flip(a,j)&a;
            full[a]|=once[a]&v;once[a]|=v;
        }
    }
    sort(legal.begin(),legal.end(),[](int a,int b){
        int x=pop(a),y=pop(b);
        return x!=y?x>y:E[a]!=E[b]?E[a]<E[b]:a<b;
    });
}
const vector<Piece>& possible(int a){
    auto& p=candidates[a];
    if(!p.ready){
        for(auto& band:p.floor)for(int& x:band)x=999;
        for(int m:legal){
            int n=pop(m);
            if(n<4)break;
            if((a&full[m])||(m&full[a]))continue;
            if(!q5.ok(M(a)|(M(m)<<16)))continue;
            int t=pop(a&m);
            p.list.push_back({m,n,E[m],full[m]|(a&once[m]),t});
            for(int i=0;i<K;i++)
                p.floor[n][i]=min(p.floor[n][i],E[m]+mu[i]*t+lam[i]*(8-n)+min(0,nu[i])*n);
        }
        for(int n=5;n<=8;n++)for(int i=0;i<K;i++)
            p.floor[n][i]=min(p.floor[n][i],p.floor[n-1][i]);
        p.ready=true;
    }
    return p.list;
}
// Local X labels at A whose crossings to C are still required.
// Up to two labels may be endpoints. Ignore any
// outside requirements on B and inspect the combined six-cube.
struct Level{
    int v[3][K];
    void construct(int a,int b,int pool){
        int pair=E[a]+E[b],cross=a&b;
        int opt=pop(b&~(full[b]|(cross&once[b])));
        for(int miss=0;miss<=2;miss++)for(int i=0;i<K;i++){
            // For |C|+|D|<=11 the overlap is at most 5. Among
            // the B labels, at most opt can belong to D. Grant
            // all potential A crossings as well for a lower bound.
            v[miss][i]=pair+3*lam[i]+min(0,nu[i])*(pop(cross)+5)
                         +min(0,mu[i])*min(11,pop(pool)+opt);
        }
        for(auto c:possible(a)){
            int u=a&c.m;
            if((u&~pool)||pop(u^pool)>2)continue;
            int miss=pop(u^pool);
            int prior=-1;
            for(auto d:possible(b)){
                int n=c.n+d.n;
                if(n<12)break;
                if(d.n!=prior){
                    prior=d.n;
                    bool helps=false;
                    for(int i=0;i<K;i++){
                        int lo=pair+c.e+mu[i]*c.hit+nu[i]*pop(cross)+lam[i]*(6-c.n)
                               +candidates[b].floor[d.n][i];
                        helps|=lo<v[miss][i];
                    }
                    if(!helps)break;
                }
                if(((c.m&d.m)&(c.full|d.full))||E[c.m&d.m])continue;
                int x=c.hit+d.hit,y=pop(cross)+pop(c.m&d.m);
                int h=pair+c.e+d.e;
                bool ok=false;
                for(int i=0;i<K;i++){
                    int cost=h+mu[i]*x+nu[i]*y+lam[i]*(14-n);
                    if(cost<v[miss][i]){
                        if(!ok&&!q6.ok(M(a)|(M(b)<<16)|(M(c.m)<<32)|(M(d.m)<<48)))break;
                        ok=true;
                        v[miss][i]=cost;
                    }
                }
            }
        }
    }
};
map<uint64_t,Level> cache;
void bound(int a,int b,int ban,int used,int* spend,int* save,int* save2){
#ifdef ROW_CHECK
    if(neutral){for(int i=0;i<K;i++)spend[i]=save[i]=save2[i]=0;return;}
#endif
    Sym& s=orient[a];
    if(s.best<0)s.compute(a);
    int x=s.best,y=s.transform(b),z=s.transform(a&~(ban|(used&b)));
    uint64_t key=(uint64_t(x)<<32)|(uint64_t(y)<<16)|uint64_t(z);
    auto it=cache.try_emplace(key);
    if(it.second)it.first->second.construct(x,y,z);
    auto& e=it.first->second;
    for(int i=0;i<K;i++){
        spend[i]=e.v[0][i];
        save[i]=max(0,spend[i]-e.v[1][i]);
        save2[i]=max(save[i],spend[i]-e.v[2][i]);
    }
}
}
