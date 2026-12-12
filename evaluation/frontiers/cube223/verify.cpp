// Induced Q8 linear forests, 113 vertices, >=100 edges, <=2 tiny components.
// Earlier ingredients from evaluation/frontiers/cube225/verify.cpp and its
// review/independent.cpp. This file contains the entire computation.
#include <algorithm>
#include <array>
#include <ctime>
#include <cstdlib>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <vector>

namespace {
using std::array;
using std::cout;
using std::min;
using std::max;
using U = uint64_t;
using W = __uint128_t;
int size(U x) { return __builtin_popcountll(x); }
int size(W x) { return size(U(x)) + size(U(x >> 64)); }
int first(U x) { return __builtin_ctzll(x); } // only on nonempty sets
int first(W x) { return U(x) ? first(U(x)) : 64 + first(U(x >> 64)); }
void require(bool p, const char* mess) { if (!p) throw std::runtime_error(mess); }
U adj[7][64];
W full_adj[128];
U low[6];
W wide_low[7];

int edges(U a, int i) { return size(a & (a >> (1 << i)) & low[i]); }
int edges(W a, int i) { return size(a & (a >> (1 << i)) & wide_low[i]); }

void init() {
    for (int x=0; x<128; ++x) for (int i=0; i<7; ++i) {
        int y=x^(1<<i);
        full_adj[x] |= W(1)<<y;
        if (x<y) wide_low[i] |= W(1)<<x;
        for (int n=i+1; n<=6; ++n)
            if (x<(1<<n)) adj[n][x] |= U(1)<<y;
    }
    for (int i=0; i<6; ++i) low[i]=U(wide_low[i]);
}

// Delete paths starting from their ends. Any remaining component is a cycle.
template<class T> bool forest(T a, const T* nb, T& inner) {
    T ends=0;
    inner=0;
    for (T z=a; z; z&=z-1) {
        int d=size(nb[first(z)] & a);
        if (d>2) return false;
        if (d==2) inner |= z & -z;
        if (d==1) ends |= z & -z;
    }
    T rest=ends|inner;
    while (ends) {
        T x=ends & -ends;
        while (x) {
            rest ^= x;
            ends &= ~x;
            x=nb[first(x)] & rest;
        }
    }
    return rest==0;
}

// A normal form using coordinate permutations and translations only.
// Ties may be permuted. Gray-code translations flip coordinate ctz(step).
template<class T, int n> T normal(T a) {
    array<std::pair<int,int>,n> p;
    for (int i=0; i<n; ++i) p[i]={edges(a,i),i};
    std::sort(p.begin(),p.end());
    T best=~T(0);
    while (true) {
        T b=0;
        for (T z=a; z; z&=z-1) {
            int x=first(z), y=0;
            for (int i=0; i<n; ++i) y |= ((x>>p[i].second)&1)<<i;
            b |= T(1)<<y;
        }
        best=min(best,b);
        for (int j=1; j<(1<<n); ++j) {
            int i=first(U(j)), h=1<<i;
            T m=T(wide_low[i]);
            b=((b&m)<<h)|((b>>h)&m);
            best=min(best,b);
        }
        int i=0;
        while (i<n) {
            int k=i+1;
            while (k<n && p[k].first==p[i].first) ++k;
            if (std::next_permutation(p.begin()+i,p.begin()+k)) break;
            i=k;
        }
        if (i==n) return best;
    }
}

struct Small { uint32_t s,inner; };
std::vector<Small> four[9], five[17];
std::set<U> six[33];
int max6[33];

// On a 3- or 4-cube let P,Q be disjoint induced linear forests.
// Check e(Q) <= 2 e(P) + 2 (half - |P|), including negative deficits.
void tiny(int n) {
    int v=1<<n, m=1<<v;
    std::vector<int> f(m,-1);
    for (int a=0; a<m; ++a) {
        U inner=0;
        if (!forest(U(a),adj[n],inner)) continue;
        int e=0;
        for (int i=0; i<n; ++i) e+=edges(U(a),i);
        f[a]=e;
        if (n==4) {
            require(size(U(a))<=8,"Q4 vertex cap");
            four[size(U(a))].push_back({uint32_t(a),uint32_t(inner)});
        }
    }
    auto g=f;
    for (int j=1;j<m;j<<=1)
        for (int a=0;a<m;++a) g[a]=max(g[a],g[a&~j]);
    for (int a=0;a<m;++a) if (f[a]>=0)
        require(g[m-1-a]<=2*f[a]+v-2*size(U(a)),"small complement cut");
}

// Join all pairs of 4-faces. At the next join reduce only the denser side,
// since a common symmetry must also be applied to the opposite side.
void catalog() {
    tiny(3);
    tiny(4);
    std::set<U> reps[17];
    for (int v=13;v<=16;++v) {
        for (int l=v-8;l<=8;++l) for (auto a:four[l]) for (auto b:four[v-l]) {
            if ((a.inner&b.s)|(b.inner&a.s)) continue;
            U s=a.s|(U(b.s)<<16), inner;
            if (!forest(s,adj[5],inner)) continue;
            five[v].push_back({uint32_t(s),uint32_t(inner)});
            if (v>=15) reps[v].insert(normal<U,5>(s));
        }
        cout<<"Q5  v="<<v<<"  labelled="<<five[v].size()<<"\n";
    }
    for (int v=29;v<=32;++v) {
        int hits=0;
        for (int l=(v+1)/2;l<=16;++l) for (U a:reps[l]) {
            U inside=0;
            require(forest(a,adj[5],inside),"Q5 representative");
            for (auto b:five[v-l]) {
                if ((inside&b.s)|(a&b.inner)) continue;
                U s=a|(U(b.s)<<32), inner;
                if (!forest(s,adj[6],inner)) continue;
                ++hits;
                six[v].insert(normal<U,6>(s));
            }
        }
        for (U s:six[v]) {
            int e=0;
            for (int i=0;i<6;++i) e+=edges(s,i);
            max6[v]=max(max6[v],e);
        }
        cout<<"Q6  v="<<v<<"  joins="<<hits<<"  orbits="<<six[v].size()
            <<"  max edges="<<max6[v]<<std::endl;
    }
    for (int v=1;v<29;++v) max6[v]=v-1;
}

// Upper bound on t, the minimum direction count in the parent.
// counts[] is the sorted vector in a half of deficit h.
template<size_t n> int split_cap(const array<int,n>& counts, int h, int cap) {
    int sum=0;
    for (int i=0;i<int(n);++i) {
        sum+=counts[i];
        if (i>0) cap=min(cap,(2*sum+(i+1)*h)/i);
        if (i==2||i==3) cap=min(cap,(3*sum+2*h)/i);
    }
    return cap;
}

constexpr W EVEN=(W(0x9669699669969669ULL))|(W(0x6996966996696996ULL)<<64);
inline W flip(W x,int i){
    W mask=wide_low[i];
    return ((x&mask)<<(1<<i))|((x&~mask)>>(1<<i));
}
std::array<unsigned char,65536> best4;
void face_table(){
    for(U a=0;a<65536;++a){
        U inner;
        if(forest(a,adj[4],inner)){
            int count=0;
            for(int i=0;i<4;i++)count+=edges(a,i);
            best4[a]=count;
        }else{
            int best=0;
            for(U z=a;z;z&=z-1)best=max(best,int(best4[a^(z&-z)]));
            best4[a]=best;
        }
    }
}

std::set<W> candidates[8];
}

