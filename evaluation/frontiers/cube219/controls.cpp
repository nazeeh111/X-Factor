// The disjoint-set oracle, Q4 optimization and Q7 free-set tests
// follow cube221/controls.cpp, now exercising the new join and bounds.
#define CHECKS_ONLY
#include "verify111.cpp"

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

int compareSmall(){
    boundary111::Search s;
    s.n=3;s.space=255;
    int comparisons=0,yes=0,valid=0,found=0,strict=0;
    for(int a=0;a<256;a++)for(int b=0;b<256;b++){
        U inner;
        Oracle o;
        bool ok=o.inspect(a,b,3);
        require(ok==forest(U(a|(b<<8)),adj[4],inner),"direct Q4 forest");
        if(!ok)continue;
        ++valid;
        if(!o.least(3) || o.tiny>2)continue;
        s.tinyCap=o.tiny;s.total=size(U(a))+size(U(b));s.goal=o.edges;
        s.example=b;s.exact=true;
        int t=o.used[3];
        require(s.test(a,t,t) && s.answer==W(b),"lost exact Q4 mask");
        ++found;
        if(o.tiny){
            s.tinyCap=o.tiny-1;
            require(!s.test(a,t,t),"accepted reduced quota");
            ++strict;
        }
    }
    require(valid==14911 && strict>0,"Q4 controls");
    cout<<"Q4 legal="<<valid<<" exact="<<found<<" rejected quota="<<strict<<std::endl;
    s.exact=false;
    for(int a=0;a<256;a++){
        Oracle oa;
        if(!oa.inspect(a,0,3))continue;
        int best[3][9][5];
        for(auto& q:best)for(auto& r:q)for(auto& e:r)e=-100;
        for(int b=0;b<256;b++){
            Oracle o;
            if(!o.inspect(a,b,3) || !o.least(3))continue;
            int v=size(U(b)),t=o.used[3];
            for(int q=o.tiny;q<=2;q++)best[q][v][t]=max(best[q][v][t],o.edges);
        }
        for(int q=0;q<=2;q++)for(int v=0;v<=8;v++)for(int span=0;span<=1 && span+v<=8;span++)
        for(int mode=0;mode<3;mode++)for(int lo=0;lo<=4;lo++)for(int hi=lo;hi<=4;hi++){
            s.total=size(U(a))+v;s.span=span;s.tinyCap=q;
            int score=-100;
            for(int delta=0;delta<=span;delta++){
                s.validWidths[delta]=mode==0?31u:mode==1?(31u<<delta):(delta?21u:10u);
                for(int t=lo;t<=hi;t++)if(s.validWidths[delta]&(1u<<t))
                    score=max(score,best[q][v+delta][t]-delta);
            }
            for(int test=0;test<=1;test++){
                if(score==-100 && test==0)continue;
                s.goal=score==-100?0:score+test;
                bool result=s.test(a,lo,hi);
                if(result!=(test==0)){
                    cout<<"Mismatch a="<<a<<" v="<<v<<" span="<<span<<" mode="<<mode
                        <<" lo="<<lo<<" hi="<<hi<<" quota="<<q<<" original="<<score
                        <<" requested="<<s.goal<<" result="<<result<<std::endl;
                    return 1;
                }
                ++comparisons;yes+=result;
            }
        }
    }
    cout<<"Q4 comparisons="<<comparisons<<" positive="<<yes<<" no disagreements."<<std::endl;
    return 0;
}

