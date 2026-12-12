// Independent check of the 114-vertex lemma. Uses the older parity-based
// Q7 generator via -I evaluation/frontiers/cube/review. No input data.
// No dependence on the submitted verification program.
#define COMPARE_ONLY
#include "parity.cpp"
// Reconstruction of all relevant Q7 layers for a 114-vertex Q8 forest.
namespace rerun {
using namespace challenge;
void floors() {
    for (int a=57; a<=64; a++) {
        low[a]=49; // independent auxiliary claim, before any Q7 screens
        int b=114-a;
        for(int t=0;t<=15;t++) {
            int &l=lower[a][t];
            l=1000;
            for(int e=0;e<a;e++) for(int f=0;f<b;f++) {
                if(2*f+t>2*b || 2*e+t>2*a) continue;
                if(a==b && e<f) continue;
                if(e+f>=7*t && e+f+t>=101) l=min(l,e);
            }
            low[a]=min(low[a],l);
        }
        cout<<"Q7 edge floor v="<<a<<" min="<<low[a]<<endl;
    }
    for(int v=1;v<=32;v++) {
        if(v<29) best6[v]=v-1;
        else for(M x:p6.classes[v]) best6[v]=max(best6[v],q6.count(x));
    }
}

// Identify a vertex with its parity and low six bits. Across the bipartition
// its seven neighbours differ in the low six bits by 1,2,4,8,16,32 or 0.
M neigh[64];
void adjacency() {
    for(int x=0;x<64;x++) neigh[x]=q6.adj[x]|one<M>(x);
}
M fold(H s,int p) {
    H u=s&(p?~q7.even:q7.even);
    return M(u)|M(u>>64);
}
H lift(M u,int p) {
    return (H(u)|(H(u)<<64))&(p?~q7.even:q7.even);
}
struct Side {
    M j,u;
    int bound, ignored;
};
struct Opposite {
    M occupied[2],empty[2],iso[2],ends[2],active[2],rich[2];
    int b,emin,dirs[7],firstSize[2],lastSize[2];
    int req[16];
    H A,space;
    M visits=0, stored=0, pairs=0, joins=0, residuals=0, binary=0, exact=0, assignments=0;
    vector<Side> list[2][16];
    // For the positive case force the actual intersection and require the
    // actual opposite layer. For the proof use zero to admit all solutions.
    H witness=0;
    bool contacts(H s,H choices,int left,int want) {
        ++assignments;
        if(witness && (s&~witness)) return false;
        if(left==0) {
            if(witness && s!=witness) return false;
            if(q7.count(s)<want) return false;
            for(int i=0;i<7;++i) if(dirs[i]+q7.used(s,i)<card(s&A)) return false;
            // A surviving B would still need to join A without cycles.
            return q7.ok(s);
        }
        while(card(choices)>=left) {
            int v=take(choices);
            H neighbours=s&q7.adj[v];
            if(card(neighbours)>2) continue;
            bool fits=true;
            while(neighbours) {
                int y=take(neighbours);
                if(card(q7.adj[y]&s)+int(bool(A&one<H>(y)))>=2) {
                    fits=false;
                    break;
                }
            }
            if(fits && contacts(s|one<H>(v),choices,left-1,want)) return true;
        }
        return false;
    }
    // With all crossings chosen, W is a subset of the non-neighbours.
    // Branch on a single vertex, keep or omit, and then try all actual
    // contacts once the remaining W has maximum degree at most two.
    bool freePart(H W,H fixed,H J,H possible,int least,int internal,int want) {
        ++binary;
        if(card(W)<least || (witness && (fixed&~witness))) return false;
        H high;
        int edges=supply(W,high);
        if(edges<internal) return false;
        H branch=W&~fixed;
        if(high) {
            int x=take(high);
            if(one<H>(x)&fixed) branch &= q7.adj[x];
            else branch=one<H>(x);
        } else {
            int left=b-card(J)-card(W);
            if(left>=0 && card(possible)>=left && edges+2*left>=want) {
                ++exact;
                if(contacts(J|W,possible,left,want)) return true;
            }
        }
        if(!branch || card(W)==least) return false;
        H x=one<H>(take(branch));
        if(freePart(W^x,fixed,J,possible,least,internal,want)) return true;
        // Keep x. This may retest the same W, which affects counters only.
        return freePart(W,fixed|x,J,possible,least,internal,want);
    }
    bool solve(const Side& l,const Side& r,int t){
        ++joins;
        H U=lift(l.u,1)|lift(r.u,0);
        // Any edge of B outside the free subgraph touches a retained
        // external neighbour of J. At most t such vertices can survive.
        int pay=0;
        for(int i=0;i<7;i++) pay+=max(0,t-dirs[i]-q7.used(U,i));
        if(pay>2*t) return false;
        H J=lift(l.j,0)|lift(r.j,1);
        H ext=space^A^U;
        int least=b-2*t;
        ++residuals;
        return freePart(U,0,J,ext,least,req[t]-t,req[t]+t);
    }
    // On the opposite parity, U is outside A and has no selected crossing
    // neighbour. Touched vertices together can contribute at most m H edges.
    // This bound holds for every extension of a partial j.
    void build(int c,M j,M U,M pool,int m,int missing) {
        ++visits;
        M live=U&active[1-c];
        if(card(live)+card(U&rich[1-c])+m<emin) return;
        // At most m vertices of H outside U can survive on this side.
        // The opposite colour has at most t-m crossing slots of its own.
        int bound=card(U)+m;
        if(2*bound<emin+m) return;
        if(m>=firstSize[c]) {
            list[c][m].push_back({j,U,bound,missing});
            ++stored;
        }
        if(m==lastSize[c]) return;
        while(pool && card(pool)+m>=firstSize[c]) {
            int x=take(pool);
            M n=neigh[x];
            build(c,j|one<M>(x),U&~n,pool,m+1,missing);
        }
    }
    void seeds(int c,M j,M omit,int missed) {
        if(card(j)<=lastSize[c]) {
            M u=empty[1-c];
            for(M s=j;s;) u&=~neigh[take(s)];
            build(c,j,u,ends[c],card(j),missed);
        }
        if(missed<2) while(omit) {
            int x=take(omit);
            seeds(c,j^one<M>(x),omit,missed+1);
        }
    }
    // The default dimensions and size are for the proof. Only local controls
    // vary them, embedding a Q3 layer in the low positions of each Q7.
    bool search(H s,int widths,int target=101,H fixedB=0,int total=114,int n=7) {
        space=n==7?~H(0):one<H>(1<<n)-1;
        A=s; b=total-card(A); witness=fixedB;
        int acount=q7.count(A),maximum[2];
        for(int i=0;i<7;i++) dirs[i]=i<n?q7.used(A,i):16;
        for(int c=0;c<2;c++) {
            occupied[c]=fold(A,c);
            empty[c]=fold(space^A,c);
        }
        for(int c=0;c<2;c++) {
            M u=occupied[c],v=empty[c];
            iso[c]=ends[c]=active[c]=rich[c]=0;
            while(u) {
                int x=take(u), d=card(neigh[x]&occupied[1-c]);
                if(!d) iso[c]|=one<M>(x);
                if(d==1 && (!witness || (one<M>(x)&fold(witness,c)))) ends[c]|=one<M>(x);
            }
            while(v) {
                int y=take(v),d=card(neigh[y]&empty[1-c]);
                if(d>=1) active[c]|=one<M>(y);
                if(d>=2) rich[c]|=one<M>(y);
            }
            maximum[c]=card(iso[c])+card(ends[c]);
            firstSize[c]=16; lastSize[c]=-1;
            for(auto& l:list[c]) l.clear();
        }
        int miniso=card(iso[0])+card(iso[1])-2;
        emin=999;
        for(int t=0;t<16;t++) if(widths&(1<<t)) {
            if(t<miniso || t>maximum[0]+maximum[1]) {widths^=1<<t; continue;}
            req[t]=max(target-acount-2*t,(n-1)*t-acount);
            emin=min(emin,req[t]);
            for(int c=0;c<2;c++) {
                firstSize[c]=min(firstSize[c],max({0,card(iso[c])-2,t-maximum[1-c]}));
                lastSize[c]=max(lastSize[c],min(maximum[c],t-max(0,card(iso[1-c])-2)));
            }
        }
        if(!widths) return false;
        for(int c=0;c<2;c++) {
            seeds(c,iso[c],iso[c],0);
            for(int m=firstSize[c];m<=lastSize[c];m++) {
                auto& a=list[c][m];
                sort(a.begin(),a.end(),[](const Side& l,const Side& r){return l.bound>r.bound;});
            }
        }
        for(int t=0;t<16;t++) if(widths&(1<<t)) {
            for(int m=0;m<=t;m++) {
                const auto& left=list[0][m];
                const auto& right=list[1][t-m];
                if(left.empty() || right.empty()) continue;
                for(const Side& l:left) {
                    if(l.bound+right.front().bound<b-t) break;
                    M forbidden=0;
                    for(M j=l.j;j;) forbidden|=neigh[take(j)];
                    for(const Side& r:right) {
                        if(l.bound+r.bound<b-t) break;
                        ++pairs;
                        if(l.ignored+r.ignored>2 || (r.j&forbidden)) continue;
                        if(solve(l,r,t)) return true;
                    }
                }
            }
        }
        return false;
    }
    void stats(int v) {
        cout<<"Q8 v="<<v<<" visits="<<visits<<" stored="<<stored<<" pairs="<<pairs
            <<" joins="<<joins<<" residuals="<<residuals<<" binary="<<binary
            <<" exact="<<exact<<" assignments="<<assignments<<endl;
    }
};

H limbs(M lo,M hi) { return H(lo)|(H(hi)<<64); }
// Union every induced edge in the full cube. The labels of both layers
// appear in one disjoint-set structure, so cycles crossing the split count.
bool genuine(H a,H b,int n,int& e,int& iso,int& least) {
    int p[256], count[8]={};
    iota(p,p+256,0);
    int half=1<<n;
    auto present=[&](int x){ return bool((x>=half?b:a)&one<H>(x%half)); };
    auto root=[&](int x){ while(p[x]!=x) x=p[x]; return x; };
    iso=e=0;
    for(int x=0;x<2*half;x++) if(present(x)) {
        int degree=0;
        for(int i=0;i<=n;i++) {
            int y=x^(1<<i);
            if(!present(y)) continue;
            degree++;
            if(y>x) {
                int u=root(x),v=root(y);
                if(u==v) return false;
                p[u]=v; count[i]++; e++;
            }
        }
        if(degree>2) return false;
        if(!degree) iso++;
    }
    least=*min_element(count,count+n+1);
    return true;
}
void local() {
    int good=0, tested=0, partial=0, lost=0;
    Opposite test;
    // Across all labels, one fixed split covers both orientations of every axis.
    for(M mask=0;mask<=q4.all;mask++) {
        M a=mask&255,b=mask>>8;
        int e,iso,least;
        bool valid=genuine(a,b,3,e,iso,least);
        check(valid==q4.ok(mask),"Q4 graph disagreement");
        if(!valid) continue;
        ++good;
        M j=a&b, h=q3.all^a, usable=0, touch=0;
        int t=card(j), missed=0;
        for(M v=h;v;) {
            int x=take(v);
            if(q3.adj[x]&h) usable|=one<M>(x);
            if(q3.adj[x]&j) touch|=one<M>(x);
        }
        for(M v=a&~b;v;) if(!(q3.adj[take(v)]&a)) missed++;
        int room=8-card(a)-card(b)+t,extra=t;
        for(M p:{q3.even,q3.all^q3.even}) {
            M f=j&p;
            for(M z=f;;z=(z-1)&f) {
                ++partial;
                M n=0,w=0;
                for(M v=h;v;) {
                    int y=take(v), k=card(q3.adj[y]&z);
                    if(k) n|=one<M>(y);
                    if(k==1) w|=one<M>(y);
                }
                int m=card(z),cap=min(m,(m+card(w))/2);
                check(card(n&b)<=cap,"contact incidence bound");
                int need=(q3.count(b)+t-card(f)+1)/2;
                check(card(n)-cap<=card(h&~p)+t-card(f)-need,"parity cut");
                if(z==f) {
                    room-=card(n)-cap;
                    extra+=min(m,card(w&usable));
                }
                if(!z) break;
            }
        }
        M u=h^touch,g=b&u,eligible=0,sources=0;
        check(card(u^g)<=room,"omission budget");
        if(iso<=2) check(missed+card(u&~usable)<=room+2,"isolate budget");
        check(q3.count(b)<=q3.count(g)+extra,"contact edge budget");
        for(M v=touch;v;) {
            int y=take(v);
            if(card(q3.adj[y]&(g|j))>2) continue;
            bool ok=true;
            for(M w=q3.adj[y]&g;w;) if(card(q3.adj[take(w)]&g)>=2) ok=false;
            if(!ok) continue;
            eligible|=one<M>(y);
            if(card(q3.adj[y]&j)==1) sources|=q3.adj[y]&j;
        }
        check(card(b&touch)<=min(card(eligible),(t+card(sources))/2),"eligible contact test");
        // Omitting the additional incident edge is an intentionally false strengthening.
        if(q3.count(b)>q3.count(g)+t) ++lost;
        if(iso<=2 && t==least) {
            ++tested;
            check(test.search(a,1<<t,e,b,card(mask),3),"lost true Q4 crossing");
        }
    }
    check(good==14911 && lost>0,"Q4 controls");
    cout<<"Q4 labelled="<<good<<" parity partials="<<partial<<" exact positive splits="<<tested
        <<" false one-edge charge rejected="<<lost<<endl;
}
void profile() {
    // Direct enumeration of submasks, used only to test the published profile witness.
    H a=limbs(10838310072977746069ULL,1614938036881687906ULL);
    int s=0,mx=0;
    check(q7.ok(a)&&card(a)==58&&q7.count(a)==45,"profile layer");
    H j=0,n=0;
    for(int x:{24,40,48,57,58,60,70,98,100,103,110,118}) {
        j|=one<H>(x); n|=q7.adj[x]&~a;
        check(card(q7.adj[x]&a)<=1,"profile crossing");
    }
    check(!(j&~a)&&q7.count(j)==0&&card(n)==34,"profile neighbourhood");
    for(int i=0;i<4;i++) s+=q7.used(a,i);
    for(int f=0;f<8;f++) {
        M u=M(~a>>(16*f))&65535;
        int g=0;
        for(M p=u;p;p=(p-1)&u) if(q4.ok(p)) g=max(g,q4.count(p));
        mx+=g;
    }
    check(mx==23&&s==10&&s+mx<36,"profile contrast");
    cout<<"Four-axis witness at width 12 needs 36, gets "<<s+mx<<endl;
}
void controls() {
    local(); profile();
    for(int k=0;k<3;k++) {
        H a,b;
        int target;
        if(k==0) {
            M x=7595436866968905878ULL,y=10850739854311461225ULL;
            a=limbs(x,y); b=limbs(y,x); target=92;
        } else if(k==1) {
            a=limbs(16436761914373104644ULL,2009982142156315620ULL);
            b=limbs(2009946957783179288ULL,16436761931553227795ULL); target=89;
        } else {
            a=limbs(16436761931553185795ULL,2009982142156315620ULL);
            b=limbs(2009946923423442968ULL,16436761931553227795ULL); target=86;
        }
        int e,iso,t;
        check(genuine(a,b,7,e,iso,t) && card(a)+card(b)==114 &&
              iso<=2 && t==card(a&b) && e==target,"bad genuine fixture");
        Opposite test;
        check(test.search(a,1<<t,e,b),"lost true Q8 mask");
        check(!test.search(a,1<<t,101),"unexpected Q8 improvement");
        cout<<"Q8 positive v=114 e="<<e<<" isolates="<<iso<<" width="<<t
            <<" accepted exact mask, excluded 101 at same layer and width"<<endl;
    }
    H a=limbs(10836058273164585109ULL,1612686237068002658ULL);
    H j=limbs(1585549643339530240ULL,18085402908819520ULL);
    H g=limbs(38421783154955816ULL,12178298543131736073ULL);
    Opposite negative;
    check(!negative.search(a,(1<<11)|(1<<12)),"fixed-layer failure");
    H possible=0;
    for(H v=j;v;) possible|=q7.adj[take(v)]&~a;
    check(card(possible)==34&&card(g)==33&&card(j)==12&&!(possible&g),"boundary fixture");
    check(!negative.contacts(j|g,possible,12,44),"fixed contacts accepted");
    check(negative.exact>0 && negative.assignments>negative.exact,"late filter not exercised");
    cout<<"Boundary rejected at widths 11 and 12 and on the fixed last contact test"<<endl;
}
}
int main() {
    rerun::adjacency();
    rerun::controls();
    small();
    rerun::floors();
    for(int a=64;a>=57;--a) challenge::Layer{}.run(a);
    cout<<"Q7 auxiliary bound checked on all sizes 57 through 64."<<endl;
    for(int a=64;a>=57;--a) {
        rerun::Opposite test;
        M total=0;
        for(H s:challenge::sample[a]) {
            int w=challenge::widths(s).first;
            check(w!=0,"empty width set");
            total+=card(w);
            if(test.search(s,w)) {
                cerr<<"Unresolved A limbs "<<M(s)<<" "<<M(s>>64)<<" width mask "<<w<<endl;
                throw runtime_error("candidate survived");
            }
        }
        cout<<"widths="<<total<<" ";
        test.stats(a);
    }
    cout<<"Independent exclusion for Q8 with 114 vertices, at most two isolates and at least 101 edges."<<endl;
    return 0;
}
