// Compile with the reviewed packet's "code" directory on the include path.
// All expected masks, paths, local forest validity and slot limits come from separate routines.
#include "fasttiles.hpp"
#include <cassert>
#include <iomanip>
#include <iostream>
#include <numeric>
using W = std::uint64_t;
using Big = __uint128_t;
using Four = std::array<W,4>;
using Halves = std::array<Big,2>;

int pc(unsigned a){return __builtin_popcount(a);}
bool has(const Four& a,int v){return (a[v/64]>>(v%64))&1;}
int degree(const Four& a,int v,int dim){
    int r=0;
    for(int j=0;j<dim;j++) r+=has(a,v^(1<<j));
    return r;
}
Halves split(const Four& a){
    return {Big(a[0]) | (Big(a[1])<<64),Big(a[2]) | (Big(a[3])<<64)};
}

// Build the exact forest edge table by maximizing over subsets using a subset transform.
struct Forest {
    bool ok=true;
    int edges=0;
    unsigned full=0;
    Forest(unsigned m){
        int group[16],d[16]={};
        std::iota(group,group+16,0);
        for(int v=0;v<16;v++)if((m>>v)&1)for(int u=0;u<v;u++)if((m>>u)&1 && pc(u^v)==1){
            int a=group[u], b=group[v];
            if(a==b || ++d[u]>2 || ++d[v]>2){ok=false;return;}
            for(int& g:group)if(g==b)g=a;
            edges++;
        }
        for(int i=0;i<16;i++)if(d[i]==2)full|=1u<<i;
    }
};
struct Best{
    int n=-1;
    unsigned some=0,all=0;
    void relax(Best b){
        if(b.n>n)*this=b;
        else if(b.n==n){some|=b.some;all&=b.all;}
    }
};
void faces(){
    std::vector<Forest> f;
    std::vector<int> edge(65536,-1);
    std::vector<unsigned> anchors;
    for(unsigned s=0;s<65536;s++){
        f.emplace_back(s);
        assert(q4.ok(s)==f[s].ok);
        if(f[s].ok){
            edge[s]=f[s].edges;
            if(!f[s].edges && pc(s)<=2)anchors.push_back(s);
        }
    }
    for(int b=1;b<65536;b*=2)for(int s=b;s<65536;s++)if(s&b)
        edge[s]=std::max(edge[s],edge[s^b]);
    int strict=0;
    for(int s=0;s<65536;s++){
        assert(edge[s]<=ind::upper4[s]);
        strict+=edge[s]<ind::upper4[s];
        if(s<256)assert(edge[s]<=ind::upper3[s]);
    }
    int checked=0,tied=0;
    for(unsigned j:anchors){
        std::vector<Best> z(65536);
        for(unsigned s=0;s<65536;s++)if((s&j)==j && f[s].ok && !(f[s].full&j))
            z[s]={pc(s),s,s};
        for(unsigned b=1;b<65536;b*=2)if(!(j&b))for(unsigned s=b;s<65536;s++)if(s&b)
            z[s].relax(z[s^b]);
        ind::occupancy::Bank packet(j);
        for(unsigned s=0;s<65536;s++)if((s&j)==j){
            auto& r=packet.cells[s];
            assert(r.maximum==z[s].n && r.needed==z[s].all && r.allowed==z[s].some);
            checked++;
            tied+=z[s].all!=z[s].some;
        }
    }
    std::cout<<"Q3+Q4 edge upper tables compared 65792, strict Q4 bounds "<<strict
             <<", occupancy anchors "<<anchors.size()<<", masks "<<checked<<", nonunique "<<tied<<std::endl;
}

long ordinary=0, flexible=0, skipped=0, tight=0;
void vacancy(const Four& s){
    // For each colour, enumerate all legal subsets of omitted ordinary A tips.
    // Use explicit label neighbours and compare against the optimized bounds.
    auto halves=split(s);
    ind::Partner job;
    job.A=ind::decompose(halves[0]);job.H={~job.A[0],~job.A[1]};job.iso={};job.ends={};
    for(int v=0;v<128;v++)if(has(s,v)){
        int d=degree(s,v,7);
        if(d<2)(d?job.ends:job.iso)[pc(v)%2]|=W(1)<<(v/2);
    }
    auto j=ind::decompose(halves[0]&halves[1]);
    for(int c=0;c<2;c++){
        std::vector<int> tips,stubs;
        int cost=0,cap[2];
        for(int v=0;v<128;v++)if(has(s,v) && pc(v)%2==c && degree(s,v,8)<=1){
            stubs.push_back(v);
            if(degree(s,v,8)==0)cost++;
            else tips.push_back(v);
        }
        assert(cost<=2);
        job.vacancy(c,j[c],cap);
        auto test=[&](int i,int k){
            int count=0,intersection=0;
            int contacts[128]={},source[128]={};
            for(int v:stubs)if(v!=i && v!=k){
                count++;
                intersection+=has(s,v+128);
                for(int h=1;h<=64;h*=2){
                    int u=v^h;
                    contacts[u]++;
                    source[u]=v;
                }
            }
            bool live[128]={},single[128]={};
            int free=0,choices=0,hits=0;
            for(int u=0;u<128;u++)if(pc(u)%2!=c && !has(s,u)){
                if(!contacts[u]){free++;continue;}
                hits++;
                if(contacts[u]>2)continue;
                choices++;
                if(contacts[u]==1)single[source[u]]=true;
                for(int v:stubs)if(v!=i && v!=k && pc(v^u)==1)live[v]=true;
            }
            if(hits-intersection>30){skipped++;return;}
            tight+=hits-intersection==30;
            assert(cap[1]>=2*count+free);
            flexible++;
            if(!cost && i<0){
                int m=std::accumulate(live,live+128,0),d=std::accumulate(single,single+128,0);
                assert(cap[0]>=count+free+std::min(choices,(m+d)/2));
                ordinary++;
            }
        };
        test(-1,-1);
        if(cost<2)for(int a:tips){
            test(a,-1);
            if(!cost)for(int b:tips)if(a<b)test(a,b);
        }
    }
}

