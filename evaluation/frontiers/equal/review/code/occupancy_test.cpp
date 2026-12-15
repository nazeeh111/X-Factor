// Direct four-face controls, then exact labelled 111-vertex controls.
#define EXPERIMENT_AS_LIBRARY
#include "spatial.cpp"
#include "examples.hpp"
#include "extra.hpp"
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
void examples(){
    int positive=0,negative=0,others=0;
    auto one=[&](Mask a,Mask b,bool fixed){
        Graph g;
        ensure(g.inspect(a,b,7)&&g.vertices==111&&g.edges>=99&&g.small<=1&&g.uses[7]<=1,
               "bad control");
        Partner p;p.split=48;p.exact=true;p.witness=b;
        bool hit=p.run(a,111,g.edges,1,1<<g.uses[7]);
        if(fixed)ensure(hit&&p.answer==b,"lost positive trial");
        if(hit){
            ++positive;
            ensure(!p.run(a,111,g.edges+1,1,1<<g.uses[7]),"wrong edge floor");
            ensure(!p.run(a,111,g.edges,1,1<<(1-g.uses[7])),"wrong width");
            negative+=2;
        }else ++others;
    };
    for(auto x:testRows)one(Mask(x.a)|(Mask(x.b)<<64),Mask(x.c)|(Mask(x.d)<<64),true);
    for(auto x:extraRows)one(Mask(x.a)|(Mask(x.b)<<64),Mask(x.c)|(Mask(x.d)<<64),false);
    cout<<"Placement controls="<<positive<<" stricter negatives="<<negative
        <<" additional vacancy exclusions="<<others<<endl;
}
}
int main(){
    ind::setup();ind::initializeAxes();envelope::initialize();ind::local::setup();
    ind::occupancy::init();projected::setup();filter::init();
    check_occupancy::arrays();check_occupancy::examples();
}