// Test the deletion recursion with up to seven neighbours at a pivot.
// No contact filling is needed in these deliberately small free masks.
// Exhaust every submask directly, including cyclic and disconnected ones.
void checkStars(){
    std::vector<W> freeSets={65535};
    W centres=(W(1)<<0)|(W(1)<<127);
    freeSets.push_back(centres|full_adj[0]|full_adj[127]);
    U state=31337;
    for(int i=0;i<10;i++){
        W free=1|full_adj[0];
        while(size(free)<15){
            state=state*6364136223846793005ULL+1;
            int x=int((state>>32)&127);
            if(size(U(x))<=3)free|=W(1)<<x;
        }
        freeSets.push_back(free);
    }
    int valid=0,strict=0,subsets=0;
    for(W free:freeSets){
        int optimum[2][17];
        for(auto& row:optimum)for(int& z:row)z=-1;
        for(W b=free;;b=(b-1)&free){
            ++subsets;
            Oracle oracle;
            if(oracle.inspect(0,b,7)){
                int v=size(b);
                for(int g=0;g<2;g++)if(g || oracle.tiny<=2)
                    optimum[g][v]=max(optimum[g][v],oracle.edges);
            }
            if(!b)break;
        }
        for(int g=0;g<2;g++)for(int v=0;v<=size(free);v++){
            int best=optimum[g][v];
            for(int goal=max(0,best);goal<=best+1;goal++){
                boundary111::Search s;
                s.total=s.b=v;s.e=0;s.goal=s.required=s.minFree=goal;s.freeLimit=v;
                s.A=s.J=s.contact=0;s.initial=free;s.tLo=s.tHi=0;
                s.tinyCap=g?16:2;s.counts.fill(0);
                bool hit=s.startResidual(free,size(free)-v,0,0);
                require(hit==(goal==best),"free search vs full subset enumeration");
                valid+=hit;strict+=!hit;
            }
        }
    }
    require(valid && strict,"empty star comparison");
    cout<<"Q7 free masks="<<freeSets.size()<<" subsets="<<subsets<<" positives="<<valid
        <<" rejected="<<strict<<std::endl;
}


namespace reference {
int cardinality[65536];

void tables(){
    using namespace supplement::three;
    int actual[65536],freeCount[65536],edgeCount[65536];
    int legal=0,entries=0;
    for(int z=0;z<65536;z++){
        int a=z&255,b=z>>8,j=a&b,h=b&~a;
        Oracle o;
        if(!o.inspect(a,b,3)){actual[z]=-1;continue;}
        ++legal;
        actual[z]=size(U(z));
        freeCount[z]=edgeCount[z]=0;
        for(int i=0;i<8;i++)if(h&(1<<i)){
            bool free=true;
            for(int k=0;k<8;k++)if(size(U(i^k))==1){
                if(j&(1<<k))free=false;
                if(k<i && (h&(1<<k)))++edgeCount[z];
            }
            freeCount[z]+=free;
        }
    }
    for(int z=0;z<65536;z++){
        int a=z&255,b=z>>8,j=a&b,h=b&~a;
        for(int u=z;u;u=(u-1)&z)cardinality[z]=max(cardinality[z],actual[u]);
        require(cardinality[z]==supplement::cardinality[z],"cardinality table");
        int expected[n];
        for(int& v:expected)v=-9000;
        for(int keep=h;;keep=(keep-1)&h){
            int y=a|((j|keep)<<8);
            if(actual[y]>=0)for(int mode=0;mode<n;mode++)
                expected[mode]=max(expected[mode],wt[mode]*edgeCount[y]+cost[mode]*freeCount[y]);
            if(!keep)break;
        }
        for(int i=0;i<n;i++){
            require(best[z][i]==expected[i],"three-axis score mismatch");
            ++entries;
        }
    }
    cout<<"Independent Q4 masks=65536 legal="<<legal<<" three-axis entries="<<entries<<std::endl;
}

void frames(){
    U state=81301;
    auto advance=[&](){return state=state*6364136223846793005ULL+1;};
    int checks=0;
    for(int trial=0;trial<256;trial++){
        W s=advance();s|=W(advance())<<64;
        int target=advance()%100;
        supplement::Frame f;
        f.choose(s,target);
        auto check=[&](){
            int table[8]={},d=-target;
            for(int x=0;x<128;x++)if((s>>x)&1){
                int col=0;
                for(int bit:{3,6,5,4})col=2*col+((x>>bit)&1);
                table[x%8]|=1<<col;
            }
            for(int j=0;j<8;j++){
                require(table[j]==f.code[j],"frame transpose");
                d+=cardinality[table[j]];
            }
            require(f.delta==d,"frame update");
            ++checks;
        };
        check();
        int order[128],delta[128],k=0;
        while(s){
            int p=first(s);
            s^=W(1)<<p;
            order[k]=p;delta[k]=f.drop(p);
            ++k;check();
        }
        while(k){
            --k;int p=order[k];
            f.restore(p,delta[k]);s|=W(1)<<p;
            check();
        }
    }
    cout<<"High four-face index, cardinality, drop and restore comparisons="<<checks<<std::endl;
}

// Keep any proper nonempty subset of the three directions in a Q4 join.
// A discarded contact with a high-direction source may lose one extra
// low edge. Counting only edges directly incident to J would be wrong.
void charges(){
    int tested=0,strict=0,extra=0;
    for(int a=0;a<256;a++)for(int b=0;b<256;b++){
        Oracle o;
        if(!o.inspect(a,b,3))continue;
        int j=a&b,h=b&~a;
        for(int axes=1;axes<7;axes++){
            int keep=0;
            for(int x=0;x<8;x++)if(h&(1<<x)){
                int near=0;
                for(int bit=0;bit<3;bit++)if(j&(1<<(x^(1<<bit))))near|=1<<bit;
                if(!near || (size(U(near))==1 && (near&axes)))keep|=1<<x;
            }
            int lost=0,touched=0;
            for(int x=0;x<8;x++)if(b&(1<<x))for(int bit=0;bit<3;bit++)if(axes&(1<<bit)){
                int y=x^(1<<bit);
                if(x>=y || !(b&(1<<y)))continue;
                int pair=(1<<x)|(1<<y);
                lost+=bool(pair&~keep);
                touched+=bool(pair&j);
            }
            require(lost<=size(U(j)),"lost low edges");
            ++tested;strict+=lost>touched;extra+=lost==size(U(j)) && lost>touched;
        }
    }
    require(strict && extra,"edge loss control inactive");
    cout<<"Local edge charges tested="<<tested<<" beyond incident edges="<<strict
        <<" tight with extra losses="<<extra<<std::endl;
}
}


