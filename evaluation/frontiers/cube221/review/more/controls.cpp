// Independent tests for continued enumeration and for the opposite-size cap.
#include "observed.hpp"
#include "extension.hpp"
#include "bit_extension.hpp"
#include <array>
#include <map>
#include <set>

namespace test {
using namespace ind;
using ext::Bound;
using ext::Result;
using ext::Set;
using projected::Fast;

std::set<int> got;
void save(Mask a, Mask b, const Graph& g){
    ensure(a<256 && b<256 && g.vertices<=8,"observer scope");
    ensure(got.insert(int(b)).second,"observer visited a fixed partner twice");
}
void small(){
    int eligible=0,paths=0,sensitive=0,tight=0,fixed=0,empty=0;
    Partner solver;
    solver.observe=save;
    for(int a=0;a<256;a++){
        // Group all legal B for this A by size, for a fixed cut.
        std::map<int,std::set<int>> expected;
        bool valid=false;
        for(int b=0;b<256;b++){
            Graph g;
            if(!g.inspect(a,b,3))continue;
            if(!b)valid=true;
            if(g.small<=2 && g.uses[3]==*min_element(g.uses,g.uses+4)){
                expected[g.vertices].insert(b);
                ++eligible;
            }
            if(!a||!b||g.edges+1!=g.vertices)continue;
            Set s{{Mask(a),0}},t{{Mask(b),0}};
            Bound q3(s,3),q8(s);
            auto matched=q3.analyze(&t), free=q3.analyze();
            int p=2*q3.number-g.uses[3];
            ensure(p>=0&&p<=2&&matched.byP[p]>=t.count()&&free.maximum>=matched.maximum,
                   "lost a two-sided Q4 path or its actual endpoint allocation");
            ++paths;sensitive+=free.byP[0]<t.count();tight+=matched.maximum==t.count();
            // Embed the path by fixing all unused Q9 coordinates.
            auto folded=Fast(q8).run();
            projected::agree(folded,q8.analyze());
            ensure(folded.byP[p]>=t.count(),"lost embedded Q4 path");
        }
        if(!valid)continue;
        for(int i=0;i<=8;i++){
            int total=pop(a)+i;
            got.clear();
            ensure(!solver.run(a,total,0,2,15,3),"observer stopped traversal");
            ensure(got==expected[total],"observer missed or invented a Q4 mask");
            ++fixed;empty+=got.empty();
        }
    }
    ensure(paths==2264 && sensitive==992 && tight==816 && eligible>0 && empty>0,
           "Q4 control counts");
    cout<<"Q4 partner queries="<<fixed<<" empty="<<empty<<" masks="<<eligible
        <<" actual path cuts="<<paths<<" tight="<<tight
        <<" lost under false no-endpoint rule="<<sensitive<<endl;
}
void witness(){
    Set s{{Mask(10838359358483032470ULL)|(Mask(115902218922390ULL)<<64),
           Mask(7608384069219805590ULL)|(Mask(7608434193246819945ULL)<<64)}};
    Bound shape(s);
    ensure(shape.v==112 && shape.edges==104 && shape.number==8,"wrong positive fixture");
    for(int k=1;k<=8;k++)ensure(shape.mass[k]==14,"incorrect component order");
    Result r=Fast(shape).run();
    projected::agree(r,shape.analyze());
    ensure(r.independent==129 && r.byP[0]==83 && r.byP[1]==87 && r.byP[2]==91,
           "known local witness attachment discrepancy");
    cout<<"Q8 positive v=112 e=104 path components=8 of size 14. "
        <<"Independent crossing choices="<<r.independent
        <<" opposite bounds by endpoints="<<r.byP[0]<<","<<r.byP[1]<<","<<r.byP[2]<<endl;
}
void supplied(){
    // Same 191-edge construction as cube/controls.py and the prior review.
    const string word=
    "0120314506210650263143210350236210623607406326012632064830263153"
    "2631203623402362016236075063260126320652362013412013261021562102"
    "630210674601206320126048162013512013261021462102630210675601206";
    vector<int> path{0};
    for(char c:word){
        int x=path.back()^(1<<(c-'0'));
        for(int i=0;i+1<int(path.size());i++)ensure(pop(x^path[i])>=2,"chord or repeat");
        path.push_back(x);
    }
    ensure(path.size()==192,"path length");
    int cuts=0,checked=0;
    for(int dim=0;dim<9;dim++)for(int side=0;side<2;side++){
        Set s,t;
        for(int x:path){
            int y=(x&((1<<dim)-1))|((x>>(dim+1))<<dim);
            if(((x>>dim)&1)==side)s.add(y);else t.add(y);
        }
        Bound b(s);
        int p=(((path.front()>>dim)&1)==side)+(((path.back()>>dim)&1)==side);
        ensure(b.analyze(&t).byP[p]>=t.count(),"lost 191 construction at actual crossing labels");
        cuts++;
        if(b.number<=14){
            auto fast=Fast(b).run();
            projected::agree(fast,b.analyze());
            ensure(fast.byP[p]>=t.count(),"lost 191 construction with folded code");checked++;
        }
    }
    ensure(cuts==18 && checked>0,"construction controls");
    cout<<"191-edge construction actual crossing cuts="<<cuts<<" in folded scope="<<checked<<endl;
}
void inspect(const char* file,Word expected,Word stride){
    ensure(stride>0,"stride");
    ifstream data(file,ios::binary);ensure(bool(data),"records");
    Word count=0,checks=0,choices=0,byE[112]={};
    int best=-1,checkedBest=-1;
    Set s;
    ensure(sizeof s==32,"record representation");
    while(data.read(reinterpret_cast<char*>(&s),sizeof s)){
        Mask a=s.bits[0],b=s.bits[1];
        Graph g,first;
        ensure(g.inspect(a,b,7)&&first.inspect(a,0,7)&&size128(a)==56&&size128(b)==56,
               "bad balanced record");
        ensure(g.small<=2&&g.edges>=99&&g.edges<=111&&2*first.edges+g.uses[7]>=g.edges
               &&g.uses[7]==*min_element(g.uses,g.uses+8),"wrong census entry");
        ++byE[g.edges];
        Bound shape(s);
        auto r=Fast(shape).run();
        ensure(shape.edges==g.edges&&shape.v==112&&r.maximum<111,"recheck the proposed exclusion");
        if(count<20||count%stride==0||r.maximum>best||count+1==expected){
            auto independent=shape.analyze();
            projected::agree(r,independent);
            checkedBest=max(checkedBest,independent.maximum);checks++;choices+=r.independent;
        }
        best=max(best,r.maximum);
        ++count;
    }
    ensure(data.eof() && !data.bad() && data.gcount()==0 && count==expected && best==checkedBest,
           "truncated records or mismatched bound");
    cout<<"Reconstructed="<<count<<" opposite bound="<<best<<" direct comparisons="<<checks
        <<" independent choices in comparisons="<<choices<<endl;
    cout<<"Edges";for(int e=99;e<=111;e++)cout<<" e"<<e<<"="<<byE[e];cout<<endl;
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();projected::setup();
    if(argc==1){test::small();test::witness();test::supplied();return 0;}
    ind::ensure(argc==4,"supply record file, expected count and stride");
    test::inspect(argv[1],std::stoull(argv[2]),std::stoull(argv[3]));
}
