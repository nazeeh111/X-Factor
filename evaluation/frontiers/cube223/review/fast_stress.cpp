// Differential diagnostic only. The full exclusions do not include this
// source or packed.hpp. The submitted full solver is never invoked here.
#define CONTROL_ONLY
#include "packed.hpp"
#include "fast_partner.cpp"
#include <random>
namespace stress {
using ind::Mask;
using ind::Graph;
using ind::ensure;
void match5(){
    std::vector<int> valid;
    for(int m=0;m<65536;m++){
        Graph g;
        if(g.inspect(m,0,4))valid.push_back(m);
    }
    ind::Partner independent;
    join::Search supplied;
    supplied.n=4;supplied.space=65535;
    int inputs=0,pairs=0,accepted=0,queries=0,positive=0;
    long long exact=0;
    for(int i=0;i<int(valid.size());i+=61){
        int a=valid[i],s=__builtin_popcount(a);
        int best[3][9][4];
        for(auto& limits:best)for(auto& counts:limits)for(int& high:counts)high=-1;
        inputs++;
        for(int b:valid) {
            ++pairs;
            Graph g;
            if(!g.inspect(a,b,4)||g.small>2||g.uses[4]>*std::min_element(g.uses,g.uses+5))continue;
            accepted++;
            int w=g.uses[4],v=__builtin_popcount(b);
            ensure(w<=3 && v<=8,"bad dimensions");
            for(int q=g.small;q<=2;q++)best[q][v][w]=std::max(best[q][v][w],g.edges);
            if(accepted%17==0){
                independent.exact=true;independent.witness=b;
                supplied.exact=true;supplied.example=b;
                supplied.tinyCap=g.small;supplied.total=s+v;supplied.goal=g.edges;
                ensure(independent.run(a,s+v,g.edges,g.small,1<<w,4)&&independent.answer==Mask(b),"independent exact Q5");
                ensure(supplied.test(a,w,w)&&supplied.answer==Mask(b),"submitted exact Q5");
                supplied.goal++;
                ensure(!supplied.test(a,w,w),"submitted extra edge at fixed Q5");
                ensure(!independent.run(a,s+v,g.edges+1,g.small,1<<w,4),"independent extra edge at fixed Q5");
                ++exact;
            }
        }
        independent.exact=false;supplied.exact=false;
        for(int q=0;q<3;q++)for(int v=0;v<=8;v++)for(int l=0;l<=3;l++)for(int h=l;h<=3;h++){
            int optimum=-1;
            for(int w=l;w<=h;w++)optimum=std::max(optimum,best[q][v][w]);
            int widths=(1<<(h+1))-(1<<l);
            for(int goal=std::max(0,optimum);goal<=optimum+1;goal++){
                supplied.goal=goal;supplied.total=s+v;supplied.tinyCap=q;
                bool theirs=supplied.test(a,l,h);
                bool ours=independent.run(a,s+v,goal,q,widths,4);
                if(theirs!=ours||ours!=(goal<=optimum)){
                    std::cerr<<"discrepancy A="<<a<<" v="<<v<<" cap="<<q<<" interval="<<l<<".."<<h
                        <<" optimum="<<optimum<<" goal="<<goal<<" submitted="<<theirs<<" mine="<<ours<<std::endl;
                    throw std::runtime_error("Q5 threshold comparison");
                }
                ++queries;positive+=ours;
            }
        }
    }
    std::cout<<"Q5 tested first layers="<<inputs<<" ordered pairs="<<pairs<<" accepted="<<accepted
        <<" fixed pairs="<<exact<<" threshold comparisons="<<queries<<" positives="<<positive<<std::endl;
}
void strict(){
    // The crossing labels 0,3,12 have parity zero. The four neighbours of
    // zero in Q4 are already neighbours of 3 or 12. All singly touched
    // vertices have just two possible distinct sources, not three.
    int j=1|(1<<3)|(1<<12);
    auto verify=[&](int n,Mask a,Mask b){
        Graph g;
        ensure(g.inspect(a,b,n)&&g.small<=2,"strict example malformed");
        int one=0,distinct=0,contacts=0;
        for(int x=0;x<(1<<n);x++)if(!(a&(Mask(1)<<x))){
            int source=0;
            for(int i=0;i<n;i++)if((j>>(x^(1<<i)))&1)source|=1<<(x^(1<<i));
            if(source && (b&(Mask(1)<<x)))contacts++;
            if(__builtin_popcount(source)==1)one++,distinct|=source;
        }
        int old=std::min(3,(3+one)/2),improved=(3+__builtin_popcount(distinct))/2;
        ensure(improved<old && contacts<=improved,"no strict improvement");
        std::cout<<"Q"<<n+1<<" A="<<uint64_t(a)<<" B="<<uint64_t(b)<<" contacts="<<contacts
            <<" prior="<<old<<" distinct="<<improved<<" tiny="<<g.small<<" directions";
        for(int i=0;i<=n;i++)std::cout<<" "<<g.uses[i];
        std::cout<<std::endl;
    };
    verify(4,j,j|(1<<7)|(1<<13));
    std::mt19937 rnd(929362);
    int order[64];std::iota(order,order+64,0);
    for(int rep=1;rep<=5000;rep++){
        Mask a=j|(1<<16),b=j|(1<<7)|(1<<13);
        std::shuffle(order,order+64,rnd);
        for(int v:order){
            Mask x=Mask(1)<<(v%32);
            if((a|b)&x)continue;
            Mask aa=a,bb=b;
            if(v<32)aa|=x;else bb|=x;
            Graph g;
            if(g.inspect(aa,bb,5)){a=aa;b=bb;}
        }
        Graph g;
        if(!g.inspect(a,b,5)||g.small>2||g.uses[5]>*std::min_element(g.uses,g.uses+6))continue;
        verify(5,a,b);
        ind::Partner independent;
        independent.exact=true;independent.witness=b;
        join::Search supplied;
        supplied.n=5;supplied.space=0xffffffff;supplied.exact=true;supplied.example=b;
        supplied.tinyCap=g.small;supplied.total=g.vertices;supplied.goal=g.edges;
        ensure(independent.run(a,g.vertices,g.edges,g.small,8,5)&&independent.answer==b,"independent Q6 exact");
        ensure(supplied.test(a,3,3)&&supplied.answer==b,"submitted Q6 exact");
        std::cout<<"Strict cap attained at minimum width after "<<rep<<" deterministic trials"<<std::endl;
        return;
    }
    std::cout<<"No Q6 extension in 5000 trials. Q5 strict example does not have minimum width."<<std::endl;
}
}
int main(){
    init();join::setup();face_table();ind::setup();ind::initializeAxes();
    stress::match5();stress::strict();
}