// Enumerate every legal Q4 split and every remaining free superset.
// Count the actual edges and incidence resources by individual pairs.
void incidences(){
    int tested=0,improved=0,tight=0;
    int around[8]={};
    for(int i=0;i<8;i++)for(int j=0;j<8;j++)if(size(U(i^j))==1)around[i]|=1<<j;
    for(int a=0;a<256;a++)for(int b=0;b<256;b++){
        Oracle o;
        if(!o.inspect(a,b,3))continue;
        int j=a&b,free=0,privateMask=0,sources=0,actual=0,away=0;
        for(int x=0;x<8;x++){
            if(!(a&(1<<x))){
                int near=around[x]&j;
                int d=size(U(near));
                if(!d)free|=1<<x;
                if(d==1)privateMask|=1<<x;
                if(d<=2)sources|=near;
            }
            if(b&(1<<x))for(int y=0;y<x;y++)if(around[x]&b&(1<<y)){
                ++actual;
                if(!(j&((1<<x)|(1<<y))))++away;
            }
        }
        int excess=free&~b;
        for(int removed=excess;;removed=(removed-1)&excess){
            int room[2]={},s=free^removed;
            for(int x=0;x<8;x++)if(s&(1<<x)){
                int d=size(U(around[x]&(s|privateMask)));
                if(d>=2)++room[size(U(x))%2];
            }
            int n=size(U(b&~j)),two=(n+room[0]+room[1])/2,three=2*(n+min(room[0],room[1]))/3;
            require(away<=min(two,three) && actual<=size(U(sources))+min(two,three),"degree support loss");
            ++tested;improved+=three<two;tight+=away && away==min(two,three);
            if(!removed)break;
        }
    }
    require(improved && tight,"inactive incidence control");
    cout<<"Free supports tested="<<tested<<" asymmetric improvements="<<improved
        <<" tight nonzero="<<tight<<std::endl;
}