// Select every larger Q7 layer that might occur in a least-width split.
// A smaller width reduces f(t)+t or leaves it unchanged. Test the largest.
namespace first_layer {
constexpr int T=100;
int split_limit(int d,int t) {return (49+d)-max(1,(t+1)/2);}
bool feasible(int d, int e, int t) {
    int f=split_limit(d,t);
    return e+f+t>=T && e+f>=7*t;
}
int width(array<int,7> c,int e,int d){
    std::sort(c.begin(),c.end());
    int t=split_cap(c,d,14);
    while(7*t>e+split_limit(d,t))t--;
    return t;
}
U stats[6];
W align(W S, array<int,7> count) {
    // order by directional count, then imbalance. Translate larger layer to 0.
    array<std::pair<int,int>,7> p;
    int v=size(S), flip=0;
    for(int i=0;i<7;i++) {
        int delta=2*size(S&wide_low[i])-v;
        if(delta<0) flip |= 1<<i;
        p[i]={100*count[i]+abs(delta),i};
    }
    std::sort(p.begin(),p.end());
    int perm[7];
    for(int i=0;i<7;i++)perm[p[i].second]=1<<i;
    int low[16],high[8]; low[0]=high[0]=0;
    for(int i=1;i<16;i++) low[i]=low[i&(i-1)]|perm[first(U(i))];
    for(int i=1;i<8;i++) high[i]=high[i&(i-1)]|perm[first(U(i))+4];
    W Y=0;
    for(W z=S;z;z&=z-1) {
        int x=first(z)^flip;
        Y|=W(1)<<(low[x&15]|high[x>>4]);
    }
    return Y;
}
struct Explore {
    U L;
    int h, d, u, max_u, eL, eMin;
    array<int,6> a;
    U const* nb=adj[6];
    void finish(U R) {
        stats[0]++;
        array<int,7> c;
        int e=u;
        for(int i=0;i<6;++i) {
            c[i]=a[i]+edges(R,i);
            if(c[i]<u)return;
            e+=c[i];
        }
        if(e<eMin)return;
        c[6]=u;
        stats[1]++;
        int hi=width(c,e,d);
        if(!feasible(d,e,hi))return;
        stats[2]++;
        W S=L|(W(R)<<64), inner;
        if(!forest(S,full_adj,inner))return;
        stats[3]++;
        W once=0,twice=0,other=0;
        for(int i=0;i<7;i++){
            W nx=flip(S,i)&S;
            twice |= once&nx;once|=nx;
        }
        W end=once^twice;
        for(int i=0;i<7;i++)other|=flip(end,i);
        int n1=size(S^once),n2=size(end&other)/2;
        if(n1+n2>hi+2)return;
        stats[4]++;
        W norm=align(S,c);
        int cap=0;
        for(int i=0;i<4;i++)cap+=edges(norm,i);
        for(int i=0;i<8;i++)cap+=best4[(~norm>>(i*16))&65535];
        hi=min(hi,cap/3);
        if(n1+n2>hi+2 || !feasible(d,e,hi))return;
        stats[5]++;
        candidates[d].insert(norm);
    }
    // R is still too large by k. Only elements of del can be removed.
    void thin(U R,U del,int k) {
        if (size(del)<k) return;
        if (!k) { finish(R); return; }
        int e=u+eL;
        for (int i=0;i<6;++i) {
            int c=edges(R,i);
            if (a[i]+c<u) return;
            e+=c;
        }
        if (e<eMin) return;
        for (U z=R;z;z&=z-1) {
            U ns=nb[first(z)] & R;
            if (size(ns)<3) continue;
            U bad=z&-z;
            for (int i=0;i<3;++i) { bad|=ns&-ns; ns&=ns-1; }
            // A three-leaf star has to lose a vertex. Branch on the first loss.
            for (U y=bad&del;y;y&=y-1) {
                U x=y&-y;
                del^=x;
                thin(R^x,del,k-1);
            }
            return;
        }
        // No branch is forced. Enumerate all remaining deletions in order.
        while (size(del)>=k) {
            U x=del&-del;
            del^=x;
            if (e-size(nb[first(x)]&R)>=eMin) thin(R^x,del,k-1);
        }
    }

