// Dual-colour crossing search for the rest of the 56+56 catalogue.
// The driver uses the observer only on completed masks that were not
// already cleared by the parity bound, plus a fixed audit sample.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/search.hpp"
#include "more/extension.hpp"
#include "more/bit_extension.hpp"
#include "more/screen.hpp"
#include <ctime>
#include <string>
namespace outer {
using namespace ind;
struct Audit{
    Word tested=0,direct=0,forests=0,extreme[3]{};
    int first=-1,top=-1,last=-1;
    ofstream record;
    void report(){
        cout<<"Complete degrees="<<tested<<" direct="<<direct<<" forests="<<forests
            <<" further109="<<extreme[0]<<" further110="<<extreme[1]<<" further111="<<extreme[2]
            <<" first="<<first<<" top="<<top<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
} audit;
bool dismiss(Mask a,Mask b){
    ++audit.tested;
    filter::Profile p;p.labels(a,b);
    int high=p.bound(109);
    audit.first=max(audit.first,high);audit.last=high;
    if(high<109 && audit.tested%10000!=0){
        audit.top=max(audit.top,high);return true;
    }
    ++audit.direct;
    return false;
}
void found(Mask a,Mask b,const Graph& g){
    ensure(g.vertices==112&&g.edges>=99&&g.small<=2&&g.uses[7]==*min_element(g.uses,g.uses+8),
           "local reconstruction");
    ext::Bound shape(ext::Set{{a,b}});
    auto high=projected::Fast(shape).run();
    if(audit.forests<4)projected::agree(high,shape.analyze());
    ++audit.forests;
    ensure(high.maximum<=audit.last,"bad parity upper bound");
    audit.top=max(audit.top,high.maximum);
    if(high.maximum>=109){
        for(int i=0;i<3;i++)audit.extreme[i]+=high.maximum>=109+i;
        audit.record.write(reinterpret_cast<char*>(&a),16);
        audit.record.write(reinterpret_cast<char*>(&b),16);
        ensure(bool(audit.record),"writing tentative observation");
    }
}
void run(int lowE,int highE,Word start,Word stop,Word step){
    ifstream f("more/remaining.bin",ios::binary);
    Word n=0;
    ensure(lowE>=44&&lowE<=highE&&highE<=55&&step>0,"range");
    ensure(bool(f.read(reinterpret_cast<char*>(&n),8)),"catalogue");
    vector<Mask> work;
    for(Word i=0;i<n;i++){
        Mask a;
        ensure(bool(f.read(reinterpret_cast<char*>(&a),16))&&size128(a)==56,"short input");
        int e=q7.count(a);
        if(e>=lowE&&e<=highE)work.push_back(a);
    }
    ensure(f.peek()==char_traits<char>::eof(),"unexpected records");
    stop=min(stop,Word(work.size()));
    ensure(start<stop,"index range");
    string path="more/other-"+to_string(lowE)+"-"+to_string(highE)+"-"+to_string(start)+"-"+to_string(stop)+"-"+to_string(step)+".bin";
    ensure(!ifstream(path,ios::binary),"observation file exists");
    audit.record.open(path,ios::binary);
    ensure(bool(audit.record),"observation output");
    cout<<"Other E="<<lowE<<".."<<highE<<" interval ["<<start<<","<<stop<<") of "<<work.size()<<" step="<<step<<endl;
    Partner p;p.observe=found;p.dismiss=dismiss;p.ordered=true;
    Word done=0;
    for(Word i=start;i<stop;i+=step){
        Mask a=work[i];
        int e=q7.count(a),lo=max(0,99-2*e),hi=min(13,2*e/7);
        double before=double(clock())/CLOCKS_PER_SEC;
        ensure(!p.run(a,112,99,2,(1<<(hi+1))-(1<<lo)),"observer stopped");
        ++done;
        double cost=double(clock())/CLOCKS_PER_SEC-before;
        if(done<=4||done%500==0||cost>0.25){
            cout<<"e="<<e<<" at="<<i<<" cost="<<cost<<" ";p.count.report(56,i+1);
            audit.report();audit.record.flush();ensure(bool(audit.record),"flushing records");
        }
    }
    audit.record.close();ensure(bool(audit.record),"closing records");
    p.count.report(56,stop);
    cout<<"Other E="<<lowE<<".."<<highE<<" completed ["<<start<<","<<stop<<") of "<<work.size()
        <<" step="<<step<<" visited="<<done<<" records="<<path<<endl;
    audit.report();
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();ind::local::setup();projected::setup();filter::init();
    int low=argc>1?stoi(argv[1]):44,high=argc>2?stoi(argv[2]):52;
    auto start=argc>3?stoull(argv[3]):0,stop=argc>4?stoull(argv[4]):~0ULL;
    auto step=argc>5?stoull(argv[5]):1;
    outer::run(low,high,start,stop,step);
}
