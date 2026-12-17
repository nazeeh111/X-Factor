#pragma once
#include "faces.hpp"
#include "outer.hpp"
#include "support.hpp"

// The 111-vertex layer of a 220-edge prefix may contain both endpoints.
// The extra rules for E = 98 apply at a suitable choice of minimum cut.
// Controls can disable these rules for other dimensions and sizes.
namespace boundary111 {
using join::fold;
using join::unfold;
using join::neighbours;
// Opposite parity, encoded with only the low six label bits.
inline U sources(U s){
    U r=s;
    for(int i=0;i<6;i++){
        int j=1<<i;
        r|=((s&low[i])<<j)|((s&~low[i])>>j);
    }
    return r;
}
struct Choice {
    U j,free,banned;
    int count,covered,supply,extra,widthCap;
    U single=0;
    mutable bool cached=false;
    mutable U once=0,twice=0,high=0;
    mutable U coll=0,weak=0,weakTwo=0;
    mutable U support=0,supportTwo=0;
    // Neighbours of the free positions, in the opposite folded colour.
    void degrees()const{
        if(cached)return;
        once=free;twice=0;high=0;
        U near=0;
        for(int i=0;i<3;i++){
            int h=1<<i;
            near|=((j&low[i])<<h)|((j&~low[i])>>h);
        }
        coll=free|(near&single);
        weak=weakTwo=0;
        U all=free|single;support=all;supportTwo=0;
        for(int i=0;i<6;i++){
            int h=1<<i;
            U y=((free&low[i])<<h)|((free&~low[i])>>h);
            high|=twice&y;twice|=once&y;once|=y;
            if(i<3){
                U z=((coll&low[i])<<h)|((coll&~low[i])>>h);
                weakTwo|=weak&z;weak|=z;
            }
            U a=((all&low[i])<<h)|((all&~low[i])>>h);
            supportTwo|=support&a;support|=a;
        }
        cached=true;
    }
};
struct Search {
    int n=7,total=111,goal=98,tinyCap=2;
    static constexpr bool least=true;
    bool globalMinimum=false;

    int edgeCap(int delta,int)const{return maxOppositeEdges[delta];}
    W A,H,space=~W(0),alone,shortEdge[7];
    array<int,7> counts;
    U empty[2],ends[2],isol[2],tiny[2],active[2],rich[2];
    int mLo[2],mHi[2],maxCount[2][16],floor[2][16],want[16];
    int e,b,tLo,tHi,tinyNeed;
    std::vector<Choice> records[2][16];
    U seen[14]={};
    U refined=0,smallerCount=0,smallerExtra=0;
    accelerated::Filter outsideCheck;
    U genuine=0,survived=0;
    bool unresolved=false;
    bool project=false;
    int span=0;
    unsigned validWidths[2]={~0u,~0u};
    int maxOppositeEdges[2]={128,128};
    bool exact=false;
    W example=0,answer=0,J,initial,contact;
    int required,minFree,minR,freeLimit;
    int axes,sumAxes,minOther[2]; U liveAxes[2],richAxes[2],axisRejected=0;
    // Need at least minFree free edges. If q contacts are retained then
    // the free graph has b-t-q vertices and at least required-2q edges.
    // Testing minFree at q=floor(allowed/2) relaxes both alternatives:
    // each earlier q needs two more edges per contact saved, each later q
    // has fewer available vertices. Count potential degree-two labels by colour.
    bool enoughVertices(W twice)const{
        if(minFree<=0)return true;
        int half=(minFree+1)/2;
        return max(half,minFree-size(twice&EVEN))+
               max(half,minFree-size(twice&~EVEN))<=freeLimit;
    }

