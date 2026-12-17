#define COMPARE_ONLY
#include "parity.cpp"
#include "more/observed.hpp"
#include "more/envelope.hpp"
#include "selector.hpp"
#include <map>
namespace routes {
using namespace ind;
bool path(int s){
    static int good[65536]={};
    if(pop(s)!=7||q4.count(s)!=6)return false;
    if(good[s])return good[s]>0;
    bool disjoint=false;
    int count=0;
    for(int b=0;b<65536;b++){
        if(pop(b)<7||pop(b)>8)continue;
        if(!q5.ok(M(s)|(M(b)<<16)))continue;
        if(pop(b)==8){good[s]=-1;return false;}
        count++;
        if((b&s)==0)disjoint=true;
    }
    good[s]=disjoint&&count<=64?1:-1;
    return good[s]>0;
}
bool regular(Mask a){
    for(int f=0;f<8;f++){
        int part=0;
        for(int i=0;i<16;i++)part|=int((a>>(8*i+f))&1)<<i;
        if(!path(part))return false;
    }
    return true;
}
void store(const string& name,const vector<Mask>& list){
    ensure(!ifstream(name,ios::binary),"existing file");
    ofstream out(name,ios::binary);
    Word n=list.size();
    out.write((const char*)&n,8);
    for(Mask s:list)out.write((const char*)&s,16);
    out.close();ensure(bool(out),"write");
}
void plan(const string& name,int from,int to,string stem){
    ifstream file(name,ios::binary);
    Word n;ensure(bool(file.read((char*)&n,8)),"file");
    set<Mask> keep;
    Word hist[56][2]={},passed=0;
    vector<Mask> records[2];
    for(Word i=0;i<n;i++){
        Mask a;ensure(bool(file.read((char*)&a,16))&&size128(a)==56,"corrupt input");
        int e=q7.count(a);
        if(e<from||e>to)continue;
        if(!criterion::active(a,56,e,0,true))continue;
        ++passed;
        if(!keep.insert(q7.canonical(a)).second)continue;
        bool easy=e>=48&&regular(a);hist[e][int(easy)]++;
        records[int(easy)].push_back(a);
    }
    ensure(file.peek()==char_traits<char>::eof(),"leftover");
    for(int i=from;i<=to;i++)cout<<"e="<<i<<" general="<<hist[i][0]<<" regular="<<hist[i][1]<<endl;
    cout<<"Inputs="<<n<<" passed="<<passed<<" jobs="<<keep.size()<<" general="<<records[0].size()<<" regular="<<records[1].size()<<endl;
    store(stem+"-other.bin",records[0]);store(stem+"-regular.bin",records[1]);
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();envelope::initialize();
    ind::ensure(argc==5,"input low high stem");
    routes::plan(argv[1],stoi(argv[2]),stoi(argv[3]),argv[4]);
}
