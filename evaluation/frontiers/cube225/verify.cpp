// Exclude Q8 induced linear forests on 114 vertices, with <=2 isolates
// and >=101 edges. The proof and trust assumptions are in README.md.
// Steps through Q6 follow ../cube/verify.cpp. The Q7 screens differ.
// Compile with a 64-bit GCC or Clang and -std=c++17 -O3.
#include <algorithm>
#include <array>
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

constexpr int target=101; // Q8 exactly 114 vertices, <=2 isolates
constexpr int gap=14;
std::set<W> candidates[8];
U masks[8], checked[8];

// B has 50+d vertices. If 57, A is the side with at least as many edges.
int edge_limit(int d, int t) {
    int v=50+d;
    return d==7 ? 48 : v-max(1,(t+1)/2);
}
int upper_width(array<int,7> freq, int e, int d) {
    std::sort(freq.begin(),freq.end());
    int t=split_cap(freq,d,(e+(d==7? min(e,48):edge_limit(d,0)))/7);
    while (7*t>e+edge_limit(d,t)) --t;
    return t;
}
bool potential(int d, int e, int t) {
    int eb=d==7? min(e,48) : edge_limit(d,t);
    return 7*t<=e+eb && e+t+eb>=target;
}

// Search an opposite 6-face R for each possible denser L of A.
// j=L & R is the crossing set, u=|j| is the least direction count in A.
struct Seven {
    U L;
    int h, d, u, max_u, eL, eMin;
    array<int,6> a;
    U const* nb=adj[6];

    void finish(U R) {
        array<int,7> counts;
        int e=u;
        for (int i=0;i<6;++i) {
            counts[i]=a[i]+edges(R,i);
            if (counts[i]<u) return;
            e+=counts[i];
        }
        if (e<eMin) return;
        counts[6]=u;
        int t=upper_width(counts,e,d);
        if (e<=48 && (2*d>gap || !potential(d,e,t))) return;
        W S=L|(W(R)<<64), inner;
        if (!forest(S,full_adj,inner)) return;
        require(e<=48,"Q7 dense edge cap");
        ++masks[d];
        candidates[d].insert(normal<W,7>(S));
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
        // Need all e>=49 cases to prove the Q7 cap. Below 49, only cases
        // that could meet the Q8 target for some t are needed.
        eMin=49;
        if (2*d<=gap)
            for (int e=0;e<49;++e) for (int t=0;t<=e;++t)
                if (potential(d,e,t)) eMin=min(eMin,e);
        U inner;
        require(forest(L,nb,inner),"Q6 representative");
        if (eL+max_u+max6[32-d+h]>=eMin) choose(0,L^inner,0);
    }
};

void phase1() {
    init();
    catalog();
    Seven check;
    for (int d=0; d<=7; ++d) {
        for (int v=32; 2*(32-v)<=d; --v)
            for (auto L:six[v]) check.run(L,d);
        cout<<"Q7  v="<<64-d<<"  candidates="<<masks[d]
            <<"  orbits="<<candidates[d].size()<<std::endl;
    }
}

// Densest half in a least-used split. In a tie put the higher edge count first.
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

struct Eight {
    W A, ends, isolated, contacts, fixed_j, even, usable, alone;
    bool controls=false;
    int d,t,e,needed,high;
    array<int,7> counts;
    U subsets=0, compatible=0, leaves=0, residuals=0, tight=0, eligible=0;
    // Exact-size residual. At most one chosen single contact per crossing.
    bool allowed(W G,W saturated,int c,int use){
        if(use+2*c<needed)return false;
        W supply=0; int available=0,single=0;
        for(W left=contacts;left;left&=left-1){
            W adj=full_adj[first(left)];
            if (adj&saturated || size(adj&(G|fixed_j))>2) continue;
            W crosses=adj&fixed_j;
            if(size(crosses)==1) {supply|=crosses;single++;}
            ++available;
        }
        int k=min(available,(t+size(supply))/2);
        if(c>k)return false;
        ++eligible;
        if(controls)return true;
        cout<<"survivor A "<<U(A)<<" "<<U(A>>64)<<" J "<<U(fixed_j)<<" "<<U(fixed_j>>64)
            <<" G "<<U(G)<<" "<<U(G>>64)<<" c="<<c<<" single="<<single<<" edges="<<use<<std::endl;
        return true;
    }
    // cap sums degrees truncated at two on one parity class.
    // A surviving free set can be made smaller if budget remains.
    bool residual(W s,W del,int budget,int extra) {
        ++residuals;
        if (budget<0) return false;
        W once=0,twice=0,triple=0;
        for(int i=0;i<7;i++){
            W x=flip(s,i)&s;
            triple|=twice&x;twice|=once&x;once|=x;
        }
        int req=needed-extra;
        int cap=size(once&even)+size(twice&even);
        if(cap<req||size(once&~even)+size(twice&~even)<req)return false;
        W star=s;
        if(!triple){
            ++tight;
            int c=50+d-t-size(s);
            if(c>=0 && c<=t && allowed(s,twice,c,cap))return true;
        }else{
            W ns=full_adj[first(triple)]&s;
            star=triple&-triple;
            for(int i=0;i<3;i++){star|=ns&-ns;ns&=ns-1;}
        }
        if(!budget)return false;
        for(W z=star&del;z;z&=z-1){
            W x=z&-z;
            del^=x;
            if(residual(s^x,del,budget-1,extra))return true;
        }
        return false;
    }