    // At a crossing R can retain at most one internal neighbor.
    void contacts(U j,U pending,U holes,U keep) {
        if (size(holes)>d+u) return;
        if (!pending) {
            thin((~L^holes)|j,~(L|holes|keep),d+u-size(holes));
            return;
        }
        U rest=pending&(pending-1);
        U ns=nb[first(pending)] & ~(L|holes);
        if (ns&keep) {
            if (size(ns&keep)==1) contacts(j,rest,holes|(ns&~keep),keep);
            return;
        }
        contacts(j,rest,holes|ns,keep);
        for (U y=ns;y;y&=y-1) {
            U x=y&-y;
            contacts(j,rest,holes|(ns^x),keep|x);
        }
    }

    void choose(U j,U pool,U neighbors) {
        int m=size(j);
        if (size(neighbors)>d+max_u+m) return;
        if (eL+m+max6[32-d+h]>=eMin && size(neighbors)<=d+2*m) {
            u=m;
            contacts(j,j,0,0);
        }
        if (m>=max_u) return;
        while (pool) {
            U x=pool&-pool, ns=nb[first(x)];
            pool^=x;
            choose(j|x,pool&~ns,neighbors|(ns&~L));
        }
    }

    void run(U s,int deficit) {
        L=s;
        h=32-size(L);
        d=deficit;
        eL=0;
        for (int i=0;i<6;++i) { a[i]=edges(L,i); eL+=a[i]; }
        require(std::is_sorted(a.begin(),a.end()),"coordinate order");
        max_u=split_cap(a,h,(eL+max6[32-d+h])/6);
        eMin=100;
        for(int e=0;e<64;++e)for(int t=0;t<=14;++t)
            if(feasible(d,e,t))eMin=min(eMin,e);
        U inner;
        require(forest(L,nb,inner),"Q6 representative");
        if (eL+max_u+max6[32-d+h]>=eMin) choose(0,L^inner,0);
    }
};

}
namespace join {
// Fold each colour to the low six bits. The seventh bit is determined.
U neighbours[64];
void setup(){for(int i=0;i<64;i++)neighbours[i]=adj[6][i]|(U(1)<<i);}
U fold(W x,int side){
    x&=side? ~EVEN:EVEN;
    return U(x)|U(x>>64);
}
W unfold(U x,int side){ return (W(x)|(W(x)<<64))&(side?~EVEN:EVEN); }
struct Choice{U j,free,banned; int count, covered, supply, extra;};
struct Search {
    int n=7,total=113,goal=100,tinyCap=2;
    W A,H,space=~W(0),alone;
    array<int,7> counts;
    U empty[2],ends[2],isol[2],tiny[2],active[2],rich[2];
    int mLo[2],mHi[2],maxCount[2][16],floor[2][16],want[16];
    int d,e,b,tLo,tHi,tinyNeed;
    std::vector<Choice> records[2][16];
    U seen[14]={};
    bool exact=false;
    W example=0,answer=0,J,initial,contact;
    int required,minFree,minR;

