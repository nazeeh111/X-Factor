// Direct occupancy and labelled four- and five-cube profile controls.
#define EXPERIMENT_AS_LIBRARY
#include "direct3.cpp"
namespace check_occupancy {
using namespace ind;
struct Good {unsigned mask,full;int n;};
vector<Good> good;
bool labelled(unsigned m,unsigned& full){
    int degree[16]={},parent[16];
    full=0;
    for(int i=0;i<16;i++)parent[i]=i;
    auto root=[&](int x){while(parent[x]!=x)x=parent[x];return x;};
    for(int i=0;i<16;i++)if(m&(1u<<i))
        for(int j=0;j<i;j++)if((m&(1u<<j))&&pop(i^j)==1){
            if(++degree[i]>2||++degree[j]>2)return false;
            if(root(i)==root(j))return false;
            parent[root(i)]=root(j);
        }
    for(int i=0;i<16;i++)if(degree[i]==2)full|=1u<<i;
    return true;
}
void arrays(){
    for(unsigned m=0;m<65536;m++){
        unsigned full=0;
        bool exact=labelled(m,full);
        ensure(exact==q4.ok(m),"four-face feasibility mismatch");
        if(!exact)continue;
        ensure(full==(m&local::q4degs[m]),"four-face slots");
        good.push_back({m,full,pop(m)});
    }
    int groups=0,entries=0,ties=0,denied=0;
    uint32_t seed=17;
    for(const auto& anchor:good)if(anchor.n<=2&&q4.count(anchor.mask)==0){
        unsigned j=anchor.mask;
        occupancy::Bank bank(j);
        ++groups;
        for(int trial=0;trial<50;trial++){
            seed=1664525u*seed+1013904223u;
            unsigned m=trial==0?65535:(trial==1?j:(seed>>16)|j);
            int n=-1,same=0;unsigned needed=0,allowed=0;
            for(auto g:good)if(!(g.mask&~m)&&(j&g.mask)==j&&!(g.full&j)){
                if(g.n>n){needed=allowed=g.mask;n=g.n;same=1;}
                else if(g.n==n){needed&=g.mask;allowed|=g.mask;++same;}
            }
            const auto& s=bank.cells[m];
            ensure(s.maximum==n&&s.needed==needed&&s.allowed==allowed,"wrong residual maximum");
            ties+=same>1;denied+=n<pop(m);++entries;
        }
    }
    ensure(groups==105&&entries==5250&&ties&&denied,"required table controls");
    cout<<"Face masks="<<good.size()<<" anchors="<<groups<<" sampled maxima="<<entries
        <<" ties="<<ties<<" below cardinality="<<denied<<endl;
}
// Independent labelled five-cube graph check for each pair of face masks.
bool forests(unsigned a,unsigned b,unsigned& open,unsigned& fresh){
    unsigned w=a|(b<<16);
    int parent[32],degree[32]={};
    iota(parent,parent+32,0);
    auto root=[&](int i){while(parent[i]!=i)i=parent[i];return i;};
    open=fresh=0;
    for(unsigned q=w;q;q&=q-1){
        int i=__builtin_ctz(q);
        for(int j=0;j<5;j++)if(i&(1<<j)){
            int n=i^(1<<j);
            if(!(w>>n&1))continue;
            if(++degree[i]>2 || ++degree[n]>2)return false;
            int k=root(n),p=root(i);
            if(k==p)return false;
            parent[k]=p;
        }
    }
    for(int i=16;i<32;i++)if(w>>i&1){
        open|=(degree[i]<2)<<(i-16);
        fresh|=(degree[i]==0)<<(i-16);
    }
    return true;
}
void faces(){
    set<unsigned> classes;
    for(const auto& v:good)classes.insert(unsigned(q4.canonical(v.mask)));
    int valid=0,covered=0;
    for(unsigned a:classes){
        struct Possibility { unsigned b,open,fresh;int h,n; };
        vector<Possibility> possible[256];
        for(const auto& s:good){
            unsigned j=s.mask&a,open,fresh;
            if(!forests(a,s.mask,open,fresh))continue;
            int slot=0,i=0;
            for(int q=0;q<16;q++)if(a>>q&1)slot|=((j>>q)&1)<<i++;
            possible[slot].push_back({s.mask,open,fresh,q4.count(s.mask),s.n});
            valid++;
        }
        auto& t=*local::build(a);
        for(int k=0;k<(1<<pop(a));k++){
            const auto& v=t.entries[k];
            const auto& list=possible[k];
            if(list.empty())continue;
            ++covered;
            int m=0;
            for(auto q:list)m=max(m,q.n);
            ensure(m==int(v.profile&255),"maximum");
            for(int i=1;i<=5;i++){
                int low=999;
                for(auto q:list)low=min(low,q.h+i*(8-q.n));
                ensure(low==int((v.profile>>(8+9*(i-1)))&511),"energy");
            }
            for(int slack=0;slack<=2;slack++){
                unsigned may=0,must=65535,open=0,fresh=0;
                for(auto q:list)if(q.n>=m-slack){
                    may|=q.b;must&=q.b;open|=q.open;fresh|=q.fresh;
                }
                ensure(may==v.may[slack]&&must==v.must[slack]&&open==v.possible[slack]&&fresh==v.fresh[slack],"slot masks");
            }
        }
    }
    cout<<"Q4 classes="<<classes.size()<<" Q5 pairs="<<classes.size()*good.size()<<" valid="<<valid<<" profiles="<<covered<<endl;
}
}
int main(){
    check219::init();
    check_occupancy::arrays();
    check_occupancy::faces();
}
