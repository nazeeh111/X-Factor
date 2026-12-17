// Test the order and direction screens on all 35 choices of the four
// internal axes, with two translations. Look up each original first side.
#define EXPERIMENT_AS_LIBRARY
#include "spatial.cpp"
#include "examples.hpp"
#include "extra.hpp"
#include "selector.hpp"
namespace replay_cases{
using namespace ind;
set<Mask> required;
int examples=0,groups=0,transformed=0;
int active_level[3]={};
void exercise(Mask a,Mask b){
    Graph g;ensure(g.inspect(a,b,7)&&g.vertices==111&&g.edges>=99&&g.small<=1,"known case");
    int t=g.uses[7],nA=size128(a),e=q7.count(a);
    ensure(e>=49&&t==*min_element(g.uses,g.uses+8),"high example");
    ensure(q7.count(b)<=e-(nA==55),"orientation");
    ++examples;required.insert(q7.canonical(a));
    for(int weak=0;weak<128;weak++)if(pop(weak)==3){
        int order[7],next=0;
        for(int v:{1,0})for(int i=0;i<7;i++)if(((weak>>i)&1)==v)order[i]=next++;
        for(int delta:{0,103}){
            Mask x=0,y=0;
            for(int i=0;i<128;i++){
                int z=delta;
                for(int j=0;j<7;j++)if(i&(1<<j))z^=1<<order[j];
                x|=((a>>i)&1)<<z;y|=((b>>i)&1)<<z;
            }
            Graph h;ensure(h.inspect(x,y,7)&&h.edges==g.edges&&h.small==g.small&&h.uses[7]==t,"isometry");
            for(int j=0;j<7;j++)ensure(h.uses[order[j]]==g.uses[j],"axis identity");
            ensure(criterion::active(x,nA,e,55,true)&(1<<t),"four-axis choice");
            ensure(criterion::active(x,nA,e,55,false)&(1<<t),"axis preference");
            Partner part;part.exact=true;part.witness=y;part.split=48;
            ensure(part.run(x,111,g.edges,1,1<<t)&&part.answer==y,"lost transformed witness");
            ++transformed;++active_level[t];
        }
        ++groups;
    }
}
void check_lists(){
    int targets=int(required.size());
    for(string path:{"accepted55.bin","first56-other.bin","first56-regular.bin"}){
        ifstream in(path,ios::binary);Word size;
        ensure(bool(in.read((char*)&size,8)),"file");
        for(Word i=0;i<size;i++){
            Mask a;ensure(bool(in.read((char*)&a,16)),"entry");
            if(q7.count(a)>=49)required.erase(q7.canonical(a));
        }
        ensure(in.peek()==char_traits<char>::eof(),"trailing bytes");
    }
    ensure(required.empty()&&targets>=2,"missing control class");
    cout<<"Original placements="<<examples<<" first classes="<<targets<<" face choices="<<groups
        <<" transformed="<<transformed<<" width zero="<<active_level[0]<<" width one="<<active_level[1]<<endl;
}
}
int main(){
    using namespace replay_cases;
    setup();initializeAxes();envelope::initialize();local::setup();
    occupancy::init();projected::setup();filter::init();
    for(auto x:testRows)exercise(Mask(x.a)|(Mask(x.b)<<64),Mask(x.c)|(Mask(x.d)<<64));
    for(auto x:extraRows)exercise(Mask(x.a)|(Mask(x.b)<<64),Mask(x.c)|(Mask(x.d)<<64));
    check_lists();
}
