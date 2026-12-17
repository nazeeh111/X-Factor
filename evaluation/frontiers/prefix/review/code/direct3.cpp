// Oriented A,B search for a hypothetical 220-edge prefix, case 111+110.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/strong.hpp"
#include "more/extension.hpp"
#include "more/bit_extension.hpp"
#include "more/screen.hpp"
#include "more/envelope219.hpp"
#include "basis.hpp"
#include <ctime>
#include <iomanip>
namespace check219 {
using namespace ind;
Word cases=0,done=0,compared=0,residual=0;
int cap=-1,upper=-1;
bool dismiss(Pair a,Pair b){
    filter::Profile p;
    p.h[0]=~(Mask(a[0])|(Mask(b[1])<<64));
    p.h[1]=~(Mask(a[1])|(Mask(b[0])<<64));
    for(int c=0;c<2;c++){
        projected::Count k(~p.h[1-c]);
        p.j[c]=~(p.h[c]|k.twice);p.iso[c]=~(p.h[c]|k.once);
    }
    p.initialize();
    ++cases;
    if(p.isolated+size128(p.j[0]&projected::adjacent(p.j[1]))>2)return true;
    cap=p.bound(110);
    if(cap<110&&cases%100000){upper=max(upper,cap);return true;}
    return false;
}
void found(Mask a,Mask b,const Graph& g){
    ensure(g.vertices==111&&g.edges>=98&&g.small<=2&&g.uses[7]==*min_element(g.uses,g.uses+8),"shape");
    ext::Bound s(ext::Set{{a,b}});
    auto full=projected::Fast(s).run();
    if(compared<2)projected::agree(full,s.analyze());
    ++compared;
    int h=full.maximum;
    ensure(h<=cap,"incorrect early bound");
    upper=max(upper,h);
    if(h>=110){
        cout<<"Residual "<<hex<<Word(a>>64)<<' '<<Word(a)<<' '<<Word(b>>64)<<' '<<Word(b)<<dec
            <<" width="<<g.uses[7]<<" edges="<<g.edges<<" cap="<<h<<endl;
        ++residual;
    }
}
void check(int a,const string& name,Word offset,Word limit,Word stride){
    ensure(a>=55&&a<=64&&stride>=1,"range");
    ifstream file(name,ios::binary);Word n=0;
    ensure(bool(file.read((char*)&n,8))&&offset<=n&&offset<=limit,"input");
    file.seekg(0,ios::end);ensure(Word(file.tellg())==8+16*n,"size");
    cout<<"Size "<<a<<" input "<<name<<" records="<<n<<" from="<<offset<<" to="<<min(n,limit)<<" stride="<<stride<<endl;
    Partner p;p.dismiss=dismiss;p.observe=found;
    for(Word i=offset;i<min(n,limit);i+=stride){
        Mask s;
        file.seekg(8+16*i);ensure(bool(file.read((char*)&s,16))&&size128(s)==a,"input record");
        int e=q7.count(s),top=basis::cap(a,e);
        if(a<=56)ensure(e>=99-a,"wrong tier");
        int lo=max(0,98-e-top),hi=min({13,(e+top)/7,2*(a-e)});
        double start=double(clock())/CLOCKS_PER_SEC;
        int directions[7];for(int j=0;j<7;j++)directions[j]=q7.used(s,j);
        int active=hi>=lo?envelope::widths(s,e,111-a,top,lo,hi,directions):0;
        if(active)ensure(!p.run(s,111,98,2,active),"wrong observer");
        ++done;
        double cpu=double(clock())/CLOCKS_PER_SEC-start;
        if(done<=3||done%10000==0||cpu>0.35){
            p.count.report(a,i+1);cout<<"seen="<<done<<" candidates="<<cases<<" checked="<<compared<<" best="<<upper<<" last="<<cpu<<endl;
        }
    }
    p.count.report(a,min(n,limit));
    cout<<"Closed "<<name<<" ["<<offset<<","<<min(n,limit)<<") of "<<n<<" stride="<<stride<<" cumulative="<<done
        <<" candidates="<<cases<<" direct="<<compared<<" best="<<upper<<" remaining="<<residual<<endl;
}
void init(){
    ind::setup();ind::initializeAxes();envelope::initialize();ind::local::setup();ind::occupancy::init();projected::setup();filter::init();
}
}
#ifndef EXPERIMENT_AS_LIBRARY
int main(int argc,char** argv){
    using namespace check219;
    init();
    ensure(argc>=3&&argc<=6,"order, file, optional start stop stride");
    check(stoi(argv[1]),argv[2],argc>3?stoull(argv[3]):0,argc>4?stoull(argv[4]):~Word(0),
            argc>5?stoull(argv[5]):1);
}
#endif