    // v bounds the number of complementary labels retained in the
    // opposite colour. Supply bounds B edges avoiding all crossings.
    // Both bounds are valid for any extension of this partial choice.
    void build(int c,U j,U pool,U banned,U single,int m,int touched) {
        ++seen[1];
        if(exact && (j&~fold(example,c)))return;
        int z=1-c;
        U free=empty[z]&~banned;
        int v=size(free)+min(m,(m+size(single))/2);
        if(v<floor[c][m])return;
        int extra=min(m,size(single&active[z]));
        int supply=min(2*v-m,size(free&active[z])+size(free&rich[z])+extra);
        if(supply<minR)return;
        int widthCap=tHi;
        if(least){
            // The same incidence count, now confined to the first axes.
            // At most t B-edges meeting crossings can use these axes.
            int ready=size(j&sources(single&liveAxes[z]));
            int local=size(free&liveAxes[z])+size(free&richAxes[z])+ready;
            widthCap=min(tHi,(local+sumAxes)/(axes-1));
            int firstPossible=max(tLo,m+minOther[c]);
            if(widthCap<firstPossible || supply<goal-e-2*widthCap){
                ++axisRejected;return;
            }
        }
        if(m>=mLo[c]){
            // A private contact consumes a distinct crossing label.
            // The same is true of private contacts usable for another
            // edge inside H. Test these stronger bounds before recording.
            if(m){
                ++refined;
                U live=single&active[z];
                int da=size(j&sources(live));
                int d=(da==m || live==single)?da:size(j&sources(single));
                int bound=size(free)+(m+d)/2;
                smallerCount+=bound<v;
                smallerExtra+=da<extra;
                v=bound;extra=da;
                if(v<floor[c][m])return;
                supply=min(2*v-m,size(free&active[z])+size(free&rich[z])+extra);
                if(supply<minR || (least && supply<goal-e-2*widthCap))return;
            }
            ++seen[2];
            records[c][m].push_back({j,free,banned,v,touched,supply,extra,widthCap,single});
            maxCount[c][m]=max(maxCount[c][m],v);
        }
        if(m==mHi[c] || (least && m+minOther[c]>=widthCap))return;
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
    bool complete(W B,int delta) {
        ++seen[13];
        if(exact && B!=example)return false;
        int t=size(A&B),f=0;
        if(t<tLo || t>tHi || size(B)!=b+delta)return false;
        for(int i=0;i<n;i++){
            int r=edges(B,i);
            if(least && counts[i]+r<t)return false;
            f+=r;
        }
        if(f>edgeCap(delta,t) || e+f+t<goal+delta)return false;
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
        if(useTightCase && small && e+f+t==98)return false;
        if(project){
            int E=e+f+t;
            require(E>=0 && E<=128,"local edge count");
            ++genuine;
            if(outsideCheck.possible(A,B,E,220,24)){
                unresolved=true;
                if(++survived<=6)cout<<"Unresolved length=220 v="<<total+delta<<" E="<<E<<" t="<<t
                    <<" A "<<U(A)<<" "<<U(A>>64)<<" B "<<U(B)<<" "<<U(B>>64)<<std::endl;
            }
            return false;
        }
        answer=B;
        return true;
    }
    // Add contacts in increasing label order, respecting both layer degrees.
    bool fill(W s,W pool,int left,int have,int delta){
        ++seen[12];
        if(have+2*left<required)return false;
        if(!left)return complete(s,delta);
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
            if(ok && fill(s|x,pool,left-1,have+size(adj),delta))return true;
        }
        return false;
    }
    bool attempt(W s,W twice,int edgesG) {
        ++seen[10];
        // All requested sizes have used the smallest required B count and
        // edge floor up to here. Now impose the actual size and edge floor.
        int start=b-size(J)-size(s);
        if(start+span<0 || start>size(J) || edgesG+2*(start+span)<required)return false;
        if(exact && s!=(example&initial))return false;
        W pool=0,sources=0;int ready=0;
        for(W z=contact;z;z&=z-1){
            W nb=full_adj[first(z)];
            if(nb&twice || size(nb&(J|s))>2)continue;
            ready+=size(nb&(J|s))==2;
            if(size(nb&J)==1)sources|=nb&J;
            pool|=z&-z;
        }
        if(exact)pool&=example;
        for(int delta=max(0,-start);delta<=span;delta++){
            int q=start+delta;
            if(q>size(pool) || 2*q>size(J)+size(sources))break;
            if(!(validWidths[delta]&(1u<<size(J))))continue;
            if(edgesG+2*q-(max(0,q-ready)+1)/2<required)continue;
            ++seen[11];
            if(fill(s|J,pool,q,edgesG,delta))return true;
        }
        return false;
    }
    // Any induced graph of maximum degree two omits at least one member
    // of a four-vertex star. Without a star, also try every smaller subset.
    // A covering of disjoint stars remains mandatory after paying
    // for d-2 neighbours in the pivot star.
    static inline bool fits(W nodes,W rich,W removable,int spare){
         W pool=nodes&rich;
         if(!pool || spare>=size(pool))return true;
         while(pool){
             W bit=pool&-pool;
             W near=full_adj[first(bit)]&nodes;
             pool^=bit;
             if(size(near)<3)continue;
             if(!spare)return false;
             if(!(bit&removable) && size(near&~removable)>2)return false;
             --spare;
             W star=bit;
             W easy=near&~rich;
             for(int j=0;j<3;j++){
                W choice=easy?(easy&-easy):(near&-near);
                easy&=~choice;near^=choice;star|=choice;
             }
             nodes^=star;
             pool&=nodes;
         }
         return true;
    }
    W singlePool, doublePool, lowPool;
    supplement::three::Bound gate;
    supplement::Frame highFrame;
    static constexpr int maxEndpoints=2;
    bool useTightCase=false;
    int maxLayerEdges[16]={};
    W singleOne=0,singleTwo=0;
    int capContact=0;
    int minimumC=46;
    bool gateOn=false,frameOn=false;
    U gateTest=0,gatePass=0;

