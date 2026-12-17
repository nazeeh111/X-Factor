// Independent count of labelled Q6 forests by size and edge count.
// Input is the list of size-28 through size-32 representatives produced
// by the main catalogue builder. No solver headers are used here.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_set>
#include <vector>

using Mask = uint64_t;
using Count = uint64_t;
void check(bool ok,const char* why){ if(!ok)throw std::runtime_error(why); }
int weight(Mask u){ return __builtin_popcountll(u); }
int head(Mask u){ return __builtin_ctzll(u); }

struct Graph {
    int parent[64],degree[64],edges;
    std::array<int,6> counts;
    int component(int x){
        while(parent[x]!=x){
            parent[x]=parent[parent[x]];
            x=parent[x];
        }
        return x;
    }
    bool accepts(Mask s){
        edges=0;
        counts.fill(0);
        for(Mask mask=s;mask;mask&=mask-1){
            int i=head(mask);
            parent[i]=i;
            degree[i]=0;
            // Only neighbours with smaller labels. Their disjoint sets
            // and degrees have already been initialized.
            for(int x=i;x;x&=x-1){
                int bit=x&-x,j=i-bit;
                if(!((s>>j)&1))continue;
                if(++degree[i]>2 || ++degree[j]>2)return false;
                int a=component(i),b=component(j);
                if(a==b)return false;
                parent[a]=b;
                ++edges;
                ++counts[head(bit)];
            }
        }
        return true;
    }
};
struct Face { uint32_t mask,inside; int edges; };
Face small(uint32_t s,const Graph& g){
    uint32_t inside=0;
    for(uint32_t u=s;u;u&=u-1)if(g.degree[head(u)]==2)inside|=uint32_t(1)<<head(u);
    return {s,inside,g.edges};
}
std::vector<Face> four[9],five[17];
using Histogram = std::array<std::array<Count,33>,33>;
Histogram labelled{},expanded{};

void prepare(){
    Graph g;
    for(uint32_t s=0;s<65536;s++)if(g.accepts(s)){
        int n=weight(s);
        check(n<=8,"Q4 size");
        four[n].push_back(small(s,g));
    }
    for(int l=4;l<=8;l++)for(int r=12-l;r<=8;r++)
        for(auto a:four[l])for(auto b:four[r]){
            if((a.inside&b.mask)||(a.mask&b.inside))continue;
            uint32_t s=a.mask|(b.mask<<16);
            if(g.accepts(s))five[l+r].push_back(small(s,g));
        }
    for(int n=12;n<=16;n++)
        std::cout<<"Direct Q5 n="<<n<<" labelled="<<five[n].size()<<std::endl;
}

// The five bit flips and four adjacent swaps generate the Q5 group.
// Traverse images from each new orbit once, retaining all orientations
// on the partner side. The orbit cardinality restores the first labels.
Count closure(uint32_t start,std::unordered_set<uint32_t>& visited){
    std::vector<uint32_t> list{start};
    check(visited.insert(start).second,"repeated Q5 orbit");
    for(size_t i=0;i<list.size();i++)for(int j=0;j<9;j++){
        uint32_t next=0;
        for(uint32_t u=list[i];u;u&=u-1){
            int p=head(u);
            if(j<5)p^=1<<j;
            else{
                int b=j-5;
                if(((p>>b)^(p>>(b+1)))&1)p^=3<<b;
            }
            next|=uint32_t(1)<<p;
        }
        if(visited.insert(next).second)list.push_back(next);
    }
    check(3840%list.size()==0,"invalid Q5 orbit size");
    return list.size();
}
void direct(){
    Graph g;
    for(int l=14;l<=16;l++){
        std::unordered_set<uint32_t> visited;
        int classes=0;
        for(auto a:five[l]){
            if(visited.count(a.mask))continue;
            ++classes;
            Count orbit=closure(a.mask,visited);
            for(int r=28-l;r<=l;r++){
                Count factor=orbit*(l==r?1:2);
                for(auto b:five[r]){
                    if((a.inside&b.mask)||(a.mask&b.inside))continue;
                    int e=a.edges+b.edges+weight(a.mask&b.mask);
                    if(l+r==28 && e<16)continue;
                    Mask united=Mask(a.mask)|(Mask(b.mask)<<32);
                    if(g.accepts(united)){
                        check(e==g.edges,"wrong direct edge total");
                        labelled[l+r][e]+=factor;
                    }
                }
            }
        }
        check(visited.size()==five[l].size(),"missing Q5 orbit image");
        std::cout<<"Q5 n="<<l<<" orbits="<<classes<<std::endl;
    }
}

// Every supplied mask is required to have sorted direction counts.
// Try every permutation preserving that order and every literal XOR
// translation. This simultaneously checks normal form and stabilizer.
Count orbitSize(Mask s,const std::array<int,6>& counts){
    check(std::is_sorted(counts.begin(),counts.end()),"Q6 directions");
    std::array<int,6> order{0,1,2,3,4,5};
    int stabilizer=0;
    do{
        bool aligned=true;
        for(int j=0;j<6;j++)if(counts[j]!=counts[order[j]])aligned=false;
        if(!aligned)continue;
        int point[32],length=0;
        for(Mask u=s;u;u&=u-1){
            int i=head(u),y=0;
            for(int j=0;j<6;j++)if(i&(1<<j))y|=1<<order[j];
            point[length++]=y;
        }
        for(int shift=0;shift<64;shift++){
            Mask image=0;
            for(int j=0;j<length;j++)image|=Mask(1)<<(shift^point[j]);
            check(image>=s,"Q6 representative is not minimal");
            stabilizer+=image==s;
        }
    }while(std::next_permutation(order.begin(),order.end()));
    check(stabilizer>0 && 46080%stabilizer==0,"invalid Q6 stabilizer");
    return 46080/stabilizer;
}
void verify(){
    int n,classes[33]={};
    Mask s;
    Graph g;
    std::unordered_set<Mask> seen;
    while(std::cin>>n>>s){
        check(n>=28 && n<=32 && weight(s)==n && g.accepts(s),"invalid Q6 input");
        check((n!=28 || g.edges>=16) && seen.insert(s).second,"duplicate or low Q6 class");
        expanded[n][g.edges]+=orbitSize(s,g.counts);
        ++classes[n];
    }
    check(std::cin.eof(),"malformed Q6 input");
    prepare();
    direct();
    int bins=0;
    for(int k=28;k<=32;k++){
        Count sum=0;
        for(int e=0;e<k;e++){
            check(labelled[k][e]==expanded[k][e],"Q6 labelled count differs");
            bins+=labelled[k][e]!=0;
            sum+=labelled[k][e];
        }
        check(sum && classes[k],"empty Q6 size");
        std::cout<<"Verified Q6 n="<<k<<" classes="<<classes[k]<<" labelled="<<sum<<std::endl;
    }
    std::cout<<"Verified nonempty size and edge groups="<<bins<<std::endl;
}

int main(){
    try{
        verify();
        return 0;
    }catch(const std::exception& failure){
        std::cerr<<failure.what()<<std::endl;
        return 1;
    }
}
