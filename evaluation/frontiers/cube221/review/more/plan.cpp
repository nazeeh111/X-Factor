// Divide the 56+56 case after the common scalar, projection and orbit tests.
#define COMPARE_ONLY
#include "parity.cpp"
#include "observed.hpp"

namespace plan {
using namespace ind;
int gather(Mask a,int i){
    unsigned m=0;
    for(int x=0;x<16;x++)m|=unsigned((a>>(8*x+i))&1)<<x;
    return m;
}
// A seven-vertex path alone does not force seven as the opposite
// order. Compute the local maximum before allocating a fast job.
int routes[65536]={};
bool regularFace(int p){
    if(pop(p)!=7 || q4.count(p)!=6)return false;
    if(routes[p])return routes[p]>0;
    int count=0;
    bool disjoint=false;
    for(int b=0;b<65536;b++){
        if(pop(b)<7||pop(b)>8)continue;
        if(!q5.ok(M(p)|(M(b)<<16)))continue;
        if(pop(b)==8){routes[p]=-1;return false;}
        ++count;
        disjoint|=((b&p)==0);
    }
    routes[p]=count<=64&&disjoint?1:-1;
    return routes[p]>0;
}
void output(const char* file,const vector<Mask>& list){
    ensure(!ifstream(file,ios::binary),"will not overwrite");
    ofstream dest(file,ios::binary);
    Word n=list.size();
    dest.write(reinterpret_cast<const char*>(&n),8);
    for(Mask a:list)dest.write(reinterpret_cast<const char*>(&a),16);
    dest.close();ensure(bool(dest),"catalogue output");
}
void run(){
    ifstream source("more/high-56.bin",ios::binary);
    Word count=0;
    ensure(bool(source.read(reinterpret_cast<char*>(&count),8)),"input");
    set<Mask> orbit;
    vector<Mask> regular,other;
    Word seen=0,pass=0,candidates=0,byEdge[2][56]={};
    Mask prev=0;
    for(;seen<count;seen++){
        Mask a;
        ensure(bool(source.read(reinterpret_cast<char*>(&a),16))&&a>prev,"short or reordered input");
        prev=a;
        int e=q7.count(a);
        ensure(size128(a)==56&&e>=44&&q7.ok(a),"bad input shape");
        int directions[7];
        for(int j=0;j<7;j++)directions[j]=q7.used(a,j);
        int lo=max(0,99-2*e),hi=min(13,2*e/7);
        if(projectionLimit(a,7,hi,lo,directions)<lo)continue;
        pass++;
        if(!orbit.insert(q7.canonical(a)).second)continue;
        candidates++;
        bool many=true;
        for(int i=0;i<8;i++){
            auto p=gather(a,i);
            if(!regularFace(p))many=false;
        }
        (many?regular:other).push_back(a);
        ++byEdge[int(many)][e];
    }
    ensure(source.peek()==char_traits<char>::eof(),"trailing catalogue");
    output("more/regular.bin",regular);output("more/other.bin",other);
    cout<<"Catalogue masks="<<count<<" surviving profile="<<pass<<" queued="<<candidates
        <<" regular="<<regular.size()<<" other="<<other.size()<<endl;
    for(int e=44;e<=55;e++)cout<<"e="<<e<<" regular="<<byEdge[1][e]<<" other="<<byEdge[0][e]<<endl;
}
}
int main(){
    ind::setup();ind::initializeAxes();
    // Low positions in the exceptional face of a real catalogue record.
    int exceptional=0;
    for(int v:{0,2,4,9,10,12,13})exceptional|=1<<v;
    int neighbour=0;
    for(int v:{1,3,5,6,8,11,14,15})neighbour|=1<<v;
    ind::ensure(q5.ok(M(exceptional)|(M(neighbour)<<16))&&q4.count(exceptional)==6
                && !plan::regularFace(exceptional),"lost exceptional eight-vertex opportunity");
    plan::run();
}