long bins[3]={},cases=0,totalrows=0;
int check(const Four& s,int expected=-1,const Four* t=nullptr){
    auto ab=split(s);
    ext::Bound shape(ext::Set{{ab[0],ab[1]}});
    auto fast=projected::Fast(shape).run();
    auto slow=shape.analyze();
    projected::agree(fast,slow);
    filter::Profile raw;raw.labels(ab[0],ab[1]);
    assert(raw.bound(110)>=fast.maximum);
    // Reconstruct row fields from actual 8-bit graph degrees, bypassing the walk.
    tile::Search::State state{};
    unsigned a[8]={},full[8]={},some[8]={};
    for(int v=0;v<256;v++)if(has(s,v)){
        int f=v%8;
        unsigned label=1u<<((v%128)/8);
        if(v<128){
            a[f]|=label;
            if(degree(s,v,7))some[f]|=label;
            if(degree(s,v,7)==2)full[f]|=label;
        }else{
            state.mask[f]|=label;
            if(degree(s,v,8))state.once[f]|=label;
            if(degree(s,v,8)==2)state.full[f]|=label;
        }
    }
    filter::Profile rows;rows.fromRows(state,a,full,some);
    for(int c=0;c<2;c++){
        assert(raw.j[c]==rows.j[c] && raw.h[c]==rows.h[c] && raw.iso[c]==rows.iso[c]);
    }
    totalrows+=8;
    if(t){
        auto cd=split(*t);
        ext::Set trueOther{{cd[0],cd[1]}};
        int size=trueOther.count();
        assert(raw.bound(size)>=size);
        assert(fast.byP[expected]>=size);
        auto fixed=shape.analyze(&trueOther);
        assert(fixed.byP[expected]>=size);
        bins[expected]++;
    }
    vacancy(s);
    cases++;
    return fast.maximum;
}