    bool large;
    int code5[16];
    int minWeak, maxF, numWidth, allowedRoot;
    inline W weakAdjacent(int pos)const {
        return full_adj[pos]&(W(255)<<(pos&~7));
    }
    bool residual(W s,W remove,int budget,W one,W two,W four,int w,int room) {
        ++seen[9];
        W positive=s&(one|two|four),twice=s&(two|four),high=s&(four|(one&two));
        int cap=min(size(positive&EVEN)+size(twice&EVEN),size(positive&~EVEN)+size(twice&~EVEN));
        if(cap<minFree || !enoughVertices(twice))return false;
        int best=min(maxF,cap+allowedRoot);
        if(globalMinimum){
            // Bound the edges avoiding J by incidence in the free
            // and private positions. Only a free position with two
            // possible neighbours can give two such incidences.
            if(frameOn){
                W rich=s&(twice|(positive&singleOne)|singleTwo);
                int a=size(rich&EVEN),c=size(rich&~EVEN);
                best=min(best,capContact+min((b-numWidth+a+c)/2,2*(b-numWidth+min(a,c))/3));
                if(best<required)return false;
            }
            int k=2*(total-e-best-numWidth)-maxEndpoints;
            if(gateOn && !gate.passes(k))return false;
            if(3*(w+minWeak)<3*k-2*(128-total))return false;
            if(large && room<6*k)return false;
        }
        W choices=s;
        if(high){
            if(!budget)return false;
            // Highest possible overload.
            W strong=four&s;
            W pick=(strong&two)?strong&two:(strong&one)?strong&one:strong?strong:high;
            W pivot=pick&-pick;
            int pos=first(pivot);
            W co=full_adj[pos]&s;
            int nDrop=size(co)-2;
            if((pivot&remove) && child(pivot,s,remove^pivot,budget,one,two,four,w,room))return true;
            remove&=~pivot;
            if(nDrop>budget || nDrop>size(co&remove))return false;
            if(!fits(s&~(pivot|co),high,remove,budget-nDrop))return false;
            W must=co&~remove;
            W optional=co&remove;
            int count=3-size(must);
            choices=0;
            while(count-->0){
                W x=optional&-optional;
                choices|=x;optional^=x;
            }
        }else{
            if(attempt(s,twice,cap))return true;
            if(!budget)return false;
        }
        for(W z=choices&remove;z;z&=z-1){
            W x=z&-z;remove^=x;
            if(child(x,s,remove,budget,one,two,four,w,room))return true;
        }
        return false;
    }
    inline bool child(W x,W s,W remove,int budget,W one,W two,W four,int w,int room){
        if(exact && (x&example))return false;
        int p=first(x);
        int weak=w-size(weakAdjacent(p)&(s|lowPool));
        if(weak<0)return false;
        if(large){
            int code=code5[p>>3]+prism::g[(s>>(p&~7))&255];
            int d=prism::g[1<<(p&7)];
            room+=prism::M[code-d]-prism::M[code];
        }
        // Subtract one in parallel at every neighbour of the deleted label.
        W nb=full_adj[p],borrow=nb&~one;
        int diff=gateOn?gate.drop(p):0;
        int change=frameOn?highFrame.drop(p):0;
        bool out=(!frameOn || highFrame.delta>=0) && residual(s^x,remove,budget-1,one^nb,two^borrow,four^(borrow&~two),weak,room);
        if(frameOn)highFrame.restore(p,change);
        if(gateOn)gate.restore(p,diff);
        return out;
    }
    // T has 110 vertices and D has at most 64. Thus C needs 46.
    // For E = 98 the size bound on B + D improves this requirement.
    bool enoughThird(W X,int pA)const{
        W one=0,two=0,three=0;
        for(int i=0;i<7;i++){
            W near=flip(X,i);three|=two&near;two|=one&near;one|=near;
        }
        if(X&one)return false;
        int m=size(X);
        W free=H&~one;
        if(m+size(free)+min(m,size(H&one&~three))<minimumC)return false;
        W single=H&one&~two,privateSources=0,possible=0,canReach=0;
        W u1=0,u2=0,u3=0;
        for(int i=0;i<7;i++){
            privateSources|=flip(single,i);
            canReach|=flip(single|free,i);
            possible|=flip(H&one&~three,i);
            W v=flip(free,i);
            u3|=u2&v;u2|=u1&v;u1|=v;
        }
        int q=min((m+size(X&privateSources))/2,size(H&one&~three));
        int room=m+q+size(free)-minimumC;
        int spare=2-pA-size(X&J&~possible);
        if(spare<0)return false;
        room-=max(0,size(free&~canReach)-spare);
        return room>=0 && fits(free,free&u3,free,room);
    }
    // An isolate missed by J has to cross into C and consumes an
    // endpoint. Every omitted request costs a further endpoint.
    // The two ends of an even-length path have equal global parity.
    bool thirdFace(W req,W mandatory)const{
        int z=size(mandatory);
        if(z>2 || ((mandatory&EVEN) && (mandatory&~EVEN)))return false;
        if(enoughThird(req,z))return true;
        if(z==2)return false;
        W may=req&~mandatory;
        if(z)may&=(mandatory&EVEN)?EVEN:~EVEN;
        while(may){
            W x=may&-may;may^=x;
            if(enoughThird(req^x,z+1))return true;
            if(z)continue;
            W parity=(x&EVEN)?EVEN:~EVEN;
            for(W v=may&parity;v;v&=v-1)
                if(enoughThird(req^x^(v&-v),2))return true;
        }
        return false;
    }
    bool startResidual(W s,int budget,int t,int allowed){
        // Three bit planes store exact degrees in the current free mask.
        W one=0,two=0,four=0;
        W nj=0,tw=0,tr=0;
        for(int i=0;i<n;i++){
            W y=flip(s,i);
            W tmp=one&y;
            four|=two&tmp;two^=tmp;one^=y;
            y=flip(J,i);tr|=tw&y;tw|=nj&y;nj|=y;
        }
        singlePool=contact&~tw;doublePool=contact&tw&~tr;
        numWidth=t;
        allowedRoot=allowed;
        maxF=edgeCap(0,t);
        if(span)maxF=max(maxF,edgeCap(1,t));
        // The low-direction allowance beyond t needs only private
        // contacts that see their source in these three directions.
        maxF=min(maxF,max(0,b+span-max(1,(t+1)/2)));
        gateOn=budget>=1;
        if(gateOn){
            ++gateTest;
            if(!gate.reset(A,s,singlePool,J,budget,counts,total))return false;
            ++gatePass;
        }
        frameOn=budget>=7;
        if(frameOn){
            highFrame.choose(s,size(s)-budget);
            if(highFrame.delta<0)return false;
        }
        if(globalMinimum && frameOn){
            singleOne=singleTwo=0;
            W support=0;
            for(int i=0;i<7;i++){
                W y=flip(singlePool,i);singleTwo|=singleOne&y;singleOne|=y;
                support|=flip(singlePool|doublePool,i);
            }
            capContact=size(J&support);
        }
        lowPool=singlePool&(flip(J,0)|flip(J,1)|flip(J,2));
        int w=t;
        int sum=0;
        for(int i=0;i<3;i++){
            w+=edges(s|lowPool,i);
            sum+=counts[i];
        }
        w-=max(0,3*t-sum);
        minWeak=max(0,3*t-sum)+t+sum;
        if(w<0)return false;
        int room=0;
        // With a small deletion budget the exact search is already cheap.
        large=globalMinimum && budget>=3;
        if(large){
            W iso=unfold(isol[0],0)|unfold(isol[1],1);
            W end=unfold(ends[0],0)|unfold(ends[1],1);
            W req=iso|(end&~J);
            W controlled=J|singlePool|doublePool;
            if(budget>=8){
                if(useTightCase)minimumC=maxLayerEdges[t]==98?106-size(A):46;
                if(!thirdFace(req,iso&~J))return false;
            }
            // Charge isolates missing from J before allowing endpoint
            // omissions in the weighted five-face inequality.
            room=2*(t+sum)-4*b+3*(maxEndpoints-size(iso&~J));
            for(int i=0;i<16;i++){
                int j=8*i;
                code5[i]=2*prism::g[(A>>j)&255]+2*prism::g[(req>>j)&255]+prism::g[(controlled>>j)&255];
                room+=prism::M[code5[i]+prism::g[(s>>j)&255]];
            }
        }
        return residual(s,s,budget,one,two,four,w,room);
    }
    // The two crossing choices have disjoint external neighbourhoods.
    // Their spare deletion budgets add. Every B edge beyond the free
    // graph either meets J or uses a singly touched contact.
    bool evaluate(const Choice& l,const Choice& r,int t){
        // At E = 98 no small component can be left untouched.
        // If one is already forced, require at least 99 edges instead.
        int missed=tinyNeed+tinyCap-l.covered-r.covered;
        int quotaAllowed=useTightCase && maxLayerEdges[t]==98?0:tinyCap;
        if(missed>quotaAllowed)return false;
        int localWant=want[t];
        if(useTightCase && missed>0)localWant=max(localWant,99-e-2*t);
        ++seen[4];
        if(l.j&r.banned)return false;
        ++seen[5];
        if(min(l.supply,r.supply)<localWant)return false;
        W u=unfold(l.free,1)|unfold(r.free,0);
        int budget=l.count+r.count-(b-t);
        int quota=quotaAllowed-missed,isolated=size(u&alone);
        if(useTightCase && isolated>budget)localWant=max(localWant,99-e-2*t);
        if(isolated>budget+quota)return false;
        ++seen[6];
        int pay=0,tinyEdges=0;
        int allowed=min(t+l.extra+r.extra,2*(l.count+r.count-size(u)));
        l.degrees();r.degrees();
        int cap=min(size(l.once&r.free)+size(l.twice&r.free),
                    size(r.once&l.free)+size(r.twice&l.free));
        if(cap+allowed<t+localWant)return false;
        if(!budget && ((l.high&r.free)|(r.high&l.free)))return false;
        {
            // Only untouched labels and private contacts can support
            // an edge avoiding J. Apply this to both colours.

            int Hcap=min(size((r.free|r.single)&l.support)+size(r.free&l.supportTwo),
                         size((l.free|l.single)&r.support)+size(l.free&r.supportTwo));
            if(Hcap<localWant)return false;
            // Charge at most t low edges to J. All others can
            // be counted in the two low-direction supplies.
            int need=-t;for(int i=0;i<3;i++)need+=max(0,t-counts[i]);
            int upper=min(size(r.coll&l.weak)+size(r.free&l.weakTwo),
                          size(l.coll&r.weak)+size(l.free&r.weakTwo));
            if(upper<need)return false;
        }
        for(int i=0;i<n;i++){
            W y=u&flip(u,i);
            if(least)pay+=max(0,t-counts[i]-size(y&wide_low[i]));
            tinyEdges+=size(y&shortEdge[i]);
        }
        // Untouched isolated H vertices and untouched H edges that
        // are whole components of H can survive only in the quota.
        if(isolated+2*tinyEdges>budget+quota+min(quota,tinyEdges))return false;
        if(least && pay>allowed)return false;
        ++seen[7];
        W twice=unfold(l.twice&r.free,0)|unfold(r.twice&l.free,1);
        ++seen[8];
        J=unfold(l.j,0)|unfold(r.j,1);
        if(exact && (A&example)!=J)return false;
        initial=u; contact=H^u; required=t+localWant; minFree=required-allowed;
        freeLimit=b+span-t-allowed/2;
        if(!enoughVertices(twice))return false;
        return startResidual(u,budget,t,allowed);
    }
    bool test(W a,int lo,int hi){
        require(n>=3 && n<=7 && span>=0 && span<=1,"invalid size interval");
        require(!globalMinimum || n==7,"path dimension");
        require(!project || globalMinimum,"path tests disabled");
        A=a; H=space^a; b=total-size(A);e=0;
        W once=0,twice=0,f1=0,f2=0,other=0;
        axes=min(4,n-1);sumAxes=0;
        for(int i=0;i<n;i++){
            W x=flip(a,i)&a,y=flip(H,i)&H;
            counts[i]=size(x&wide_low[i]);e+=counts[i];
            twice|=once&x;once|=x;f2|=f1&y;f1|=y;
            if(i<axes)sumAxes+=counts[i];
            if(i+1==axes)for(int c=0;c<2;c++){
                liveAxes[c]=fold(f1,c);
                richAxes[c]=fold(f2,c);
            }
        }
        W end=once^twice;
        for(int i=0;i<n;i++){
            other|=flip(end,i);
            shortEdge[i]=(f1^f2)&flip(f1^f2,i)&wide_low[i];
        }
        alone=H^f1;
        if(useTightCase){
            require(total==111 && !span && goal==98,"tight case settings");
            int maxE=0;
            for(int t=lo;t<=hi;t++){
                maxLayerEdges[t]=e+t+min(edgeCap(0,t),b-max(1,(t+1)/2));
                if(validWidths[0]&(1u<<t))maxE=max(maxE,maxLayerEdges[t]);
            }
            tinyCap=maxE<=98?0:2;
        }
        tinyNeed=size(a^once)+size(end&other)/2-tinyCap;
        tLo=max(lo,tinyNeed);tHi=hi;
        if(tLo>tHi)return false;
        require(tLo>=0 && tHi<=14,"width range");
        ++seen[0];
        minR=100;
        for(int t=tLo;t<=tHi;t++) {
            want[t]=goal-e-2*t;
            if(useTightCase && tinyNeed+tinyCap>t)want[t]=max(want[t],99-e-2*t);
            if(least){
                int q=-t;
                for(int i=0;i<n;i++)q+=max(0,t-counts[i]);
                want[t]=max(want[t],q);
            }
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
            minOther[c]=mi[z];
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
            if(!((validWidths[0]|(span?validWidths[1]:0u))&(1u<<t)))continue;
            if(e+edgeCap(0,t)+t<goal && !span)continue;
            auto &L=records[0][m], &R=records[1][t-m];
            if(L.empty()||R.empty())continue;
            for(const auto& l:L){
                if(l.count+R.front().count<b-t)break;
                if(l.supply<want[t] || l.widthCap<t)continue;
                for(const auto& r:R){
                    if(l.count+r.count<b-t)break;
                    if(r.widthCap<t)continue;
                    ++seen[3];
                    if(evaluate(l,r,t))return true;
                }
            }
        }
        return false;
    }
};
}
