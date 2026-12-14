// Independent controls for the small catalogues, exact opposite-layer
// decisions, five-face table and path-specific restrictions.
#define CHECKS_ONLY
#include "verify.cpp"

void projections(const int* path);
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
    shared_least::Search s;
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

int compareOuter(){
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
    projections(path);
    accelerated::Filter test;
    test.fixed=true;
    int positive=0,nz=0;
    for(int axis=0;axis<9;axis++)for(int start=0;start<191;start++){
        W s[2][2]={};
        int e[2]={},last=0,k=0;
        for(int i=start;i<192;i++){
            int x=path[i],c=(x>>axis)&1;
            int y=(x&((1<<axis)-1))|((x>>(axis+1))<<axis);
            s[c][y>>7]|=W(1)<<(y&127);
            if(i>start && last==c)++e[c];
            if(i>start && last!=c)++k;
            last=c;
            if(i==start)continue;
            W u=s[0][0]&s[1][0],v=s[0][1]&s[1][1];
            require(size(u)+size(v)==k,"wrong crossing count");
            test.expected[0]=(u&EVEN)|(v&~EVEN);
            test.expected[1]=(u&~EVEN)|(v&EVEN);
            for(int j=0;j<2;j++){
                require(test.possible(s[j][0],s[j][1],e[j],i-start,k),"lost exact subpath");
                ++positive;
                if(k){
                    require(!test.possible(s[j][0],s[j][1],e[j],i-start,k-1),"bad crossing width");
                    ++nz;
                }
            }
        }
    }
    cout<<"All contiguous subpath cuts="<<positive<<" both layers nonempty="<<nz<<std::endl;
    test.fixed=false;
    W a=W(10838359358483032470ULL)|(W(115902218922390ULL)<<64);
    W b=W(7608384069219805590ULL)|(W(7608434193246819945ULL)<<64);
    require(!test.possible(a,b,104,221,24),"stronger filter product");
    require(test.possible(a,b,104,204,24),"lost admissible product relaxation");
    cout<<"Exterior stages "<<test.attempted<<" "<<test.basic<<" "<<test.refined<<std::endl;
    return 0;
}

void allFaces(){
    for(int n:{3,4}){
        int maxMask=1<<(1<<n);
        std::vector<int> legal(maxMask,-1);
        for(int s=0;s<maxMask;s++){
            Oracle o;
            int half=1<<(n-1);
            if(o.inspect(s&((1<<half)-1),s>>half,n-1))legal[s]=o.edges;
        }
        for(int s=0;s<maxMask;s++){
            int g=0;
            for(int y=s;y;y=(y-1)&s)g=max(g,legal[y]);
            require(g==(n==4?best4[s]:profiles::best3[s]),"face maximum");
        }
    }
    for(auto& z:profiles::catalogued){
        int mapped[128];
        for(int i=0;i<128;i++){
            W s=W(1)<<i;
            for(int j=0;j<z.count;j++)s=first_layer::interchange(s,z.p[j],z.q[j]);
            require(size(s)==1,"permuted label");
            mapped[i]=first(s);
        }
        for(int i=0;i<128;i++)for(int j=0;j<7;j++){
            int delta=mapped[i]^mapped[i^(1<<j)];
            require(size(U(delta))==1 && bool(delta<(1<<z.dim))==bool(z.mask&(1<<j)),
                    "profile image");
        }
    }
    cout<<"All Q3 and Q4 complement maxima and 70 axis choices checked."<<std::endl;
}
// Regenerate the weighted table by joining A+C to B+D. Each part is
// checked by the disjoint-set reference above. The crossings induce
// edges between the components of the two parts.
struct Half {
    int mask,dense;
    unsigned char id[16];
};

