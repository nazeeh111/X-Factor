// Suppose a 221-edge prefix exists. After the earlier exclusions, a
// minimum-width split is 111+111. A side with at most one global endpoint
// has at least 99 edges, at most one small component and 111 opposite vertices.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/search111x.hpp"
#include "more/extension.hpp"
#include "more/bit_extension.hpp"
#include "more/screen111.hpp"
#include <ctime>
#include "more/envelope.hpp"
namespace minimum {
using namespace ind;
Word cases=0,done=0,compared=0;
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
    if(p.isolated+size128(p.j[0]&projected::adjacent(p.j[1]))>1)return true;
    cap=p.bound(111);
    if(cap<111&&cases%20000){upper=max(upper,cap);return true;}
    return false;
}
void found(Mask a,Mask b,const Graph& g){
    ensure(g.vertices==111&&g.edges>=99&&g.small<=1&&g.uses[7]==*min_element(g.uses,g.uses+8),"shape");
    ext::Bound s(ext::Set{{a,b}});
    auto full=projected::Fast(s).run();
    if(compared<10)projected::agree(full,s.analyze());
    ++compared;
    int h=max(full.byP[0],full.byP[1]);
    ensure(h<=cap,"incorrect early bound");
    upper=max(upper,h);
    if(h>=111){
        cout<<"Possible extension A="<<Word(a)<<" "<<Word(a>>64)<<" B="<<Word(b)<<" "<<Word(b>>64)<<endl;
        throw runtime_error("requires direct refinement");
    }
}
void check(int a,const string& name,Word offset,Word limit,Word stride){
    ifstream file(name,ios::binary);Word n=0;
    ensure(bool(file.read((char*)&n,8))&&offset<=n,"input");
    cout<<"size "<<a<<" input "<<name<<" records="<<n<<" from="<<offset<<" to="<<min(n,limit)<<" stride="<<stride<<endl;
    Partner p;p.dismiss=dismiss;p.observe=found;
    for(Word i=offset;i<min(n,limit);i+=stride){
        Mask s;
        file.seekg(8+16*i);ensure(bool(file.read((char*)&s,16))&&size128(s)==a,"input record");
        int e=q7.count(s),top=a==55?e-1:a==56?e:110-a;
        int lo=max(0,99-e-top),hi=min({13,(e+top)/7,2*(a-e)});
        double start=double(clock())/CLOCKS_PER_SEC;
        if(a==55)s=envelope::orderByDirection(s);
        int directions[7];for(int j=0;j<7;j++)directions[j]=q7.used(s,j);
        int active=hi>=lo?envelope::widths(s,e,111-a,top,lo,hi,directions):0;
        if(active)ensure(!p.run(s,111,99,1,active),"wrong observer");
        ++done;
        double cpu=double(clock())/CLOCKS_PER_SEC-start;
        if(done<=4||done%50000==0||cpu>0.5){
            p.count.report(a,i+1);cout<<"seen="<<done<<" candidates="<<cases<<" checked="<<compared<<" best="<<upper<<" last="<<cpu<<endl;
        }
    }
    p.count.report(a,min(n,limit));
    cout<<"Closed "<<name<<" ["<<offset<<","<<min(n,limit)<<") of "<<n<<" stride="<<stride<<" cumulative="<<done
        <<" candidates="<<cases<<" direct="<<compared<<" best="<<upper<<endl;
}
}
#ifndef EXPERIMENT_AS_LIBRARY
int main(int argc,char** argv){
    using namespace minimum;
    ind::setup();ind::initializeAxes();envelope::initialize();ind::local::setup();projected::setup();filter::init();
    if(argc==1){
        for(int a=64;a>=57;a--)check(a,"q7-"+to_string(a)+".bin",0,~Word(0),1);
    }else{
        ensure(argc>=3,"order, file and optional interval");
        check(stoi(argv[1]),argv[2],argc>3?stoull(argv[3]):0,argc>4?stoull(argv[4]):~Word(0),argc>5?stoull(argv[5]):1);
    }
}
#endif