    // Class j determines every outside contact in the opposite parity.
    struct Choice{ W j,n,inside; int extra; };
    using Bin=std::vector<Choice>;
    Bin bin[16][3][59];
    int cap[2][16],mincost[16][3],cut[2][16][3],save[2][16][3];
    int holes;
    W outside;
    // First enumerate the smaller parity, then join on size, omitted
    // isolates, and mandatory holes. N and the free sets are disjoint
    // across the two choices. Only the second call can reach a leaf.
    template<int side>
    bool visit(W j,W n,W inside,W single,W rest,int m,int miss){
        ++subsets;
        const int cover=size(n);
        if(cover>cut[side][m][miss])return false;
        if(cover<=save[side][m][miss]){
            const int contacts_cap=min(m,(m+size(single))/2);
            const int cost=cover-contacts_cap;
            if(cost<=cap[side][m]){
                int extra=min(m,size(single&usable));
                if constexpr(!side){
                    require(cost>=-15 && cost<=43,"profile");
                    bin[m][miss][cost+15].push_back({j,n,inside,extra});
                    mincost[m][miss]=min(mincost[m][miss],cost);
                }else{
                    const int r=t-m;
                    for(int a=0;a<=2-miss;a++){
                        for(int c=mincost[r][a];c<=holes-cost;++c){
                            require(c>=-15 && c<=43,"join index");
                            for(const Choice& z:bin[r][a][c+15]){
                                ++compatible;
                                if(z.j&inside)continue;
                                ++leaves;
                                W N=z.n|n;
                                W free=outside^N;
                                const int rem=holes-cost-c;
                                if(size(free&alone)+miss+a>rem+2)continue;
                                int limit=t+extra+z.extra;
                                int sum=0;
                                for(int i=0;i<7;i++)sum+=max(0,t-counts[i]-edges(free,i));
                                if(sum>limit)continue;
                                fixed_j=j|z.j; contacts=N;
                                if(residual(free,free,rem,limit))return true;
                            }
                        }
                    }
                }
            }
        }
        if(m==t)return false;
        while(rest){
            W x=rest&-rest;rest^=x;
            W all=full_adj[first(x)],add=all&outside;
            if(visit<side>(j|x,n|add,inside|(all&A),(single&~add)|(add&~n),rest,m+1,miss))return true;
        }
        return false;
    }
    template<int side>
    bool isolate(W j,W may,W rest,int missing) {
        if (size(j)<=t) {
            W n=0,one=0;
            for(W z=j;z;z&=z-1){
                W add=full_adj[first(z)];
                one=(one&~add)|(add&~n);
                n|=add;
            }
            if(visit<side>(j,n,0,one,rest,size(j),missing))return true;
        }
        if(missing<2)while(may){
            W x=may&-may;may^=x;
            if(isolate<side>(j^x,may,rest,missing+1))return true;
        }
        return false;
    }
    bool test(){
        require(t>=0&&t<=14,"width range");
        holes=gap+t;
        W p=even;
        if(size((ends|isolated)&p)>size((ends|isolated)&~p))p=~p;
        for(int m=0;m<=t;m++)for(int i=0;i<3;i++){
            for(int k=mincost[m][i];k<=43;k++) bin[m][i][k+15].clear();
            mincost[m][i]=100;
        }
        for(int h=0;h<2;h++){
            W side=h?~p:p;
            int available=size(outside&~side);
            for(int m=t;m>=0;m--){
                // Other parity needs enough vertices to pay for all B
                // edges there and for its own crossing incidences.
                int other=t-m;
                int least=(needed+other+1)/2;
                cap[h][m]=available+other-least;
                for(int o=0;o<3;o++){
                    int upper=cap[h][m]+m;
                    if(h){
                        int low=100;
                        for(int i=0;i<=2-o;i++)low=min(low,mincost[other][i]);
                        upper=min(upper,holes-low+m);
                    }
                    save[h][m][o]=upper;
                    cut[h][m][o]=m<t?max(upper,cut[h][m+1][o]):upper;
                }
            }
            W iso=isolated&side;
            if(!h)isolate<0>(iso,iso,ends&side,0);
            else if(isolate<1>(iso,iso,ends&side,0))return true;
        }
        return false;
    }
    Eight(){
        for(auto& v:mincost)for(auto& k:v)k=100;
        even=EVEN;
        for(U i=0;i<128;++i)require(((even>>i)&1)==(size(i)%2==0),"parity");
    }
    void prepare(W s){
        A=s;outside=~A;
        d=64-size(A);
        e=0;ends=isolated=usable=0;
        for(int i=0;i<7;i++){
            counts[i]=edges(A,i);e+=counts[i];
            usable|=flip(outside,i);
        }
        alone=outside&~usable;
        for(W z=A;z;z&=z-1){
            int k=size(full_adj[first(z)]&A);
            if(k==0)isolated|=z&-z;
            if(k==1)ends|=z&-z;
        }
    }
    void run(W s){
        prepare(s);
        require(57<=size(A) && size(A)<=64 && e<=48,"invalid first layer");
        require(std::is_sorted(counts.begin(),counts.end()),"Q7 normal form");
        high=upper_width(counts,e,d);
        // Exact complement profile on the first four directions.
        // See continuations C1 paper-15 and the discussion in README.md.
        int limit=counts[0]+counts[1]+counts[2]+counts[3];
        for(int q=0;q<8;q++)limit+=best4[unsigned((outside>>(16*q))&65535)];
        high=min(high,limit/3);
        for(t=max(0,size(isolated)-2);t<=high;++t)if(potential(d,e,t)){
            ++checked[d];needed=max(target-e-t,7*t-e);
            if(test()){
                cout<<"Unresolved A="<<U(A)<<","<<U(A>>64)<<" t="<<t<<" e="<<e<<"\n";
                throw std::runtime_error("surviving relaxation");
            }
        }
    }
};

