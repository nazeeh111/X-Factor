// Independent audit for packet 2e1a8d13133619f792843d606ee1fe35008cd9854d948dc6dc0d3a7bc42922c5.
// This program does not include or read the submitted verifier or its output.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <fstream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using M = uint64_t;
using H = __uint128_t;
void check(bool yes, const char* what) { if (!yes) throw runtime_error(what); }
template<class T> T one(int x) { return T(1) << x; }
template<class T> int card(T x) {
    int n = __builtin_popcountll(M(x));
    if constexpr (sizeof(T)>8) n += __builtin_popcountll(M(x>>64));
    return n;
}
template<class T> int take(T& bits) {
    int x;
    if constexpr (sizeof(T)>8) x = M(bits) ? __builtin_ctzll(M(bits)) : 64+__builtin_ctzll(M(bits>>64));
    else x = __builtin_ctzll(bits);
    bits &= bits-1;
    return x;
}
template<class T, int n> struct Cube {
    static constexpr int V = 1<<n;
    static_assert(V<=8*sizeof(T));
    T adj[V] = {}, side[n] = {}, even = 0, all = 0;
    Cube() {
        for(int x=0; x<V; ++x) {
            T b=one<T>(x);
            all |= b;
            if(card(x)%2==0) even |= b;
            for(int i=0;i<n;i++) {
                adj[x] |= one<T>(x^(1<<i));
                if(x&(1<<i)) side[i] |= b;
            }
        }
    }
    T flip(T s,int i) const {
        return ((s&side[i])>>(1<<i)) | ((s&~side[i])<<(1<<i));
    }
    int used(T s,int i) const {
        return card((s&side[i]) & (s<<(1<<i)));
    }
    int count(T s) const {
        int e=0;
        for(int i=0;i<n;++i) e+=used(s,i);
        return e;
    }
    // Discover entire connected components, accepting precisely trees of degree <=2.
    bool ok(T s) const {
        T todo=s;
        while(todo) {
            T frontier=one<T>(take(todo));
            int vertices=0, twice=0;
            while(frontier) {
                T near=adj[take(frontier)] & s;
                int deg=card(near);
                if(deg>2) return false;
                twice+=deg;
                ++vertices;
                frontier |= near & todo;
                todo &= ~near;
            }
            if(twice!=2*(vertices-1)) return false;
        }
        return true;
    }
    // Fixed coordinate order by (layer imbalance, direction count).
    // Enumerate permutations via recursion and translations via a subset table.
    T canonical(T s) const {
        int order[n], key[n];
        for(int i=0;i<n;++i)
            key[i]=V*abs(2*card(side[i]&s)-card(s))+used(s,i);
        T best=0;
        auto visit = [&](auto&& self,int at,int pool)->void {
            if(pool) {
                int least=100000;
                for(int i=0;i<n;i++) if(pool&(1<<i)) least=min(least,key[i]);
                for(int i=0;i<n;i++) if((pool&(1<<i)) && key[i]==least) {
                    order[i]=at;
                    self(self,at+1,pool-(1<<i));
                }
                return;
            }
            int perm[V];
            T orbit[V];
            orbit[0]=0; perm[0]=0;
            for(int x=1;x<V;++x)
                perm[x]=perm[x&(x-1)] | (1<<order[__builtin_ctz(x)]);
            for(T p=s;p;) orbit[0] |= one<T>(perm[take(p)]);
            for(int x=1;x<V;++x) orbit[x]=flip(orbit[x&(x-1)],__builtin_ctz(x));
            for(T t:orbit) if(t>best) best=t;
        };
        visit(visit,0,V-1);
        return best;
    }
};
Cube<M,3> q3; Cube<M,4> q4; Cube<M,5> q5; Cube<M,6> q6; Cube<H,7> q7;
template<int n> void corners(const Cube<M,n>& c) {
    int v=c.V, m=1<<v, maxv=0, valid=0, neg=0;
    M pairs=0;
    vector<int> good(m,-1);
    for(int s=0;s<m;++s) if(c.ok(M(s))) {
        ++valid; maxv=max(maxv,card(s)); good[s]=c.count(s);
    }
    for(int p=0;p<m;++p) if(good[p]>=0) {
        int outside=(m-1)^p;
        int rhs=2*good[p]+v-2*card(p);
        for(int r=outside;; r=(r-1)&outside) {
            if(good[r]>=0) {
                ++pairs; neg+=2*card(p)>v;
                check(good[r]<=rhs,"disjoint complement inequality");
            }
            if(!r) break;
        }
    }
    cout<<"Q"<<n<<" masks="<<m<<" forests="<<valid<<" maxv="<<maxv
        <<" disjoint pairs="<<pairs<<" pairs with negative deficit="<<neg<<endl;
    if(n==4) check(maxv==8,"Q4 half cap");
}
// Construct one colour class. Odd vertices of excessive degree drop out as
// their even neighbours are added. Grow an admissible subset of what remains.
template<int n> struct Parity {
    const Cube<M,n>& c;
    int need,cap, root, top;
    M regular[33] = {}, nodes=0;
    set<M> classes[33];
    Parity(const Cube<M,n>& cube,int minv): c(cube), need(minv), cap(cube.V/2) {}
    void record(M s) {
        if(!c.ok(s)) return;
        ++regular[card(s)];
        if(n==6) classes[card(s)].insert(c.canonical(s));
    }
    void odd(M s,M available,M ones,M twos,int limit) {
        int v=card(s);
        if(v>=need) record(s);
        if(v==limit) return;
        while(available && v+card(available)>=need) {
            int x=take(available);
            M near=c.adj[x]&s;
            if(!(near&twos))
                odd(s|one<M>(x),available,ones|near,twos|(ones&near),limit);
        }
    }
    void even(M chosen,M rest,M avail,M seen,M twice) {
        int k=card(chosen);
        if(k+card(rest)+card(avail)<need || (n==6 && 2*(k+card(rest))<need)) return;
        ++nodes;
        if(k+card(avail)>=need) {
            if(n==5) odd(chosen,avail,0,0,cap);
            else if(k*2>=need) {
                check(avail&one<M>(root),"forced odd absent");
                odd(chosen|one<M>(root),avail^one<M>(root),c.adj[root]&chosen,0,min(cap,2*k));
            }
        }
        while(rest && k+card(rest)+card(avail)>=need) {
            int x=take(rest);
            M near=c.adj[x];
            M ban=near & (top==2? twice : top==1? seen : c.all);
            even(chosen|one<M>(x),rest,avail&~ban,seen|near,twice|(seen&near));
        }
    }
    void run() {
        if(n==5) {
            top=2; root=-1;
            even(0,c.even,c.all^c.even,0,0);
        } else {
            // Take even majority (a bit flip exchanges the two colours).
            // If odd is empty at most three even positions may be absent.
            record(c.even);
            auto holes=[&](auto&& self,M e,M may)->void {
                if(card(e)==need) return;
                while(may) {
                    M f=e^one<M>(take(may));
                    record(f);
                    self(self,f,may);
                }
            };
            holes(holes,c.even,c.even);
            // Anchor a maximum-degree occupied odd vertex at binary 1.
            for(top=0;top<=2;++top) {
                root=1;
                M star=c.adj[root], forced=0, seen=0, twice=0, avail=c.all^c.even;
                for(int i=0;i<top;++i) {
                    int x=take(star);
                    forced|=one<M>(x);
                    twice|=seen&c.adj[x]; seen|=c.adj[x];
                }
                even(forced,c.even&~c.adj[root],avail,seen,twice);
                cout<<"Q6 max odd degree="<<top<<" cumulative even nodes="<<nodes<<endl;
            }
        }
        for(int v=need;v<=cap;++v) {
            cout<<"Q"<<n<<" size="<<v<<(n==5?" labelled=":" rooted=")<<regular[v];
            if(n==6) {
                int mx=0;
                for(M s:classes[v]) {
                    check(c.ok(s)&&card(s)==v,"bad Q6 representative");
                    mx=max(mx,c.count(s));
                }
                cout<<" orbits="<<classes[v].size()<<" maxe="<<mx;
            }
            cout<<endl;
        }
    }
};
Parity<5> p5(q5,13);
Parity<6> p6(q6,29);
void small() {
    check(q4.ok(1|2|8|one<M>(15)), "positive path plus isolate");
    check(!q4.ok(15),"4-cycle");
    check(!q4.ok(1|2|4|16),"3-star");
    check(!q4.ok(15|one<M>(15)),"cycle plus isolate");
    corners(q3); corners(q4); p5.run(); p6.run();
}
namespace challenge {
// For every possible size of the other layer, and every possible number
// of edges in it, tabulate the minimum edges the dense layer needs.
// A split of a forest on at most 128 vertices uses at most floor(127/8).
int lower[65][16], low[65], best6[33];
void bounds() {
    for(int a=57;a<=64;++a) {
        low[a]=49; // an exception to the separate Q7 claim is always relevant
        for(int t=0;t<=15;t++) {
            int& l=lower[a][t];
            l=1000;
            for(int b=115-a;b<=a;b++) for(int f=0;f<b;f++) {
                if(2*f+t>2*b || (b>=57 && f>=49)) continue;
                l=min(l,max(102-t-f,7*t-f));
            }
            low[a]=min(low[a],l);
        }
        cout<<"edge floor A("<<a<<")="<<low[a]<<endl;
    }
    for(int v=1;v<=32;v++) {
        if(v<29) best6[v]=v-1;
        else for(M x:p6.classes[v]) best6[v]=max(best6[v],q6.count(x));
    }
}
// This test ignores the 3/4-face inequalities in the submitted code.
// Widths satisfying those inequalities are also recorded for comparison.
pair<int,int> widths(H A) {
    int a=card(A), e=q7.count(A);
    int dir[7], freecount[7];
    for(int i=0;i<7;i++) {
        dir[i]=q7.used(A,i);
        freecount[i]=q7.used(~A,i);
    }
    int all=0;
    for(int t=0;t<=15;t++) if(e>=lower[a][t]) {
        int paid=0;
        for(int i=0;i<7;++i) paid+=max(0,t-dir[i]-freecount[i]);
        if(paid<=t) all|=1<<t;
    }
    // Comparison only. No decision in the proof uses 'strict'.
    int strict=all;
    if(all) {
        sort(dir,dir+7);
        int s=dir[0]+dir[1]+dir[2];
        for(int t=0;t<=15;t++)
            if(2*t>3*s+2*(64-a) || 3*t>3*(s+dir[3])+2*(64-a))
                strict&=~(1<<t);
    }
    return {all,strict};
}
set<H> sample[65];
struct Layer {
    M L;
    int a, el, r, u, minimum, dirs[6];
    M checked=0, trees=0, accepted=0, wanted=0, intersection=0, complete=0;
    void emit(M R) {
        int e=q6.count(R);
        if(e<minimum) return;
        for(int i=0;i<6;i++) if(dirs[i]+q6.used(R,i)<u) return;
        ++checked;
        H S=(H(L)<<64)+R;
        check(card(S)==a && card(L&R)==u && q7.count(S)==el+u+e,"layer reconstruction");
        if(!q7.ok(S)) return;
        ++trees;
        if(el+u+e>=49) {
            cerr<<"Q7 counterexample L="<<L<<" R="<<R<<" edges="<<el+u+e<<endl;
            throw runtime_error("Q7 exception");
        }
        auto [all,strict]=widths(S);
        if(!all) return;
        ++accepted;
        if(strict) ++wanted;
        sample[a].insert(q7.canonical(S));
    }
    // No cardinality-preserving supersets left: choose the remaining
    // omissions among optional vertices, using inclusion/exclusion.
    void trim(M s,M optional,int remove,int e) {
        if(e<minimum || card(optional)<remove) return;
        if(remove==0) { emit(s); return; }
        while(card(optional)>=remove) {
            int z=take(optional);
            trim(s^one<M>(z),optional,remove-1,e-card(q6.adj[z]&s));
        }
    }
    // At an overloaded vertex either omit it or decide exactly which
    // neighbours survive. A retained crossing has capacity one.
    void extend(M s,M fixed) {
        ++complete;
        if(card(s)<r || card(fixed)>r) return;
        if(card(s)==r) { emit(s); return; }
        if(card(fixed)==r) { emit(fixed); return; }
        int e=0;
        for(int i=0;i<6;i++) {
            int q=q6.used(s,i);
            if(q+dirs[i]<u) return;
            e+=q;
        }
        if(e<minimum) return;
        int worst=0, pivot=-1, room=-1;
        for(M v=s;v;) {
            int x=take(v), cap=(L&one<M>(x))?1:2;
            M neighbours=q6.adj[x]&s;
            int excess=card(neighbours)-cap;
            if(excess<=0) continue;
            int score=excess+((fixed&one<M>(x))?8:0);
            if(score>worst) {
                worst=score; pivot=x;
                room=cap-card(neighbours&fixed);
            }
        }
        if(pivot<0) { trim(s,s&~fixed,card(s)-r,e); return; }
        M v=one<M>(pivot), options=q6.adj[pivot]&s&~fixed;
        if(!(v&fixed)) extend(s^v,fixed);
        if(room<0 || card(s)-card(options)+room<r) return;
        for(M pick=options;;pick=(pick-1)&options) {
            if(card(pick)<=room) extend((s^options)|pick,fixed|pick|v);
            if(pick==0) break;
        }
    }
    // 'unseen' consists of complement vertices not adjacent to any
    // selected crossing. Each selected crossing permits at most one
    // additional complement vertex outside this set.
    void cross(M fixed,M choices,M unseen,int bound) {
        ++intersection;
        int m=card(fixed);
        if(card(unseen)+m+bound<r) return;
        if(card(unseen)+2*m>=r && el+m+best6[r]>=low[a]) {
            u=m;
            minimum=max(low[a]-el-u,6*u-el);
            extend((~L)|fixed,fixed);
        }
        if(m==bound) return;
        while(choices) {
            int x=take(choices);
            if(!(q6.adj[x]&fixed))
                cross(fixed|one<M>(x),choices,unseen&~q6.adj[x],bound);
        }
    }
    void run(int size) {
        a=size;
        for(int k=(a+1)/2;k<=32;k++) for(M x:p6.classes[k]) {
            L=x; r=a-k; el=q6.count(L);
            int maxu=(el+best6[r])/6;
            if(el+maxu+best6[r]<low[a]) continue;
            M feasible=0;
            for(M y=L;y;) {
                int i=take(y);
                if(card(L&q6.adj[i])<2) feasible|=one<M>(i);
            }
            for(int i=0;i<6;i++) dirs[i]=q6.used(L,i);
            // At most u edges can meet the u crossings in R. Test the
            // possible widths directly against the full complement.
            while(maxu>0) {
                int paid=0;
                for(int i=0;i<6;i++) paid+=max(0,maxu-dirs[i]-q6.used(~L,i));
                if(paid<=maxu) break;
                --maxu;
            }
            cross(0,feasible,~L,maxu);
        }
        int strict=0;
        for(H S:sample[a]) {
            check(q7.ok(S) && card(S)==a,"bad Q7 representative");
            strict+=widths(S).second!=0;
        }
        cout<<"Q7 size="<<a<<" cross_nodes="<<intersection<<" extension_nodes="<<complete
            <<" leaf_tests="<<checked<<" valid="<<trees<<" screened="<<accepted
            <<" classes="<<sample[a].size()<<" frozen_screen="<<wanted
            <<" frozen_classes="<<strict<<endl;
    }
};
void seven() {
    bounds();
    for(int size=64;size>=57;--size) Layer{}.run(size);
    cout<<"Finished Q7 proof. No exception at >=57 vertices and >=49 edges."<<endl;
}
}
namespace challenge {
// Each sum in 'supply' upper bounds the edge count of any induced
// degree-two subset by counting incidences on just one parity class.
int supply(H s,H& high) {
    H once=0,twice=0;
    high=0;
    for(int i=0;i<7;++i) {
        H neighbour=s&q7.flip(s,i);
        high|=twice&neighbour;
        twice|=once&neighbour;
        once|=neighbour;
    }
    return min(card(once&q7.even)+card(twice&q7.even),
               card(once&~q7.even)+card(twice&~q7.even));
}
struct Trial {
    H A, outside, usable, isolated, available;
    int e, a, t, objective, floorv, terms[7];
    M nodes=0, leaves=0, tried=0, solves=0;
    // Binary assignments to vertices. Only delete/keep an undecided
    // vertex in an overloaded closed neighbourhood. Relax acyclicity.
    bool arbitrary(H s,H kept,int v,int b) {
        ++solves;
        if(card(s)<v) return false;
        H high;
        if(supply(s,high)<b) return false;
        if(!high) return true;
        int x=take(high);
        H p=(q7.adj[x]|one<H>(x)) & s & ~kept;
        if(!p) return false;
        H y=(kept&one<H>(x))?one<H>(take(p)):one<H>(x);
        return arbitrary(s^y,kept,v,b) || arbitrary(s,kept|y,v,b);
    }
    // N is the external neighbourhood of m chosen crossings. A single
    // is adjacent to exactly one of them. Using two contacts at the
    // same crossing is impossible; double contacts have no residual
    // degree to contribute towards edges within the complement.
    bool dfs(H pool,H N,H single,int m,int force) {
        ++nodes;
        int k=t-m;
        if(card(pool)<k || force>k || force>card(pool&isolated)) return false;
        H U=outside^N;
        int contacts=min(m,(m+card(single))/2);
        int v=floorv-a-t-contacts;
        if(card(U)<v) return false;
        if(k==0) ++leaves;
        if(k==0 || m>=5) {
            int extra=t+min(m,card(single&usable));
            int need=objective-e-t-extra;
            H high;
            if(supply(U,high)<need) return false;
            int pay=0;
            for(int i=0;i<7;i++) pay+=max(0,t-terms[i]-q7.used(U,i));
            if(pay>extra) return false;
            if(k==0) {
                ++tried;
                return arbitrary(U,0,v,need);
            }
        }
        // Try possible next elements in a fixed order, front-loading
        // isolates. No candidate-by-candidate neighbourhood prefilter.
        while(card(pool)>=k && force<=card(pool&isolated)) {
            H group=(pool&isolated)?(pool&isolated):pool;
            int x=take(group);
            H b=one<H>(x), added=q7.adj[x]&outside;
            pool^=b;
            int f=max(0,force-int(bool(isolated&b)));
            if(dfs(pool&~q7.adj[x],N|added,(single&~added)|(added&~N),m+1,f))
                return true;
        }
        return false;
    }
    void prepare(H s) {
        A=s; a=card(A); e=q7.count(A);
        outside=~A; usable=isolated=available=0;
        for(H x=A;x;) {
            int i=take(x), d=card(q7.adj[i]&A);
            if(d==0) isolated|=one<H>(i);
            if(d<=1) available|=one<H>(i);
        }
        for(H x=outside;x;) {
            int i=take(x);
            if(q7.adj[i]&outside) usable|=one<H>(i);
        }
        for(int i=0;i<7;++i) terms[i]=q7.used(A,i);
    }
    bool run(int width,int target=102,int minv=115) {
        t=width; objective=target; floorv=minv;
        return dfs(available,0,0,0,max(0,card(isolated)-2));
    }
};
void eight() {
    for(int a=64;a>=58;--a) {
        Trial test;
        M work=0, strict=0;
        for(H x:sample[a]) {
            test.prepare(x);
            auto [all,matched]=widths(x);
            for(int t=0;t<=15;++t) if(all&(1<<t)) {
                ++work;
                if((matched&(1<<t)) && card(test.isolated)<=t+2) ++strict;
                if(test.run(t)) {
                    cerr<<"Unresolved A="<<M(x>>64)<<" "<<M(x)<<" width="<<t<<endl;
                    throw runtime_error("unresolved relaxation");
                }
            }
        }
        cout<<"Q8 sizeA="<<a<<" widths="<<work<<" frozen_widths="<<strict
            <<" nodes="<<test.nodes<<" leaves="<<test.leaves
            <<" residuals="<<test.tried<<" binary_nodes="<<test.solves<<endl;
    }
    cout<<"Independent search exhausted Q8 (vertices>=115, edges>=102, isolates<=2)."<<endl;
}
void controls() {
    // A real degree-two forest on all 128 permitted Q8 positions.
    // Complementary Q4 layers repeated in alternating order give disjoint
    // components across all four appended coordinates.
    for(M x=0;x<=q4.all;++x) {
        M y=q4.all^x;
        if(card(x)!=8 || q4.count(x)!=6 || q4.count(y)!=6 || !q4.ok(x) || !q4.ok(y)) continue;
        bool isolate=false;
        for(int i=0;i<16;i++) if(!(q4.adj[i]&((x&one<M>(i))?x:y))) isolate=true;
        if(isolate) continue;
        H A=0;
        for(int i=0;i<8;i++) A|=H((card(i)&1)?x:y)<<(16*i);
        check(q7.ok(A)&&q7.ok(~A)&&q7.count(A)==48&&q7.count(~A)==48,"Q8 control layers");
        Trial ctrl;
        ctrl.prepare(A);
        check(ctrl.run(0,96,128),"lost real Q8 control");
        check(!ctrl.run(0,97,128),"spurious extra edge at width zero");
        cout<<"Q8 control Q4 masks="<<x<<","<<y<<" v=128, t=0: accepts 96, excludes 97"<<endl;
        return;
    }
    throw runtime_error("no positive control found");
}
}

