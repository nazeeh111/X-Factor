// Small cubes and Q7 projection. Derived from the earlier Q8 search.
// Masks use increasing binary labels, lowest coordinate first.
#pragma once
#include <algorithm>
#include <array>
#include <ctime>
#include <string>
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

}

namespace first_layer {
// i<j. Pair labels with bit i=1,j=0 to labels with those bits exchanged.
template<class T>
T interchange(T y,int i,int j){
    int shift=(1<<j)-(1<<i);
    T changed=(y^(y>>shift))&~T(wide_low[i])&T(wide_low[j]);
    return y^changed^(changed<<shift);
}
// Every returned mask is obtained only by coordinate permutations and
// bit flips. Ties can leave repeated representatives. They affect cost only.
template<class T,int n>
T orient(T S,T inner,T end,const array<int,n>& count) {
    struct Key {
        int e, imbalance, middle, terminal, axis;
        bool operator<(const Key& b)const{
            if(e!=b.e)return e<b.e;
            if(imbalance!=b.imbalance)return imbalance<b.imbalance;
            if(middle!=b.middle)return middle<b.middle;
            if(terminal!=b.terminal)return terminal<b.terminal;
            return axis<b.axis;
        }
        bool tied(const Key& b)const{
            return e==b.e && imbalance==b.imbalance && middle==b.middle && terminal==b.terminal;
        }
    };
    array<Key,n> p;
    int translation=0;
    int v=size(S),mid=size(inner),last=size(end);
    for(int i=0;i<n;i++){
        T mask=T(wide_low[i]);
        int a=2*size(S&mask)-v,b=2*size(inner&mask)-mid,c=2*size(end&mask)-last;
        if(a<0 || (!a && b<0) || (!a && !b && c<0)){
            translation|=1<<i;
            a=-a;b=-b;c=-c;
        }
        p[i]={count[i],a,b,c,i};
    }
    std::sort(p.begin(),p.end());
    int perm[n];
    for(int i=0;i<n;i++)perm[p[i].axis]=1<<i;
    int lo[16],hi[1<<(n-4)];lo[0]=hi[0]=0;
    for(int i=1;i<16;i++)lo[i]=lo[i&(i-1)]|perm[first(U(i))];
    for(int i=1;i<(1<<(n-4));i++)hi[i]=hi[i&(i-1)]|perm[first(U(i))+4];
    T Y=0;
    for(T z=S;z;z&=z-1){
        int x=first(z)^translation;
        Y|=T(1)<<(lo[x&15]|hi[x>>4]);
    }
    // Try a bounded number of individual flips and swaps within ties.
    for(int pass=0;pass<2;pass++){
        T old=Y;
        for(int i=0;i<n;i++){
            T m=T(wide_low[i]);int step=1<<i;
            if(!p[i].imbalance && !p[i].middle && !p[i].terminal)
                Y=min(Y,((Y&m)<<step)|((Y&~m)>>step));
            for(int j=i+1;j<n && p[i].tied(p[j]);j++){
                Y=min(Y,interchange(Y,i,j));
            }
        }
        if(old==Y)break;
    }
    return Y;
}
W align(W a,const array<int,7>& c){
    W inner=0,once=0;
    for(int i=0;i<7;i++){
        W ns=a&flip(a,i);
        inner|=once&ns;once|=ns;
    }
    return orient<W,7>(a,inner,once^inner,c);
}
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
}
// Exact complement profiles over all 35 choices of three and all 35
// choices of four axes. A coordinate permutation sends a chosen set to
// the lowest bits. Sum the maximum edge counts on those parallel faces.
namespace profiles {
struct Axes{
    int dim, mask, p[3],q[3],count;
};
std::vector<Axes> catalogued;
unsigned char best3[256];
void setup(){
    for(U mask=0;mask<256;mask++){
        U inner;
        int e=0;
        if(forest(mask,adj[3],inner)){
            for(int i=0;i<3;i++)e+=edges(mask,i);
        }else for(U z=mask;z;z&=z-1)e=max(e,int(best3[mask^(z&-z)]));
        best3[mask]=e;
    }
    for(int dim:{4,3})for(int mask=0;mask<128;mask++)if(size(U(mask))==dim){
        Axes a{};a.dim=dim;a.mask=mask;
        int miss=0,take=0;
        for(int i=0;i<dim;i++)if(!(mask&(1<<i)))a.p[miss++]=i;
        for(int i=dim;i<7;i++)if(mask&(1<<i))a.q[take++]=i;
        require(take==miss && take<=3,"wrong profile permutation");
        a.count=take;
        catalogued.push_back(a);
    }
    require(catalogued.size()==70,"missing axis set");
}
int cap(W a,const array<int,7>& counts,int hi,int lo){
    for(auto& x:catalogued){
        int need=(x.dim-1)*hi;
        int score=0;
        for(int j=x.mask;j;j&=j-1)score+=counts[first(U(j))];
        if(score>=need)continue;
        W H=~a;
        for(int i=0;i<x.count;i++)H=first_layer::interchange(H,x.p[i],x.q[i]);
        if(x.dim==4)for(int j=0;j<8;j++)score+=best4[U(H>>(j*16))&65535];
        else for(int j=0;j<16;j++)score+=best3[U(H>>(j*8))&255];
        hi=min(hi,score/(x.dim-1));
        if(hi<lo)break;
    }
    return hi;
}
}
// Direct Q6 construction. The preceding catalogue
// has already populated all Q4 masks and Q5 layers of sizes 13 to 16.
namespace direct28 {
void run(){
    std::set<U> left[17];
    for(int v=14;v<=16;v++)for(auto a:five[v])left[v].insert(normal<U,5>(a.s));
    for(int k=4;k<=8;k++)for(auto l:four[k])for(auto r:four[12-k]){
        if((l.inner&r.s) || (l.s&r.inner))continue;
        U s=U(l.s)|(U(r.s)<<16),inside;
        if(forest(s,adj[5],inside))five[12].push_back({uint32_t(s),uint32_t(inside)});
    }
    int maximum=18;
    for(int l=14;l<=16;l++)for(U a:left[l]){
        U inner;
        require(forest(a,adj[5],inner),"Q5 orientation");
        for(auto b:five[28-l]){
            if((inner&b.s)||(a&b.inner))continue;
            U s=a|(U(b.s)<<32),center;
            int e=0;
            for(int i=0;i<6;i++)e+=edges(s,i);
            if(e<19 || !forest(s,adj[6],center))continue;
            maximum=max(maximum,e);
            six[28].insert(normal<U,6>(s));
        }
    }
    max6[28]=maximum;
    cout<<"Q6 v=28 e>=19 direct classes="<<six[28].size()<<" maxe="<<maximum
        <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
}
}
namespace extension {
std::set<W> layers;
constexpr int need=99,quota=2;
// Largest t obeying incidence and direction bounds. If the sizes
// are equal, order by internal edge count.
int allowed(int b,int e,int t){
    int f=b-max(1,(t+1)/2);
    return b==56 ? min(e,f) : f;
}
int upper(const array<int,7>& c,int d,int e){
    auto copy=c;
    std::sort(copy.begin(),copy.end());
    int t=split_cap(copy,d,13);
    while(7*t>e+allowed(48+d,e,t))--t;
    return t;
}
int profile(W a,int t){
    int cap=0;
    for(int i=0;i<4;i++)cap+=edges(a,i);
    for(int j=0;j<8;j++)cap+=best4[(~a>>(16*j))&65535];
    return min(t,cap/3);
}
struct Layer {
    U L;
    int h,d,u,max_u,eL,eMin;
    array<int,6> a;
    U const* nb=adj[6];
    int otherCap;
    U emitted=0,retained=0,nodes=0,considered=0,prechecked=0,fails=0,joins=0;
    void finish(U R){
        ++emitted;
        array<int,7> c;
        int e=u;
        for(int i=0;i<6;i++){
            c[i]=a[i]+edges(R,i);
            if(c[i]<u)return;
            e+=c[i];
        }
        if(e<eMin || (size(L)==28 && e-u-eL>eL))return;
        c[6]=u;
        int hi=upper(c,d,e);
        if(d<8 && e+hi+allowed(48+d,e,hi)<need)return;
        W S=L|(W(R)<<64), inner;
        if(!forest(S,full_adj,inner))return;
        W once=0,other=0;
        for(int i=0;i<7;i++)once|=flip(S,i)&S;
        W end=once^inner;
        for(int i=0;i<7;i++)other|=flip(end,i);
        int small=size(S^once)+size(end&other)/2;
        if(d<8 && small>hi+quota)return;
        W norm=first_layer::orient<W,7>(S,inner,end,c);
        hi=profile(norm,hi);
        if(d<8 && (small>hi+quota || e+hi+allowed(48+d,e,hi)<need))return;
        ++retained;
        layers.insert(norm);
    }
    // R still has k excess vertices. Count directional and parity
    // capacities before branching on a star or any free deletion.
    void thin(U R,U del,int k){
        ++nodes;
        if(size(del)<k)return;
        if(!k){finish(R);return;}
        int e=u+eL;
        U seen=0,twice=0,high=0;
        for(int i=0;i<6;i++){
            auto m=low[i];
            U z=(R&(R>>(1<<i)))&m;
            int c=size(z);
            if(a[i]+c<u)return;
            e+=c;
            z|=z<<(1<<i);
            high|=twice&z;twice|=seen&z;seen|=z;
        }
        if(e<eMin)return;
        // Every crossing uses one place. For a required e' incidences
        // in a colour, at least ceil(e'/2) vertices and at least
        // e'−(#two-place vertices) are necessary there.
        int demand=max(eMin-u-eL,6*u-eL);
        U two=twice&~L;
        if(size(seen&U(EVEN))+size(two&U(EVEN))<demand ||
           size(seen&~U(EVEN))+size(two&~U(EVEN))<demand)return;
        int half=(demand+1)/2;
        if(max(half,demand-size(two&U(EVEN)))+max(half,demand-size(two&~U(EVEN)))>size(R)-k)return;
        if(high){
            U bad=high&-high,ns=nb[first(high)]&R;
            for(int i=0;i<3;i++){bad|=ns&-ns;ns&=ns-1;}
            for(U z=bad&del;z;z&=z-1){
                U x=z&-z;
                del^=x;
                thin(R^x,del,k-1);
            }
            return;
        }
        while(size(del)>=k){
            U x=del&-del;
            del^=x;
            if(e-size(nb[first(x)]&R)>=eMin)thin(R^x,del,k-1);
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

    // Among at most three further deletions there must be a degree-two
    // subset of the free complement. We only test a relaxation.
    bool freePossible(U s,int spare,int limit){
        ++prechecked;
        U once=0,twice=0,high=0;
        int paid=0;
        for(int i=0;i<6;i++){
            U z=s&(s>>(1<<i))&low[i];
            paid+=max(0,u-a[i]-size(z));
            z|=z<<(1<<i);
            high|=twice&z;twice|=once&z;once|=z;
        }
        if(paid>limit)return false;
        int floor=max(eMin-u,6*u)-eL-limit;
        if(size(once&U(EVEN))+size(twice&U(EVEN))<floor ||
           size(once&~U(EVEN))+size(twice&~U(EVEN))<floor)return false;
        if(!high)return true;
        if(!spare)return false;
        U star=high&-high, near=nb[first(high)]&s;
        for(int k=0;k<3;k++){star|=near&-near;near&=near-1;}
        for(U z=star;z;z&=z-1)if(freePossible(s^(z&-z),spare-1,limit))return true;
        return false;
    }
    void choose(U j,U pool,U near,U single){
        ++considered;
        int m=size(j),cost=size(near);
        if(cost>d+max_u+m)return;
        // Only crossings having a singly touched outside neighbour
        // can retain one such vertex. Every other contact costs >=2.
        int sources=0;
        for(U z=j;z;z&=z-1)sources+=bool(nb[first(z)]&single);
        int contactsCap=(m+sources)/2;
        if(cost>d+max_u+contactsCap)return;
        int spare=d+m+contactsCap-cost;
        if(eL+m+otherCap>=eMin && spare>=0){
            u=m;
            if(spare>3 || freePossible(~(L|near),spare,2*contactsCap)){
                ++joins;
                contacts(j,j,0,0);
            }else ++fails;
        }
        if(m>=max_u)return;
        while(pool){
            U x=pool&-pool,all=nb[first(x)],added=all&~L;
            pool^=x;
            choose(j|x,pool&~all,near|added,(single&~added)|(added&~near));
        }
    }
    void run(U s,int deficit,int minimum){
        L=s; h=32-size(L); d=deficit; eL=0; eMin=minimum;
        for(int i=0;i<6;i++){a[i]=edges(L,i);eL+=a[i];}
        require(std::is_sorted(a.begin(),a.end()),"Q6 order");
        otherCap=max6[32-d+h];
        if(size(L)==28)
            otherCap=min(otherCap,eL);
        max_u=split_cap(a,h,(eL+otherCap)/6);
        if(eL+max_u+otherCap<eMin)return;
        U inner;
        require(forest(L,nb,inner),"bad Q6 forest");
        choose(0,L^inner,0,0);
    }
};
int minimum(int d){
    int best=100,b=48+d;
    for(int e=0;e<64;e++)for(int t=0;t<=13;t++){
        int f=allowed(b,e,t);
        if(e+f+t>=need && e+f>=7*t)best=min(best,e);
    }
    return best;
}
}