// A generated 55-face whose unique least split must put a 21-edge
// 28-face before a 25-edge 27-face. An edge-order rule loses it.
void uneven(){
    W firstMask=W(7500298130761881238ULL)|(W(672888099873329769ULL)<<64);
    W left=0,right=0;
    for(int i=0;i<64;i++){
        left|=((firstMask>>(2*i))&1)<<i;
        right|=((firstMask>>(2*i+1))&1)<<i;
    }
    Oracle a,b,joined;
    require(size(left)==28 && size(right)==27 && a.inspect(left,0,6) && b.inspect(right,0,6),
            "bad uneven product");
    require(a.edges==21 && b.edges==25 && joined.inspect(left,right,6) && joined.edges==46 &&
            joined.used[6]==0,"unexpected unequal edge ordering");
    for(int i=0;i<6;i++)require(joined.used[i]>0,"tied least split");
    cout<<"Size 55 with 46 edges requires leading 28-face with 21 edges before 27-face with 25."
        <<std::endl;
}

// Delete one terminal label on the second side of the known
// 112-vertex product. This is a dense positive local test at size 111.
void product(){
    const int route[]={2,6,4,12,13,9,1,17,21,23,31,27,26,24};
    W side[2]={};
    for(int v:route)for(int low3=0;low3<8;low3++){
        int u=((v>>1)^(v>>2))&1;
        int other=v^(u?6:0)^1;
        int label=8*((size(U(low3))&1)?other:v)+low3;
        side[label&1]|=W(1)<<(label>>1);
    }
    require((side[1]&(W(1)<<9)) && size(side[1]&full_adj[9])==1,"missing product endpoint");
    side[1]^=W(1)<<9;
    Oracle reference;
    require(reference.inspect(side[0],side[1],7) && reference.edges==103 && !reference.tiny &&
            !reference.used[7] && size(side[0])==56 && size(side[1])==55,"product reference");
    W norm=normal<W,7>(side[0]);
    require(U(norm)==10851019134613218969ULL && U(norm>>64)==435044218502223456ULL,
            "product orientation");
    boundary111::Search s;
    s.total=111;s.goal=103;s.exact=true;s.example=side[1];
    s.maxOppositeEdges[0]=scan::limit(56,52);
    require(s.test(side[0],0,0) && s.answer==side[1],"lost 111 product");
    ++s.goal;
    require(!s.test(side[0],0,0),"accepted an extra product edge");
    accelerated::Filter test;
    require(!test.possible(side[0],side[1],103,221,24),"retained 111 product outside");
    cout<<"Product at 111 vertices recovered at 103 edges, rejected at 104 and rejected outside at 221."
        <<std::endl;
}

