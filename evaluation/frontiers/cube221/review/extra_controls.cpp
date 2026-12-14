#define COMPARE_ONLY
#include "parity.cpp"
#include "more/search.hpp"
#include "more/extension.hpp"
#include "more/bit_extension.hpp"
#include "more/screen.hpp"
namespace regression {
using namespace ind;
void localG(){
    Partner p;
    Word positives=0,partial=0,tight=0;
    for(int a=0;a<256;a++)for(int b=0;b<256;b++){
        Graph graph;
        if(!graph.inspect(a,b,3))continue;
        ++positives;
        Pair A=decompose(a),B=decompose(b),h={15^A[0],15^A[1]},u{},actual{};
        p.J=decompose(a&b);p.t=p.J.count();p.n=3;p.b=B.count();p.requiredF=q3.count(b);
        p.minG=p.b-p.t;
        bool least=graph.uses[3]==*min_element(graph.uses,graph.uses+4);
        for(int i=0;i<7;i++)p.axisA[i]=(i<3&&least)?q3.used(a,i):p.t;
        for(int c=0;c<2;c++){
            auto z=degrees(p.J[1-c]);
            u[c]=h[c]&~z.once;
            actual[c]=u[c]&B[c];
            p.outer[c]=h[c]&z.once&~z.over;
            p.singles[c]=p.outer[c]&~z.twice;
            int src=pop(p.J[1-c]&neighbors(p.singles[c]));
            p.minG-=(pop(p.J[1-c])+src)/2;
        }
        for(Word x=u[0]^actual[0];;x=(x-1)&(u[0]^actual[0])){
            for(Word y=u[1]^actual[1];;y=(y-1)&(u[1]^actual[1])){
                Pair g={x|actual[0],y|actual[1]};
                Degrees row[]={degrees(g[1]),degrees(g[0])};
                Pair over={g[0]&row[0].over,g[1]&row[1].over};
                int spare=g.count()-p.minG;
                int cap=min(row[0].capacity(g[0]),row[1].capacity(g[1]));
                ensure(spare>=0 && p.room(g,row,spare,cap),"lost Q4 completion in contact bound");
                ensure(!p.reject(g,actual,row,over,spare,g.count()),"lost Q4 completion in deletion bound");
                ++partial;tight+=!spare;
                if(!y)break;
            }
            if(!x)break;
        }
    }
    ensure(positives==14911&&tight>0,"Q4 coverage");
    cout<<"Q4 forests="<<positives<<" partial free graphs="<<partial<<" zero size slack="<<tight<<endl;
}
void inUse(){
    auto make=[](Word a,Word b){return Mask(a)|(Mask(b)<<64);};
    // The first three order-113 controls in cube223/review/fast_check.cpp.
    Mask layers[][2]={
        {make(10850739854311461225ULL,7595436866968905878ULL),make(7595436866968903830ULL,10850739854311461225ULL)},
        {make(16436761914238886916ULL,2009982142156315620ULL),make(2009946957783179288ULL,16436761931553227795ULL)},
        {make(16436761931553185794ULL,2009982142156315620ULL),make(2009946923423442968ULL,16436761931553227795ULL)}
    };
    Partner p;p.ordered=true;p.exact=true;
    Word count=0,positiveWidth=0;
    for(auto& row:layers)for(int axis=0;axis<8;axis++){
        Mask side[2]={};
        for(int x=0;x<256;x++)if((row[x/128]>>(x%128))&1){
            int label=(x&((1<<axis)-1))|((x>>(axis+1))<<axis);
            side[(x>>axis)&1]|=Mask(1)<<label;
        }
        Mask a=side[0],b=side[1];
        if(size128(a)<size128(b))swap(a,b);
        if(size128(a)!=57||size128(b)!=56)continue;
        for(Mask left=a;left;left&=left-1){
            Mask u=a^(left&-left),v=b;
            if(q7.count(u)<q7.count(v))swap(u,v);
            Graph g;
            if(!g.inspect(u,v,7)||g.small>2||g.uses[7]!=*min_element(g.uses,g.uses+8))continue;
            p.witness=v;
            int widths=1<<g.uses[7];
            ensure(p.run(u,112,g.edges,2,widths)&&p.answer==v,"lost order 112");
            ensure(!p.run(u,112,g.edges+1,2,widths),"extra edge on a fixed pair");
            positiveWidth+=g.uses[7]>0;
            ++count;
        }
    }
    ensure(count>0 && positiveWidth>0,"incomplete fixed-pair controls");
    cout<<"Order-112 exact partners="<<count<<" nonzero widths="<<positiveWidth<<" fixed extra-edge negatives="<<count<<endl;
}
void witness(){
    ext::Set s{{Mask(10838359358483032470ULL)|(Mask(115902218922390ULL)<<64),
                Mask(7608384069219805590ULL)|(Mask(7608434193246819945ULL)<<64)}};
    for(int axis=0;axis<3;axis++){
        Mask masks[2]={};
        for(int x=0;x<256;x++)if(s.has(x)){
            int y=(x&((1<<axis)-1))|((x>>(axis+1))<<axis);
            masks[(x>>axis)&1]|=Mask(1)<<y;
        }
        if(q7.count(masks[0])<q7.count(masks[1]))swap(masks[0],masks[1]);
        Partner p;p.ordered=true;p.exact=true;p.witness=masks[1];
        ensure(p.run(masks[0],112,104,2,1),"lost local 112/104 forest");
        ensure(!p.run(masks[0],112,105,2,1),"invented 105th edge");
        filter::Profile raw;raw.labels(masks[0],masks[1]);
        ext::Bound direct(ext::Set{{masks[0],masks[1]}});
        auto r=direct.analyze();
        projected::agree(r,projected::Fast(direct).run());
        ensure(raw.bound(109)>=r.maximum && r.maximum==91,"wrong attachment");
    }
    cout<<"Three least-width orientations of the 112/104 example recovered, fixed 105 rejected."<<endl;
}
}
int main(){
    ind::setup();ind::initializeAxes();ind::local::setup();projected::setup();filter::init();
    regression::localG();regression::inUse();regression::witness();
}
