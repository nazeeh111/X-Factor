// Adapted from the separate rank55 and checkgen generators for 111+111.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/make55.hpp"
#include <ctime>
#include "more/dense14.hpp"
#include "more/envelope219.hpp"
#include "basis.hpp"
namespace produce {
using namespace ind;
int order;
Word tested=0,early=0,valid=0;
set<Mask> keep;
bool accept(Mask l,Mask r){
    Mask x=l|(r<<64);
    ++tested;
    int e=q7.count(x);
    ensure(e>=99-order&&size128(x)==order,"bad order/edge floor");
    if(order==56&&card(l)==28&&q6.count(M(l))<q6.count(M(r)))return true;
    if(!basis::active(x,order,e))return true;
    ++early;
    if(!q7.ok(x))return true;
    ++valid;
    keep.insert(q7.canonical(x));
    if(keep.size()>10000000)throw runtime_error("memory scope");
    return true;
}
void report(Partner& p,int n,int at){
    cout<<"Q6 order="<<n<<" reached="<<at<<" candidate="<<tested<<" profile="<<early
        <<" actual="<<valid<<" unique="<<keep.size()<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    p.count.report(order,at);
}
void dense(){
    p6.run();
    Dense14{}.run();
    for(int n=28;n<=32;n++){
        string name="dense-six-"+to_string(n)+".bin";
        ensure(!ifstream(name,ios::binary),"existing output");
        ofstream out(name,ios::binary);
        M count=p6.classes[n].size();
        out.write((char*)&count,8);
        for(M a:p6.classes[n])out.write((const char*)&a,8);
        out.close();ensure(bool(out),"write");
        cout<<"Q6 catalogue n="<<n<<" entries="<<count<<endl;
    }
}
void run(){
    Partner p;p.dismiss=accept;
    for(int n=32;n>=28;n--){
        ifstream file("dense-six-"+to_string(n)+".bin",ios::binary);
        M count=0,a;
        ensure(bool(file.read((char*)&count,8)),"read base");
        int at=0;
        for(M i=0;i<count;i++){
            ensure(bool(file.read((char*)&a,8)),"short base");
            int left=q6.count(a),right=order-n,minEdges=99-order;
            if(left+right-1+7<minEdges||(n==right&&2*left+7<minEdges))continue;
            ensure(q6.ok(a)&&card(a)==n,"corrupt Q6 entry");
            ensure(!p.run(a,order,minEdges,64,255,6),"halted generation");
            at++;
            if(at<=3||at%1000==0)report(p,n,at);
        }
        ensure(file.peek()==char_traits<char>::eof(),"oversize base");
        report(p,n,at);
    }
    vector<Mask> buckets[56];
    for(Mask a:keep){
        a=envelope::orderByDirection(a);
        int e=q7.count(a);
        buckets[e].push_back(a);
    }
    for(int i=99-order;i<order;i++){
        string path="m"+to_string(order)+"-"+to_string(i)+".bin";
        ensure(!ifstream(path,ios::binary),"output exists");
        ofstream out(path,ios::binary);
        M n=buckets[i].size();out.write((char*)&n,8);
        for(Mask a:buckets[i])out.write((const char*)&a,16);
        out.close();ensure(bool(out),"save");
        cout<<path<<" order="<<order<<" e="<<i<<" count="<<n<<endl;
    }
    cout<<"Q7 order="<<order<<" candidates="<<tested<<" valid="<<valid<<" retained="<<keep.size()<<endl;
}
}
int main(int argc,char** argv){
    if(argc==1){produce::dense();return 0;}
    ind::setup();ind::initializeAxes();envelope::initialize();
    produce::order=stoi(argv[1]);
    ind::ensure(argc==2&&(produce::order==55||produce::order==56),"order");
    produce::run();
}
