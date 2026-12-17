#include "../partner.cpp"
#include "extension.hpp"
using namespace ext;
void small(){
    int positive=0,tight=0,choices=0,sensitive=0;
    for(int m=1;m<65536;m++){
        int a=m&255,b=m>>8;
        if(!a||!b)continue;
        ind::Graph g;
        if(!g.inspect(a,b,3)||g.edges+1!=g.vertices)continue;
        Set S{{Mask(a),0}},T{{Mask(b),0}};
        Bound bound(S,3);
        Result r=bound.analyze(&T),q=bound.analyze();
        ensure(r.maximum>=T.count()&&q.maximum>=r.maximum,"lost Q4 path");
        int p=2*bound.number-g.uses[3];
        ensure(r.byP[p]>=T.count(),"bad Q4 endpoint count");
        choices+=q.independent;
        sensitive+=q.byP[0]<T.count();
        tight+=r.maximum==T.count();positive++;
    }
    cout<<"Q4 path cuts="<<positive<<" exact upper tight="<<tight
        <<" omission choices="<<choices<<" lost by insisting on no S endpoint="<<sensitive<<endl;
}
void supplied(){
    const string word=
    "0120314506210650263143210350236210623607406326012632064830263153"
    "2631203623402362016236075063260126320652362013412013261021562102"
    "630210674601206320126048162013512013261021462102630210675601206";
    vector<int> path{0};
    for(char c:word){
        int x=path.back()^(1<<(c-'0'));
        for(int i=0;i+1<int(path.size());i++)ensure(pop(x^path[i])>=2,"bad construction");
        path.push_back(x);
    }
    ensure(path.size()==192,"path length");
    int tests=0;
    for(int cut=0;cut<9;cut++)for(int val=0;val<2;val++){
        Set S,T;
        for(int x:path){
            int y=(x&((1<<cut)-1))|((x>>(cut+1))<<cut);
            if(((x>>cut)&1)==val)S.add(y);else T.add(y);
        }
        Bound b(S);
        Result r=b.analyze(&T);
        ensure(r.maximum>=T.count(),"lost a true 191-edge cut");
        ++tests;
    }
    cout<<"191-edge witness cuts retained at exact crossings="<<tests<<endl;
}
void high(){
    Mask lo=Mask(10838359358483032470ULL)|(Mask(115902218922390ULL)<<64);
    Mask hi=Mask(7608384069219805590ULL)|(Mask(7608434193246819945ULL)<<64);
    Set s{{lo,hi}};
    Bound b(s);
    ind::Graph direct;
    ensure(direct.inspect(lo,hi,7)&&b.v==112&&b.edges==104&&direct.small==0&&b.number==8,"not the given 112 witness");
    for(int c=1;c<=8;c++)ensure(b.mass[c]==14,"unexpected component size");
    auto r=b.analyze();
    cout<<"Q8 witness v="<<b.v<<" edges="<<b.edges<<" small="<<direct.small<<" orders";
    for(int c=1;c<=8;c++)cout<<" "<<b.mass[c];
    cout<<" axes";
    for(int d:direct.uses)cout<<" "<<d;
    cout<<endl;
    for(int p=0;p<=2;p++)cout<<"p="<<p<<" k="<<16-p<<" minimum forced omissions="<<r.rawMin[p]
        <<" maximum opposite size bound="<<r.byP[p]<<endl;
    cout<<"valid crossing choices="<<r.independent<<" overall opposite bound="<<r.maximum<<endl;
    ensure(r.maximum<108,"excessive opposite support");
}
int main(){small();supplied();high();}