int findRoot(unsigned char* p,int x){
    while(p[x]!=x)x=p[x];
    return x;
}
bool addsCycle(const Half& l,const Half& r){
    int common=l.mask&r.mask;
    if(!(common&(common-1)))return false;
    unsigned char p[32];
    for(int i=0;i<32;i++)p[i]=i;
    for(;common;common&=common-1){
        int z=first(U(common));
        int a=findRoot(p,l.id[z]),b=findRoot(p,16+r.id[z]);
        if(a==b)return true;
        p[a]=b;
    }
    return false;
}
int address(int a,int b,int j){
    int index=0;
    for(int i=7;i>=0;i--){
        int flag=1<<i;
        int digit=!(a&flag)?0:((j&flag)?4:2);
        index=6*index+digit+bool(b&flag);
    }
    return index;
}
void fiveFaces(){
    std::vector<Half> halves;
    for(int s=0;s<65536;s++){
        Oracle o;
        if(!o.inspect(s&255,s>>8,3))continue;
        Half h{s,0,{}};
        for(int i=0;i<16;i++){
            if(o.degree[i]==2)h.dense|=1<<i;
            h.id[i]=o.root(i);
        }
        halves.push_back(h);
    }
    int q[256]={};
    for(int a=0;a<256;a++)for(int i=0;i<8;i++)for(int j=0;j<i;j++)
        if((a&(1<<i)) && (a&(1<<j)) && size(U(i^j))==1)++q[a];

    std::vector<int> exact(prism::count,-9999);
    U count=0;
    for(const auto& l:halves)for(const auto& r:halves){
        if((l.mask&r.dense) || (l.dense&r.mask) || addsCycle(l,r))continue;
        int a=l.mask&255,c=l.mask>>8,b=r.mask&255,d=r.mask>>8;
        int score=4*size(U(b))+2*(q[b]+q[c]+q[d]+size(U(c&d))-size(U(a&c))-size(U(b&d)));
        auto &e=exact[address(a,b,a&c)];
        e=max(e,score);
        ++count;
    }
    int compared=0,optional=0,penalty=0;
    for(int a=0;a<256;a++)for(int b=0;b<256;b++){
        for(int requested=a;;requested=(requested-1)&a){
            int index=address(a,b,requested),best=-9999;
            int sameCross=-9999,sameFree=-9999;
            for(int keep=b&~a;;keep=(keep-1)&(b&~a)){
                for(int actual=requested;;actual=(actual-1)&requested){
                    int score=exact[address(a,(a&b)|keep,actual)]-3*size(U(requested^actual));
                    best=max(best,score);
                    if(requested==actual)sameCross=max(sameCross,score);
                    if(keep==(b&~a))sameFree=max(sameFree,score);
                    if(!actual)break;
                }
                if(!keep)break;
            }
            require(prism::M[index]==best,"weighted table differs");
            ++compared;
            optional+=best>sameFree;
            penalty+=best>sameCross;
            if(!requested)break;
        }
    }
    require(compared==prism::count && optional && penalty,"weighted table controls");
    cout<<"Alternative Q5 join forests="<<count<<" compared="<<compared
        <<" free relaxations needed="<<optional<<" endpoint relaxations needed="<<penalty<<std::endl;
}

int strip(int x,int i){
    return (x&((1<<i)-1))|((x>>(i+1))<<i);
}
// Use real induced subpaths as positive controls for the global screens.
// Choose an actual least outer cut followed by an actual least inner cut.
void projections(const int* path){
    int positive=0,negative=0,weighted=0,nonzero=0;
    for(int start=0;start<=40;start+=2)for(int last=start+130;last<192;last+=3){
        int freq[9]={};
        for(int i=start;i<last;i++)++freq[first(U(path[i]^path[i+1]))];
        int k=*std::min_element(freq,freq+9);
        for(int x=0;x<9;x++)if(freq[x]==k)for(int side=0;side<2;side++){
            int inner[8]={},E=0;
            for(int i=start;i<last;i++){
                if(((path[i]>>x)&1)!=side || ((path[i+1]>>x)&1)!=side)continue;
                ++inner[first(U(strip(path[i]^path[i+1],x)))];++E;
            }
            if(!E)continue;
            int y=int(std::min_element(inner,inner+8)-inner);
            W layer[2]={};
            for(int i=start;i<=last;i++)if(((path[i]>>x)&1)==side){
                int label=strip(path[i],x);
                layer[(label>>y)&1]|=W(1)<<strip(label,y);
            }
            if(size(layer[0])<size(layer[1]))std::swap(layer[0],layer[1]);
            int t=size(layer[0]&layer[1]),f=0;
            for(int i=0;i<7;i++)f+=edges(layer[1],i);
            require(t==inner[y],"inner crossing mismatch");
            shared_least::Search s;
            s.exact=true;s.example=layer[1];
            s.globalMinimum=true;
            s.total=size(layer[0])+size(layer[1]);
            s.goal=E;s.maxOppositeEdges[0]=f;
            require(s.test(layer[0],t,t) && s.answer==layer[1],"lost real global projection");
            ++positive;
            nonzero+=k>0;
            weighted+=s.large;
            ++s.goal;
            require(!s.test(layer[0],t,t),"accepted an extra edge");
            ++negative;
        }
    }
    require(positive && positive==negative && weighted && nonzero,"empty projection controls");
    cout<<"Global projection positives="<<positive<<" extra edge rejected="<<negative
        <<" weighted="<<weighted<<" positive least width="<<nonzero<<std::endl;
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
                shared_least::Search s;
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

int main(int argc,char**argv){
    bool full=argc==1;
    require(full || (argc==2 && std::string(argv[1])=="small"),"choose small or no argument");
    init();face_table();join::setup();profiles::setup();
    for(int x=0;x<128;x++){
        W u=W(1)<<x;
        int c=size(U(x))%2;
        require(((u&EVEN)!=0)==(c==0),"parity");
        require(join::unfold(join::fold(u,c),c)==u,"fold");
        require(join::unfold(join::neighbours[x%64],1-c)==full_adj[x],"folded adjacency");
    }
    if(compareSmall())return 1;
    allFaces();
    if(full){
        tiny(3);tiny(4);
        prism::setup();
        fiveFaces();
        checkStars();
        if(compareOuter())return 1;
    }
    return 0;
}