void control(){
    // One genuine crossing, 59+55 vertices, 43+42+1 edges.
    // The independent graph check in controls.py also checks acyclicity.
    W a=W(16436761931553185795ULL)|(W(2009982142156315620ULL)<<64);
    W b=W(2009946923423442968ULL)|(W(16436761931553227795ULL)<<64);
    Eight trial;
    trial.controls=true;
    trial.prepare(a);
    trial.t=size(a&b);
    trial.needed=42;
    require(trial.e==43 && trial.t==1 && size(a)==59 && size(b)==55,"fixture");
    require(trial.test(),"rejected positive control");
    // The published fixed crossing fails even at the old relaxation's
    // most promising free set. Check the last contact screen by itself.
    W j=W(1585549643339530240ULL)|(W(18085402908819520ULL)<<64);
    W free=W(38421783154955816ULL)|(W(12178298543131736073ULL)<<64);
    W layer=W(10836058273164585109ULL)|(W(1612686237068002658ULL)<<64);
    trial.prepare(layer);
    trial.fixed_j=j;
    trial.t=size(j);
    trial.needed=101-trial.e-trial.t;
    trial.contacts=0;
    for(W z=j;z;z&=z-1) trial.contacts|=full_adj[first(z)]&~layer;
    W s=0;int twice=0;
    for(W z=free;z;z&=z-1){
        int k=size(full_adj[first(z)]&free);
        require(k<=2,"invalid boundary control");
        if(k==2)s|=z&-z;
        twice+=k;
    }
    require(size(free)==33 && trial.t==12 && twice/2+24>=trial.needed,"boundary test");
    require(!trial.allowed(free,s,12,twice/2),"accepted impossible contacts");
    cout<<"Q8 crossing controls passed."<<std::endl;
}
}
int main(){
    phase1();
    face_table();
    control();
    for (int d=0;d<=7;d++){
        Eight probe;
        for(auto layer:candidates[d])probe.run(layer);
        cout<<"Q8 vA="<<64-d<<" widths="<<checked[d]<<" subsets="<<probe.subsets
            <<" joins="<<probe.compatible<<" independent="<<probe.leaves
            <<" residual="<<probe.residuals<<" free="<<probe.tight
            <<" possible="<<probe.eligible<<std::endl;
    }
    cout<<"Verified: an induced Q8 linear forest on 114 vertices with <=2 isolates"
          " has at most 100 edges.\n";
}
