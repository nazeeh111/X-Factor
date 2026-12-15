// These examples have 111 vertices, 99 or more edges, positive
// minimum width and at most one small component. Test the ordered
// solver on the exact placement before testing any opposite bound.
#define EXPERIMENT_AS_LIBRARY
#include "rank.cpp"
#include "examples.hpp"
int main(){
    using namespace ind;
    setup();initializeAxes();envelope::initialize();local::setup();projected::setup();filter::init();
    int count[2]={},negative=0,sensitive=0,maxUpper=-1;
    for(auto row:testRows){
        Mask a=Mask(row.a)|(Mask(row.b)<<64),b=Mask(row.c)|(Mask(row.d)<<64);
        Graph g;
        ensure(g.inspect(a,b,7)&&g.vertices==111&&size128(a)==row.n&&g.edges==row.e&&row.e>=99
               &&g.small==row.tiny&&g.small<=1&&g.uses[7]==row.t&&row.t>0
               &&row.t==*min_element(g.uses,g.uses+8),"local example");
        int e=q7.count(a),f=q7.count(b),dir[7];
        int limit=row.n==55?(e>48?e-1:42):max(e,48);
        ensure(f<=limit&&(row.n==55||row.n==56),"orientation");
        for(int i=0;i<7;i++)dir[i]=q7.used(a,i);
        ensure(envelope::widths(a,e,111-row.n,limit,row.t,row.t,dir)==(1<<row.t),"local envelope");
        Partner p;p.split=48;p.exact=true;p.witness=b;
        ensure(p.run(a,111,row.e,1,1<<row.t)&&p.answer==b,"lost exact witness");
        ensure(!p.run(a,111,row.e+1,1,1<<row.t),"invented edge");
        ensure(!p.run(a,111,row.e,1,1<<(row.t-1)),"invented width");
        negative+=2;++count[row.n-55];
        ext::Bound actual(ext::Set{{a,b}});
        auto result=actual.analyze();
        projected::agree(projected::Fast(actual).run(),result);
        ensure(result.byP[0]==row.p&&result.byP[1]==row.q,"unexpected upper");
        filter::Profile screen;screen.labels(a,b);
        int high=max(row.p,row.q);
        ensure(high<=screen.bound(111)&&high<111,"incorrect cap");
        sensitive+=row.p<row.q;
        maxUpper=max(maxUpper,high);
    }
    ensure(count[0]==12&&count[1]==12&&sensitive>0,"target checks");
    cout<<"Exact 111-side controls at 55="<<count[0]<<" at 56="<<count[1]
        <<" stricter negatives="<<negative<<" stronger with one endpoint="<<sensitive
        <<" largest actual bound="<<maxUpper<<endl;
}