int strip(int x,int i){
    return (x&((1<<i)-1))|((x>>(i+1))<<i);
}
void paths(){
    const std::string word=
      "0120314506210650263143210350236210623607406326012632064830263153"
      "2631203623402362016236075063260126320652362013412013261021562102"
      "630210674601206320126048162013512013261021462102630210675601206";
    int path[192]={};
    require(word.size()==191,"wrong supplied path length");
    for(int i=0;i<191;i++){
        int dir=word[i]-'0';
        require(dir>=0 && dir<9,"wrong supplied direction");
        path[i+1]=path[i]^(1<<dir);
        for(int j=0;j<=i;j++)require(path[j]!=path[i+1] &&
            (size(U(path[j]^path[i+1]))==1)==(j==i),"invalid supplied path");
    }

    int positive=0,negative=0,weighted=0,nonzero=0,third=0,saturated=0,bothA=0;
    for(int start=0;start<=40;start+=2)for(int last=start+130;last<192;last+=2){
        int freq[9]={};
        for(int i=start;i<last;i++)++freq[first(U(path[i]^path[i+1]))];
        int k=*std::min_element(freq,freq+9);
        for(int x=0;x<9;x++)if(freq[x]==k)for(int side=0;side<2;side++){
            auto onSide=[&](int i){return ((path[i]>>x)&1)==side;};
            int p=onSide(start)+onSide(last);
            int inner[8]={},E=0;
            for(int i=start;i<last;i++){
                if(!onSide(i) || !onSide(i+1))continue;
                ++inner[first(U(strip(path[i]^path[i+1],x)))];++E;
            }
            if(!E)continue;
            for(int y=0;y<8;y++)if(inner[y]==*std::min_element(inner,inner+8)){
                W outer[2][2]={};
                int ends[2]={};
                for(int i=start;i<=last;i++){
                    int label=strip(path[i],x);
                    int j=(label>>y)&1;
                    outer[!onSide(i)][j]|=W(1)<<strip(label,y);
                    if((i==start || i==last) && onSide(i))++ends[j];
                }
                for(int j=0;j<2;j++){
                    W A=outer[0][j],B=outer[0][1-j],C=outer[1][j];
                    int t=size(A&B),f=0;
                    for(int i=0;i<7;i++)f+=edges(B,i);
                    require(t==inner[y],"inner crossing mismatch");
                    boundary111::Search s;
                    s.exact=true;s.example=B;
                    s.globalMinimum=true;
                    s.minimumC=size(C);
                    s.total=size(A)+size(B);
                    s.goal=E;s.maxOppositeEdges[0]=f;
                    require(s.test(A,t,t) && s.answer==B,"lost real global projection");
                    require(s.J==(A&B) && s.enoughThird(A&C,ends[j]),"actual third face lost");
                    ++positive;
                    nonzero+=k>0;
                    weighted+=s.large;
                    third+=s.frameOn;
                    saturated+=p==2;bothA+=ends[j]==2;
                    s.minimumC=129;
                    require(!s.enoughThird(A&C,ends[j]),"impossible third face accepted");
                    ++s.goal;
                    require(!s.test(A,t,t),"accepted an extra edge");
                    ++negative;
                }
            }
        }
    }
    require(positive && positive==negative && weighted && nonzero && saturated && bothA,"empty projection controls");
    cout<<"Global projection positives="<<positive<<" extra edge rejected="<<negative
        <<" weighted="<<weighted<<" high frame="<<third<<" both endpoints="<<saturated<<" both in A="<<bothA
        <<" positive least width="<<nonzero<<std::endl;
}

// These are local 111-vertex forests, with and without a small
// component. Only the latter can pass the E = 98 tie requirement.
void singleBoundary(int edgesA,int small,int t,W A,W B){
    Oracle o;
    require(o.inspect(A,B,7) && o.edges==98 && o.tiny==small && o.least(7) &&
            size(A)==56 && size(B)==55 && size(A&B)==t,"boundary fixture");
    boundary111::Search s;
    s.exact=true;s.example=B;s.maxOppositeEdges[0]=98-t-edgesA;
    require(s.test(A,t,t) && s.e==edgesA,"local boundary fixture lost");
    s.useTightCase=true;
    require(s.test(A,t,t)==(small==0),"boundary small component rule");
    cout<<"Local E=98 split t="<<t<<" small="<<small<<" passes tight case="<<(small==0)<<std::endl;
}

int main(int argc,char**argv){
    bool full=argc==1;
    require(full || (argc==2 && std::string(argv[1])=="small"),"choose small or no argument");
    init();face_table();join::setup();profiles::setup();supplement::setup();
    scan::checkPolicy();
    if(compareSmall())return 1;
    reference::tables();reference::frames();reference::charges();
    checkStars();
    incidences();uneven();product();
    singleBoundary(52,1,0,W(7595767819297753494ULL)|(W(29720251991497056ULL)<<64),W(10850976251995850345ULL)|(W(7608384716028248214ULL)<<64));
    singleBoundary(52,0,0,W(7595767819297753494ULL)|(W(29720251991497056ULL)<<64),W(10850941069771212393ULL)|(W(7608384715894562966ULL)<<64));
    if(full){
        tiny(3);tiny(4);prism::setup();
        paths();
    }
    return 0;
}
