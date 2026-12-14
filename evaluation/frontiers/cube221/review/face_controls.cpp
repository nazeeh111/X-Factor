// Verify the folded degree counters and residual four-face bounds against
// elementary label enumeration. These checks do not read any catalogue.
#define COMPARE_ONLY
#include "parity.cpp"
#include "more/search.hpp"
#include "more/extension.hpp"
#include "more/bit_extension.hpp"

namespace tests {
using namespace ind;
void counters(){
    int checked[2]={};
    for(int d:{7,8})for(int x=0;x<(1<<d);x++)for(int t=0;t<(1<<d);t++){
        Mask s=0,v=Mask(1)<<(x/2);
        for(int i=0;i<d;i++)if((t>>i)&1)s|=Mask(1)<<((x^(1<<i))/2);
        if(d==7){
            auto row=degrees(Word(s));
            int count=0;
            for(Word b:{row.once,row.twice,row.over,row.high,row.five,row.six,row.seven}){
                ++count;
                ensure(bool(b&v)==(pop(t)>=count),"seven-cube degree");
            }
        }else{
            projected::Count row(s);
            ensure(bool(row.once&v)==(t!=0)&&bool(row.twice&v)==(pop(t)>=2)
                    &&bool(row.over&v)==(pop(t)>=3),"eight-cube degree");
        }
        ++checked[d-7];
    }
    cout<<"Degree configurations in Q7="<<checked[0]<<" in Q8="<<checked[1]<<endl;
}
int pack(int x,int a){
    int result=0,k=0;
    for(int v=0;v<16;v++)if((a>>v)&1)result|=((x>>v)&1)<<k++;
    return result;
}
struct Data {
    unsigned open[9]={};
    int largest=0,cost[5]={63,63,63,63,63};
};
void faceTest(){
    vector<int> good;
    set<int> examples;
    int patterns=0;
    for(int a=0;a<65536;a++){
        Graph g;
        if(!g.inspect(a,0,4))continue;
        ensure(pop(a)<=8,"unexpected order");
        good.push_back(a);
        examples.insert(int(q4.canonical(a)));
        for(int t=a;;t=(t-1)&a){
            ++patterns;
            ensure(local::Face::compress(t,a)==pack(t,a),"crossing encoding");
            if(!t)break;
        }
    }
    ensure(good.size()==14911,"wrong labelled subtotal");
    int valid=0;
    for(int a:examples){
        const auto* info=local::build(a);
        Data stats[256];
        Graph left;
        ensure(left.inspect(a,0,4),"invalid representative");
        for(int b:good){
            Graph g;
            if(!g.inspect(a,b,4))continue;
            ++valid;
            auto& row=stats[pack(a&b,a)];
            int n=pop(b),e=g.edges-left.edges-pop(a&b);
            row.largest=max(row.largest,n);
            for(int r=0;r<5;r++)row.cost[r]=min(row.cost[r],e+(r+1)*(8-n));
            for(int x=0;x<16;x++)if(b&(1<<x)){
                int degree=(a>>x)&1;
                for(int j=0;j<4;j++)degree+=(b>>(x^(1<<j)))&1;
                if(degree<=1)row.open[n]|=1u<<x;
            }
        }
        for(int p=0;p<(1<<pop(a));p++){
            const auto& rule=info->entries[p];
            const auto& actual=stats[p];
            ensure(int(rule.profile&255)==actual.largest,"face maximum");
            for(int r=0;r<5;r++)
                ensure(int((rule.profile>>(8+9*r))&511)==actual.cost[r],"face cost");
            unsigned usable=0;
            for(int loss=0;loss<=2;loss++){
                if(actual.largest>=loss)usable|=actual.open[actual.largest-loss];
                ensure(usable==rule.possible[loss],"available interface");
            }
        }
    }
    cout<<"All local crossing encodings="<<patterns<<" first classes="<<examples.size()
        <<" compatible pairs tested="<<valid<<endl;
}
}
int main(){
    ind::setup();ind::initializeAxes();ind::local::setup();projected::setup();
    tests::counters();tests::faceTest();
}
