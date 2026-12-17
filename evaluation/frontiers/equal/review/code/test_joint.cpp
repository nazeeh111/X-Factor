// Individual six-cube restrictions of the simultaneous lower bound.
// Compute each actual charge by a direct edge scan and the provisional
// endpoint credit independently of the lookup table's representation.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/observed.hpp"
#include <map>
#include "more/sixbound.hpp"
namespace local_checks {
using namespace ind;
int checked=0,skipped=0,omitted=0,paid=0,small=0,crossed=0;
void one(Word s){
    int a=s&65535,b=(s>>16)&65535,c=(s>>32)&65535,d=(s>>48)&65535;
    int x=0,y=0,h=0,opposite=0,degs[16]={};
    for(int i=0;i<64;i++)if(s&(Word(1)<<i)){
        opposite+=i>=32;
        for(int j=i+1;j<64;j++)if((s&(Word(1)<<j))&&pop(i^j)==1){
            if((i^j)==32)x++;
            else if((i^j)==16)y++;
            else h++;
            if(i<16&&j<32)degs[i]++;
            if(j<16)degs[j]++;
        }
    }
    ensure(x==pop(a&c)+pop(b&d)&&y==pop(a&b)+pop(c&d)&&opposite==pop(c)+pop(d),"direct counts");
    int wanted=a&c,extra=0;
    for(int i=0;i<16;i++)if((a&(1<<i))&&!(wanted&(1<<i))&&degs[i]<=1)extra|=1<<i;
    if(x)crossed++;
    if(opposite<12)small++;
    ++checked;
    auto bound=[&](int required,bool mayOmit){
        int price[joint::K],discount[joint::K];
        joint::bound(a,b,a^required,0,price,discount);
        bool used=false;
        for(int r=0;r<joint::K;r++){
            int upper=h+joint::mu[r]*x+joint::nu[r]*y+joint::lam[r]*(14-opposite);
            int lower=price[r]-(mayOmit?discount[r]:0);
            ensure(lower<=upper,"false local lower bound");
            used|=price[r]>upper;
        }
        paid+=used;
    };
    bound(wanted,false);
    if(extra){++omitted;bound(wanted|(extra&-extra),true);}
}
void run(){
    for(int n=28;n<=32;n++){
        ifstream file("dense-six-"+to_string(n)+".bin",ios::binary);Word count;
        ensure(bool(file.read((char*)&count,8)),"header");
        for(Word i=0;i<count;i++){
            Word s;ensure(bool(file.read((char*)&s,8))&&pop(s)==n&&q6.ok(s),"input");
            if(i%37 && q6.count(s)<25){++skipped;continue;}
            one(s);
            // Restricting the original mask retains a linear forest.
            one(s&~(Word(255)<<41));
        }
    }
    cout<<"Six-cube charges="<<checked<<" additional omitted tips="<<omitted
        <<" require their credit="<<paid<<" small opposite order="<<small
        <<" positive crossing width="<<crossed<<" sampled out="<<skipped<<endl;
    ensure(checked&&omitted&&small&&crossed,"incomplete charge controls");
}
}
int main(){
    ind::setup();ind::initializeAxes();joint::initialize();
    local_checks::run();
}