// Two masks found by a Q5 path DFS and subset search. Every variant of Y
// is disjoint from X. The complete Q8 forest is verified again at each call.
constexpr unsigned X=0x1e54b08b;
constexpr unsigned Y[4]={0xc18b4b70,0xa18b4e70,0xa18b4b70,0xe10b0e74};
void products(){
    int total=0,e98=0,low=0,dyads=0,above=0,peak=-1;
    for(int pattern=0;pattern<256;pattern++){
        Four s{};
        int opt=pattern;
        for(int index=0;index<8;index++){
            unsigned w=X;
            if(pc(index)&1){w=Y[opt%4];opt/=4;}
            assert(pc(w)==14 && (w==X || !(w&X)));
            s[index/2]|=W(w)<<(32*(index%2));
        }
        // Deleting any internal vertex loses two edges and makes two paths.
        int start=(pattern*73+41)%256;
        while(!has(s,start)||degree(s,start,8)!=2)start=(start+1)%256;
        s[start/64]^=W(1)<<(start%64);
        auto ab=split(s);
        ind::Graph profile;
        assert(profile.inspect(ab[0],ab[1],7) && profile.vertices==111);
        if(profile.edges<98 || profile.small>2)continue;
        assert(profile.uses[7]==0);
        int ea=q7.count(ab[0]),eb=q7.count(ab[1]);
        if(ind::size128(ab[0])!=56){std::swap(ab[0],ab[1]);std::swap(ea,eb);}
        if(ea<=42 || eb>std::max(ea,48)){
            std::swap(ab[0],ab[1]);std::swap(ea,eb);
        }
        int a=ind::size128(ab[0]);
        assert(ea>=99-a && eb<=basis::cap(a,ea));
        assert(basis::active(ab[0],a,ea)&1);
        int v=check(s);
        peak=std::max(peak,v);above+=v>=110;
        total++;e98+=profile.edges==98;low+=profile.small>0;
        for(int x=0;x<256;x++)if(has(s,x)&&degree(s,x,8)==1)
            for(int b=1;b<256;b*=2)if(x<(x^b) && has(s,x^b) && degree(s,x^b,8)==1)dyads++;
    }
    assert(e98 && low && dyads);
    std::cout<<"Generated Q8 order 111 product deletions "<<total<<" E98 "<<e98<<" with small components "<<low
             <<" dyads "<<dyads<<" highest opposite cap "<<peak<<" reaching 110 "<<above<<std::endl;
}
// Verify the four simultaneous inequalities on legal Q6 faces, with known C,D.
// Independently count every edge using original vertex labels.
void prices(){
    int tested[3]={},strict[3]={},dense=0,sparse=0,negative=0;
    for(unsigned z:Y)for(int x=0;x<6;x++)for(int y=0;y<6;y++)if(y!=x){
        assert((X&z)==0 && q5.ok(X) && q5.ok(z));
        for(int flip=0;flip<4;flip++){
            W m=0;
            for(int u=0;u<64;u++)if(((u>=32?z:X)>>(u%32))&1u){
                int v=0,pos=0;
                for(int j=0;j<6;j++)if(j!=x && j!=y)v|=((u>>j)&1)<<(pos++);
                int top=((((u>>x)&1)*2) | ((u>>y)&1))^flip;
                m|=W(1)<<(v+16*top);
            }
            for(int remove: {0,4}){
                W w=m;
                for(int i=0;i<remove;i++)w&=~(W(1)<<(32+__builtin_ctzll(w>>32)));
                unsigned a=w&65535,b=(w>>16)&65535,c=(w>>32)&65535,d=(w>>48)&65535;
                if(pc(a)<6 || pc(b)<6)continue;
                int h=0,Xn=0,Yn=0,n=0;
                int used[16]={};
                for(int i=0;i<64;i++)if((w>>i)&1){
                    n+=i>=32;
                    for(int j=0;j<i;j++)if(((w>>j)&1) && pc(i^j)==1){
                        if(i<32 && j<16){used[j]++;if(i<16)used[i]++;}
                        if((i^j)==32)Xn++;
                        else if((i^j)==16)Yn++;
                        else h++;
                    }
                }
                dense+=n>=12;sparse+=n<12;
                unsigned pool=a&c,extra=0;
                for(int k=0;k<16;k++)if((a>>k&1) && !(c>>k&1) && used[k]<2)extra|=1u<<k;
                for(int misses=0;misses<=2;misses++){
                    int cost[4],one[4],two[4];
                    joint::bound(a,b,a^pool,0,cost,one,two);
                    bool needs=false;
                    for(int idx=0;idx<4;idx++){
                        int actual=h+joint::lam[idx]*(14-n)+joint::mu[idx]*Xn+joint::nu[idx]*Yn;
                        int paid=cost[idx]-(misses==0?0:misses==1?one[idx]:two[idx]);
                        assert(paid<=actual);
                        needs |= cost[idx]>actual;
                        negative += actual<0;
                    }
                    tested[misses]++;strict[misses]+=needs;
                    if(!extra)break;
                    pool|=extra&-extra;
                    extra&=extra-1;
                }
            }
        }
    }
    assert(dense && sparse && tested[2]);
    std::cout<<"Local charge comparisons on Q6, opposite order at least 12 "<<dense<<", less than 12 "<<sparse
             <<", with omissions 0/1/2 "<<tested[0]<<"/"<<tested[1]<<"/"<<tested[2]
             <<", needing credit "<<strict[0]<<"/"<<strict[1]<<"/"<<strict[2]
             <<", negative actual prices "<<negative<<std::endl;
}

#include "boundary.hpp"
int main(int argc,char** argv){
    static_assert(sizeof(W)==8);
    tile::init();
    assert(argc==2);
    boundary::verify(argv[1]);
    faces();
    prices();
    Four s,t;
    int p;
    while(std::cin>>s[0]){
        for(int i=1;i<4;i++)std::cin>>s[i];
        for(auto& y:t)std::cin>>y;
        std::cin>>p;
        assert(std::cin && p>=0 && p<=2);
        check(s,p,&t);
    }
    assert(std::cin.eof() && cases==250);
    std::cout<<"Q9 witness comparisons by endpoints "<<bins[0]<<" "<<bins[1]<<" "<<bins[2]<<std::endl;
    products();
    assert(tight && skipped && ordinary && flexible);
    std::cout<<"C++ screen/attachment checks "<<cases<<" rows "<<totalrows
             <<" ordinary "<<ordinary<<" flexible "<<flexible<<" gap30 "<<tight
             <<" gap>30 outside test "<<skipped<<std::endl;
    std::cout<<"CPU seconds "<<double(std::clock())/CLOCKS_PER_SEC<<std::endl;
}