    // v bounds the number of complementary labels retained in the
    // opposite colour. Supply bounds B edges avoiding all crossings.
    // Both bounds are valid for any extension of this partial choice.
    void build(int c,U j,U pool,U banned,U single,int m,int touched) {
        ++seen[1];
        int z=1-c;
        U free=empty[z]&~banned;
        int v=size(free)+min(m,(m+size(single))/2);
        if(v<floor[c][m])return;
        int extra=min(m,size(single&active[z]));
        int supply=min(2*v-m,size(free&active[z])+size(free&rich[z])+extra);
        if(supply<minR)return;
        if(m>=mLo[c]){
            ++seen[2];
            records[c][m].push_back({j,free,banned,v,touched,supply,extra});
            maxCount[c][m]=max(maxCount[c][m],v);
        }
        if(m==mHi[c])return;
        while(pool && size(pool)+m>=mLo[c]){
            int x=first(pool); U bit=U(1)<<x;
            pool^=bit;
            U ns=neighbours[x]&empty[z];
            build(c,j|bit,pool,banned|neighbours[x],(single&~ns)|(ns&~banned),m+1,touched+bool(tiny[c]&bit));
        }
    }
    // Isolates of A that are missed must remain isolated in the union.
    // A component of order two can receive at most one crossing.
    void seed(int c,U j,U may,int missed){
        int k=size(j);
        if(k<=mHi[c] && k+size(ends[c])>=mLo[c]){
            U n=0,s=0;
            for(U z=j;z;z&=z-1) {
                U adj=neighbours[first(z)];
                s=(s&~adj)|(adj&~n);
                n|=adj;
            }
            build(c,j,ends[c],n,s&empty[1-c],k,k);
        }
        if(missed<tinyCap)while(may){
            U x=may&-may;may^=x;
            seed(c,j^x,may,missed+1);
        }
    }
    // At a complete opposite mask check all connected components in both
    // layers at once. Each vertex contributes its degree in the induced union.
    bool complete(W B) {
        ++seen[13];
        if(exact && B!=example)return false;
        int t=size(A&B),f=0;
        if(t<tLo || t>tHi || size(B)!=b)return false;
        for(int i=0;i<n;i++){
            int r=edges(B,i);
            if(counts[i]+r<t)return false;
            f+=r;
        }
        if(e+f+t<goal)return false;
        W use[2]={A,B}, left[2]={A,B};
        int small=0;
        while(left[0]||left[1]){
            W todo[2]={0,0};
            int c=!left[0];
            todo[c]=left[c]&-left[c]; left[c]^=todo[c];
            int v=0,twice=0;
            while(todo[0]||todo[1]){
                int p=!todo[0];
                W x=todo[p]&-todo[p];todo[p]^=x;
                W same=use[p]&full_adj[first(x)], other=use[1-p]&x;
                int degree=size(same)+int(bool(other));
                if(degree>2)return false;
                ++v; twice+=degree;
                todo[p]|=same&left[p];left[p]&=~same;
                todo[1-p]|=other&left[1-p];left[1-p]&=~other;
            }
            if(twice!=2*(v-1))return false;
            if(v<=2 && ++small>tinyCap)return false;
        }
        answer=B;
        return true;
    }
    // Add contacts in increasing label order, respecting both layer degrees.
    bool fill(W s,W pool,int left){
        ++seen[12];
        if(!left)return complete(s);
        while(size(pool)>=left){
            W x=pool&-pool;pool^=x;
            W adj=full_adj[first(x)]&s;
            if(size(adj)>2)continue;
            bool ok=true;
            for(W z=adj;z;z&=z-1){
                int p=first(z);
                if(size(full_adj[p]&s)+int(bool(A&(W(1)<<p)))>=2){
                    ok=false;break;
                }
            }
            if(ok && fill(s|x,pool,left-1))return true;
        }
        return false;
    }
    bool attempt(W s,W twice,int edgesG) {
        ++seen[10];
        int q=b-size(J)-size(s);
        if(q<0 || q>size(J) || edgesG+2*q<required)return false;
        if(exact && s!=(example&initial))return false;
        W pool=0,sources=0;
        for(W z=contact;z;z&=z-1){
            W nb=full_adj[first(z)];
            if(nb&twice || size(nb&(J|s))>2)continue;
            if(size(nb&J)==1)sources|=nb&J;
            pool|=z&-z;
        }
        if(exact)pool&=example;
        if(q>size(pool) || 2*q>size(J)+size(sources))return false;
        ++seen[11];
        return fill(s|J,pool,q);
    }
    // Any induced graph of maximum degree two omits at least one member
    // of a four-vertex star. Without a star, also try every smaller subset.
    bool residual(W s,W remove,int budget,W twice,W high,int cap) {
        ++seen[9];
        W choices=s;
        if(high) {
            if(!budget)return false;
            W adj=full_adj[first(high)]&s;
            choices=high&-high;
            for(int i=0;i<3;i++){choices|=adj&-adj;adj&=adj-1;}
        } else {
            if(attempt(s,twice,cap))return true;
            if(!budget)return false;
        }
        for(W z=choices&remove;z;z&=z-1){
            W x=z&-z;remove^=x;
            if(exact && (x&example))continue;
            W u=s^x,once=0,two=0,more=0;
            for(int i=0;i<n;i++){
                W y=flip(u,i)&u;
                more|=two&y;two|=once&y;once|=y;
            }
            int avail=min(size(once&EVEN)+size(two&EVEN),size(once&~EVEN)+size(two&~EVEN));
            if(avail>=minFree && residual(u,remove,budget-1,two,more,avail))return true;
        }
        return false;
    }
    // The two crossing choices have disjoint external neighbourhoods.
    // Their spare deletion budgets add. Every B edge beyond the free
    // graph either meets J or uses a singly touched contact.
    bool evaluate(const Choice& l,const Choice& r,int t){
        if(l.covered+r.covered<tinyNeed)return false;
        ++seen[4];
        if(l.j&r.banned)return false;
        ++seen[5];
        if(min(l.supply,r.supply)<want[t])return false;
        W u=unfold(l.free,1)|unfold(r.free,0);
        int budget=l.count+r.count-(b-t);
        if(size(u&alone)>budget+l.covered+r.covered-tinyNeed)return false;
        ++seen[6];
        int pay=0,allowed=t+l.extra+r.extra;
        W once=0,twice=0,high=0;
        for(int i=0;i<n;i++){
            W y=u&flip(u,i);
            pay+=max(0,t-counts[i]-size(y&wide_low[i]));
            high|=twice&y;twice|=once&y;once|=y;
        }
        if(pay>allowed)return false;
        ++seen[7];
        int cap=min(size(once&EVEN)+size(twice&EVEN),size(once&~EVEN)+size(twice&~EVEN));
        if(cap+allowed<t+want[t])return false;
        ++seen[8];
        J=unfold(l.j,0)|unfold(r.j,1);
        if(exact && (A&example)!=J)return false;
        initial=u; contact=H^u; required=t+want[t]; minFree=required-allowed;
        return residual(u,u,budget,twice,high,cap);
    }
    bool test(W a,int lo=-1,int hi=-1){
        A=a; H=space^a; d=64-size(A); b=total-size(A);e=0;
        W once=0,twice=0,f1=0,f2=0,other=0;
        for(int i=0;i<n;i++){
            W x=flip(a,i)&a,y=flip(H,i)&H;
            counts[i]=size(x&wide_low[i]);e+=counts[i];
            twice|=once&x;once|=x;f2|=f1&y;f1|=y;
        }
        W end=once^twice;
        for(int i=0;i<n;i++)other|=flip(end,i);
        alone=H^f1;
        tinyNeed=size(a^once)+size(end&other)/2-tinyCap;
        if(lo<0){
            tHi=first_layer::width(counts,e,d);
            int cut=counts[0]+counts[1]+counts[2]+counts[3];
            for(int i=0;i<8;i++)cut+=best4[(H>>(16*i))&65535];
            tHi=min(tHi,cut/3);
            tLo=max(tinyNeed,max(0,2*(goal-e-b)));
        }else{
            tLo=lo;tHi=hi;
        }
        if(tLo>tHi)return false;
        require(tLo>=0 && tHi<=14,"width range");
        ++seen[0];
        minR=100;
        for(int t=tLo;t<=tHi;t++) {
            want[t]=max(goal-e-2*t,(n-1)*t-e);
            minR=min(minR,want[t]);
        }
        int mi[2],ma[2];
        for(int c=0;c<2;c++){
            empty[c]=fold(H,c);
            isol[c]=fold(a^once,c);
            ends[c]=fold(end,c);
            tiny[c]=fold(end&other,c);
            active[c]=fold(f1,c);
            rich[c]=fold(f2,c);
            mi[c]=max(0,size(isol[c])-tinyCap);
            ma[c]=size(ends[c]|isol[c]);
            for(int m=0;m<=tHi;m++){
                maxCount[c][m]=-100;
                records[c][m].clear();
            }
        }
        int firstSide=size(ends[0])>size(ends[1]);
        for(int k=0;k<=1;k++){
            int c=firstSide^k,z=1-c;
            mLo[c]=max(mi[c],tLo-ma[z]);
            mHi[c]=min(ma[c],tHi-mi[z]);
            if(mLo[c]>mHi[c])return false;
            // Minimize required capacity over every feasible final
            // crossing count at least m. The other side is already
            // tabulated only when k=1. Empty bins have maxCount=-100.
            int best=100;
            for(int m=mHi[c];m>=0;m--){
                int lower=100;
                if(m>=mLo[c]){
                    for(int t=max(tLo,m+mi[z]);t<=min(tHi,m+ma[z]);t++){
                        int v=(want[t]+m+1)/2;
                        if(k)v=max(v,b-t-maxCount[z][t-m]);
                        lower=min(lower,v);
                    }
                }
                best=min(best,lower);
                floor[c][m]=best;
            }
            if(best>size(empty[z]))return false;
            seed(c,isol[c],isol[c],0);
            bool some=false;
            for(int m=mLo[c];m<=mHi[c];m++){
                auto& rec=records[c][m];
                if(rec.empty())continue;
                some=true;
                std::sort(rec.begin(),rec.end(),[](const Choice& l,const Choice& r){return l.count>r.count;});
            }
            if(!some)return false;
        }
        for(int t=tLo;t<=tHi;t++)for(int m=0;m<=t;m++){
            auto &L=records[0][m], &R=records[1][t-m];
            if(L.empty()||R.empty())continue;
            for(const auto& l:L){
                if(l.count+R.front().count<b-t)break;
                if(l.supply<want[t])continue;
                for(const auto& r:R){
                    if(l.count+r.count<b-t)break;
                    ++seen[3];
                    if(evaluate(l,r,t))return true;
                }
            }
        }
        return false;
    }
    // Counts are diagnostics only. Their order is documented in the report.
    void stats(int i){
        cout<<"layers="<<i<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<" stages";
        for(U v:seen)cout<<" "<<v;
        cout<<std::endl;
    }
};
}
struct Fixture { U a0,a1,b0,b1; int goal; };
void controls(){
    Fixture data[]={
        {10850739854311461225ULL,7595436866968905878ULL,7595436866968903830ULL,10850739854311461225ULL,91},
        {16436761914238886916ULL,2009982142156315620ULL,2009946957783179288ULL,16436761931553227795ULL,88},
        {16436761931553185794ULL,2009982142156315620ULL,2009946923423442968ULL,16436761931553227795ULL,85},
        {3333105299317558064ULL,10492347004698775588ULL,10492382184775901387ULL,7944772647455005700ULL,95}
    };
    for(auto z:data){
        W a=W(z.a0)|(W(z.a1)<<64),b=W(z.b0)|(W(z.b1)<<64);
        int t=size(a&b);
        join::Search s;
        s.goal=z.goal;s.total=size(a)+size(b);s.exact=true;s.example=b;
        require(s.test(a,t,t) && s.answer==b,"lost true opposite mask");
        s.goal++;
        require(!s.test(a,t,t),"accepted extra edge in fixed example");
        s.exact=false;s.goal=100;
        require(!s.test(a,t,t),"100 at control split");
        cout<<"Q8 control v="<<s.total<<" e="<<z.goal<<" t="<<t
            <<" exact mask recovered, extra edge rejected, threshold 100 excluded."<<std::endl;
    }
}
#ifndef CONTROL_ONLY
int main(){
    init();face_table();join::setup();controls();catalog();
    for(auto& v:five)std::vector<Small>().swap(v);
    for(int d=0;d<=7;d++){
        first_layer::Explore p{};
        for(int v=32;2*(32-v)<=d;--v)for(U x:six[v])p.run(x,d);
        cout<<"Q7 v="<<64-d<<" masks="<<first_layer::stats[5]<<" representatives="<<candidates[d].size()
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        for(auto& z:first_layer::stats)z=0;
        join::Search work;
        int i=0;
        for(W a:candidates[d]){
            require(size(a)==64-d,"wrong layer size");
            if(work.test(a)){
                W b=work.answer;
                cout<<"Counterexample A "<<U(a)<<" "<<U(a>>64)<<" B "<<U(b)<<" "<<U(b>>64)<<std::endl;
                return 1;
            }
            i++;
            if(i%500000==0)work.stats(i);
        }
        work.stats(i);
        candidates[d].clear();
    }
    cout<<"Excluded all induced Q8 linear forests with 113 vertices, at least 100 edges"
        <<" and at most two components of size one or two."<<std::endl;
    return 0;
}
#endif
