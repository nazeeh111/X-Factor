// Enumerate all loss sets up to K modulo genuine automorphisms.
// For each representative, branch on obligations from broken geodesics,
// then complete all residual degrees without symmetry assumptions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
using U = uint64_t;
constexpr int N=41, M=82, X=41, LIM=12;
U bit(int i){return U(1)<<i;}
int pop(U v){return __builtin_popcountll(v);}
int low(U v){return __builtin_ctzll(v);}
int take(U& v){int i=low(v); v&=v-1; return i;}
using Pair=pair<int,int>;
using Map=array<int,N>;
using Perm=array<int,M>;
Pair edge[M];
int id[N][N];
U orig[N+1];
vector<Perm> group;
vector<Pair> must[M];
void autos(array<U,N> opt,Map m,U unused){
    if(!unused){
        Perm p;
        for(int i=0;i<M;i++){
            auto [a,b]=edge[i];
            assert(orig[m[a]]&bit(m[b]));
            p[i]=id[m[a]][m[b]];
        }
        group.push_back(p);
        return;
    }
    int a=-1,best=N+1;
    for(U t=unused;t;){
        int i=take(t);
        if(pop(opt[i])<best){a=i;best=pop(opt[i]);}
    }
    unused^=bit(a);
    for(U t=opt[a];t;){
        int b=take(t);
        m[a]=b;
        auto next=opt;
        for(U z=unused;z;){
            int i=take(z);
            next[i]&=(orig[i]&bit(a)?orig[b]:~orig[b])&~bit(b);
        }
        autos(next,m,unused);
    }
}
void read(){
    ifstream f("support/ports.txt");
    int a,b,n=0;
    while(f>>a>>b){
        assert(n<M && a>=0 && a<b && b<N && !(orig[a]&bit(b)));
        orig[a]|=bit(b);orig[b]|=bit(a);
        id[a][b]=id[b][a]=n;
        edge[n++]={a,b};
    }
    assert(n==M);
    array<U,N> opt;
    for(int i=0;i<N;i++){assert(pop(orig[i])==4);opt[i]=bit(N)-1;}
    autos(opt,{},bit(N)-1);
    assert(!group.empty());
    int nmust=0;
    for(int i=0;i<M;i++){
        auto [u,v]=edge[i];
        for(U l=orig[u]^bit(v);l;){
            int a=take(l);
            for(U r=orig[v]^bit(u);r;){
                int b=take(r);
                if(a==b || (orig[a]&bit(b)) || (orig[a]&orig[b]))continue;
                int paths=0;
                for(U s=orig[a];s;) paths+=pop(orig[take(s)]&orig[b]);
                if(paths==1){must[i].emplace_back(a,b);nmust++;}
            }
        }
    }
    cout<<"automorphisms "<<group.size()<<" unique middle pairs "<<nmust<<endl;
}
int K,loss[LIM],cap[N+1];
bool cut[M];
U old[N+1],added[N+1],D;
struct Need{ U left,right; } ask[LIM*9];
int na;
U reps,total,screened,fills,tested,hits;
void put(int a,int b){
    assert(a!=b && cap[a] && cap[b] && !((orig[a]|added[a])&bit(b)));
    added[a]|=bit(b);added[b]|=bit(a);
    cap[a]--;cap[b]--;
}
void undo(int a,int b){
    added[a]^=bit(b);added[b]^=bit(a);
    cap[a]++;cap[b]++;
}
bool good(){
    // test the new vertex first
    for(int a=N;a>=0;--a){
        U near=old[a]|added[a];
        for(U s=near;s;){int b=take(s);near|=old[b]|added[b];}
        U all=near|bit(a);
        for(U s=near;s;){int b=take(s);all|=old[b]|added[b];}
        if(all!=bit(N+1)-1)return false;
    }
    return true;
}
void fillgraph(){
    U active=0;
    for(U s=D;s;){int u=take(s); if(cap[u])active|=bit(u);}
    if(!active){
        assert(!cap[X]);tested++;
        if(good()){
            cout<<"WITNESS at k="<<K<<endl;
            for(int a=0;a<=N;a++)for(U s=old[a]|added[a];s;){
                int b=take(s);if(a<b)cout<<a<<' '<<b<<'\n';
            }
            hits++;
        }
        return;
    }
    if(pop(active&~added[X])<cap[X])return;
    int a=low(active);
    U options=(active | (cap[X]?bit(X):0))&~(bit(a)|orig[a]|added[a]);
    if(pop(options)<cap[a])return;
    for(;options;){
        int b=take(options);put(a,b);fillgraph();undo(a,b);
    }
}
// Select an unmet constraint with minimum number of choices.
// If at least one side is a singleton, its endpoint is mandatory.
// Every solution contains at least one of the choices.
void enforce(int left){
    int best=100;
    Need choice{};
    for(int i=0;i<na;i++){
        auto [l,r]=ask[i];
        int cnt=0;
        for(U t=l;t;){
            int a=take(t);
            if(added[a]&r){cnt=-1;break;}
            if(cap[a])for(U s=r&~(orig[a]|bit(a));s;)cnt+=cap[take(s)]>0;
        }
        if(cnt<0)continue;
        if(!left || !cnt)return;
        if(cnt<best){best=cnt;choice=ask[i];if(cnt==1)break;}
    }
    if(best==100){fills++;fillgraph();return;}
    for(U t=choice.left;t;){
        int a=take(t);if(!cap[a])continue;
        for(U s=choice.right&~(orig[a]|bit(a));s;){
            int b=take(s);if(!cap[b])continue;
            put(a,b);enforce(left-1);undo(a,b);
        }
    }
}
void solve(){
    D=0;
    for(int j=0;j<K;j++){
        auto [u,v]=edge[loss[j]];
        D|=bit(u)|bit(v);
    }
    if(pop(D)<4)return;
    na=0;
    for(int j=0;j<K;j++){
        for(auto [a,b]:must[loss[j]]){
            if(D&(bit(a)|bit(b)))continue;
            U l=orig[a]&D,r=orig[b]&D;
            // uv is the original middle link. It may not be put back.
            if(pop(l)==1 && pop(r)==1)return;
            ask[na++]={l,r};
        }
    }
    screened++;
    for(int j=0;j<K;j++){
        auto [u,v]=edge[loss[j]];
        cap[u]++;cap[v]++;
        old[u]^=bit(v);old[v]^=bit(u);
    }
    enforce(K-2);
    for(int j=0;j<K;j++){
        auto [u,v]=edge[loss[j]];
        cap[u]--;cap[v]--;
        old[u]^=bit(v);old[v]^=bit(u);
    }
}
// Return stabilizer size if this is lexicographically minimal, zero otherwise.
int canonical(int n){
    int stab=0;
    for(auto& p:group){
        int first=M;
        for(int j=0;j<n;j++){
            int b=p[loss[j]];
            if(!cut[b])first=min(first,b);
        }
        if(first==M){stab++;continue;}
        if(first<loss[0])return 0;
        // Is the first member of g(S) minus S earlier than the first of S minus g(S)?
        bool smaller=true;
        for(int j=0;j<n && loss[j]<first;j++){
            int h=0;
            while(h<n && p[loss[h]]!=loss[j])h++;
            if(h==n){smaller=false;break;}
        }
        if(smaller)return 0;
    }
    return stab;
}
void rec(int n,int first){
    for(int i=first;i<=M-(K-n);i++){
        cut[i]=true;loss[n]=i;
        int stab=canonical(n+1);
        if(stab){
            if(n+1<K)rec(n+1,i+1);
            else{
                assert(group.size()%stab==0);
                total+=group.size()/stab;
                reps++;
                solve();
            }
        }
        cut[i]=false;
    }
}
int main(int argc,char** argv){
    assert(argc==2);
    int kmax=atoi(argv[1]);assert(kmax>=2 && kmax<=LIM);
    read();copy(orig,orig+N+1,old);cap[X]=4;
    cout<<"k reps covered pass_simple fill_calls complete_tests hits"<<endl;
    U bin=1;
    for(K=1;K<=kmax;K++){
        bin=bin*(M+1-K)/K;
        if(K<2)continue;
        total=reps=screened=fills=tested=hits=0;
        rec(0,0);
        cout<<K<<" "<<reps<<" "<<total<<" "<<screened<<" "<<fills<<" "<<tested<<" "<<hits<<endl;
        assert(total==bin);
        for(int i=0;i<=N;i++)assert(old[i]==orig[i] && !added[i] && cap[i]==(i==N?4:0));
    }
}
