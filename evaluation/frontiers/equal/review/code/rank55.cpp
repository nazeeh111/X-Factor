// Separate candidate calculation for a 111-vertex Q8 side.
// This file does not enter the order-112 proof.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/make55.hpp"
#include <ctime>
#include "more/dense14.hpp"
#include "more/envelope.hpp"
#include "selector.hpp"
#include <map>
namespace five {
using namespace ind;
int split;
Word tested=0,early=0,valid=0;
set<Mask> keep;
bool accept(Mask l,Mask r){
    Mask x=l|(r<<64);
    ++tested;
    int e=q7.count(x);
    ensure(e>=44&&size128(x)==55,"bad order 55 candidate");
    if(!criterion::active(x,55,e,e>=48?55:split,false))return true;
    ++early;
    if(!q7.ok(x))return true;
    ++valid;
    keep.insert(q7.canonical(x));
    if(keep.size()>12000000)throw runtime_error("memory scope");
    return true;
}
void report(Partner& p,int n,int at){
    cout<<"Q6 order="<<n<<" reached="<<at<<" candidate="<<tested<<" profile="<<early
        <<" actual="<<valid<<" unique="<<keep.size()<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    p.count.report(55,at);
}
void base(){
    p6.run();
    Dense14{}.run();
    auto& all=p6;
    for(int n=28;n<=32;n++){
        string name="dense-six-"+to_string(n)+".bin";
        ensure(!ifstream(name,ios::binary),"existing output");
        ofstream out(name,ios::binary);
        M count=all.classes[n].size();
        out.write((char*)&count,8);
        int useful=0,dense=0;
        for(M a:all.classes[n]){
            if(q6.count(a)>=13)useful++;
            if(q6.count(a)>=19)dense++;
            out.write((const char*)&a,8);
        }
        out.close();ensure(bool(out),"write");
        if(n==28)ensure(dense==9615,"order-28 dense catalogue mismatch");
        cout<<"Q6 catalogue n="<<n<<" entries="<<count<<" at least13="<<useful
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
void run(int limit,int stride,string path){
    Partner p;p.dismiss=accept;
    for(int n=32;n>=28;n--){
        ifstream file("dense-six-"+to_string(n)+".bin",ios::binary);
        M count=0,a;
        ensure(bool(file.read((char*)&count,8)),"read base");
        int at=0;
        for(M i=0;i<count;i++){
            ensure(bool(file.read((char*)&a,8)),"short base");
            int left=q6.count(a),right=55-n;
            if(i%stride||left+right-1+7<44)continue;
            ensure(q6.ok(a)&&card(a)==n,"corrupt Q6 entry");
            ensure(!p.run(a,55,44,64,255,6),"halted generation");
            at++;
            if(at<=4||at%500==0)report(p,n,at);
            if(limit&&at>=limit)break;
        }
        report(p,n,at);
    }
    ensure(!ifstream(path,ios::binary),"output exists");
    ofstream out(path,ios::binary);
    M n=keep.size();out.write((char*)&n,8);
    Word by[55][6]={};
    for(Mask a:keep){
        a=envelope::orderByDirection(a);
        out.write((const char*)&a,16);int e=q7.count(a);
        for(int i=0;i<5;i++)by[e][i]+=bool(criterion::active(a,55,e,42+i,true));
        by[e][5]++;
    }
    out.close();ensure(bool(out),"save");
    for(int i=44;i<55;i++){
        cout<<"E="<<i<<" counts";
        for(int j=0;j<6;j++)cout<<" "<<by[i][j];
        cout<<endl;
    }
    cout<<"Q7-55 size="<<n<<" split="<<split<<" stride="<<stride<<" limit="<<limit<<" output="<<path<<endl;
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();envelope::initialize();
    if(argc==1)five::base();
    else{
        ind::ensure(argc==5,"split, limit, stride, path");
        five::split=stoi(argv[1]);ind::ensure(five::split==43,"under 43 only");
        five::run(stoi(argv[2]),stoi(argv[3]),argv[4]);
    }
}