namespace challenge {
// A nonzero-width real instance. Check every Q8 edge directly with
// union-find before passing the two layers to the relaxation.
void positive_width() {
    H A=(H(0x1be4e41be41b1be4ULL)<<64)|0xe41b1be41be4e403ULL;
    H B=(H(0xe41b1be41be4c413ULL)<<64)|0x1be4c413e40b2918ULL;
    auto present=[&](int x){ return bool((x>=128?B:A)&one<H>(x&127)); };
    int parent[256], freq[8]={}, v=0, e=0, iso=0;
    iota(parent,parent+256,0);
    auto root=[&](int x) { while(parent[x]!=x) x=parent[x]; return x; };
    for(int x=0;x<256;x++) if(present(x)) {
        ++v;
        int degree=0;
        for(int i=0;i<8;++i) {
            int y=x^(1<<i);
            if(!present(y)) continue;
            ++degree;
            if(y>x) {
                int p=root(x), q=root(y);
                check(p!=q,"positive-width cycle");
                parent[p]=q;
                ++freq[i]; ++e;
            }
        }
        check(degree<=2,"positive-width degree");
        iso+=degree==0;
    }
    check(v==118&&e==89&&iso==1&&*min_element(freq,freq+8)==1&&
          (A&B)==one<H>(13),"nonzero crossing fixture");
    check(sample[62].count(q7.canonical(A))!=0,"missed Q7 positive layer");
    check(widths(A).first&2,"missed Q7 positive width");
    Trial ctrl;
    ctrl.prepare(A);
    check(ctrl.run(1,e,v) && ctrl.dfs(A&B,0,0,0,0),"lost actual crossing");
    check(!ctrl.run(1,102,115),"unexpected extension of control");
    cout<<"Q8 positive v="<<v<<" e="<<e<<" isolates="<<iso<<" frequencies";
    for(int m:freq) cout<<" "<<m;
    cout<<", accepts true crossing, excludes target 102"<<endl;
}
void dump() {
    ofstream out("orbits.txt");
    check(bool(out),"open class output");
    for(int v=29;v<=32;v++) for(M s:p6.classes[v]) out<<6<<" "<<v<<" "<<0<<" "<<s<<"\n";
    for(int v=58;v<=64;v++) for(H s:sample[v]) if(widths(s).second)
        out<<7<<" "<<v<<" "<<M(s>>64)<<" "<<M(s)<<"\n";
    out.close();
    check(bool(out),"close class output");
}
}
#ifndef COMPARE_ONLY
int main(int argc,char** argv) {
    small();
    challenge::controls();
    challenge::seven();
    challenge::positive_width();
    if(argc==2 && string(argv[1])=="--export") challenge::dump();
    challenge::eight();
    return 0;
}
#endif
