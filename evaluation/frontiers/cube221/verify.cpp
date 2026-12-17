// Exhaustive search for layers of a long induced path in Q9.
// Run "balanced" and "large" for the 112-vertex conclusion.
// The large section additionally tests 111 vertices in the same traversal.
#include "join.hpp"
#include <limits>
#include <string>

namespace run {
using extension::layers;
using shared_least::Search;

void setup(){
    init();
    join::setup();
    face_table();
    profiles::setup();
    catalog();
    direct28::run();
    for(auto& v:five)std::vector<Small>().swap(v);
    prism::setup();
}

void controls(){
    // Two disjoint Q6 masks. Lift a symmetry of the higher-edge one.
    U x=7595436866968903830ULL,y=10850739854311461225ULL;
    U X=normal<U,6>(x),Y=normal<U,6>(y);
    require(size(x)==28 && size(y)==28 && !(x&y),"balanced fixture");
    require(six[28].count(X) && six[28].count(Y),"missing dense Q6 class");
    int p[6]={0,1,2,3,4,5};
    U R=0;
    do{
        U a=0,b=0;
        for(int i=0;i<64;i++){
            int j=0;
            for(int k=0;k<6;k++)j|=((i>>k)&1)<<p[k];
            a|=((y>>i)&1)<<j;
            b|=((x>>i)&1)<<j;
        }
        for(int t=0;t<64;t++){
            U c=0,d=0;
            for(int i=0;i<64;i++){
                c|=((a>>i)&1)<<(i^t);
                d|=((b>>i)&1)<<(i^t);
            }
            if(c==Y){R=d;break;}
        }
        if(R)break;
    }while(std::next_permutation(p,p+6));
    require(R!=0,"cannot lift Q6 symmetry");
    W a=W(Y)|(W(R)<<64),b=W(R)|(W(Y)<<64);
    array<int,7> c;
    int e=0;
    for(int i=0;i<7;i++){c[i]=edges(a,i);e+=c[i];}
    require(e==45 && !(a&b),"balanced Q7 example");
    extension::Layer gen;
    gen.run(Y,8,44);
    require(layers.count(first_layer::align(a,c)),"failed to regenerate Q7 example");
    layers.clear();
    Search q;
    q.total=112;q.goal=90;q.exact=true;q.example=b;
    require(q.test(a,0,0) && q.answer==b,"lost 112-vertex example");
    q.goal=91;
    require(!q.test(a,0,0),"accepted extra edge");
    // Split the product in a direction of zero width.
    const int route[]={2,6,4,12,13,9,1,17,21,23,31,27,26,24};
    W product[2]={};
    for(int v:route)for(int low3=0;low3<8;low3++){
        int u=((v>>1)^(v>>2))&1;
        int other=v^(u?6:0)^1;
        int label=8*((size(U(low3))&1)?other:v)+low3;
        product[label&1]|=W(1)<<(label>>1);
    }
    q.example=product[1];q.goal=104;q.tinyCap=0;
    require(q.test(product[0],0,0),"lost 104-edge product");
    ++q.goal;
    require(!q.test(product[0],0,0),"accepted extra product edge");
    accelerated::Filter ext;
    require(!ext.possible(product[0],product[1],104,220,24),"product allowed at 220");
    require(ext.possible(product[0],product[1],104,204,24),"lost admitted relaxation");
    cout<<"Controls Q6 to Q8 passed. Product recovered at 104, rejected at 105. "
        <<"Exterior relaxation passes at 204 and fails at 220."<<std::endl;
}

struct Session {
    const std::string section;
    const U start,stop;
    U next=0,used=0,entered=0;
    bool unresolved[2][3]={};
    U local[2]={},survived[2][3]={};
    // The optional range is zero-based and half open. A partial run is
    // always labelled partial, even if it had no unresolved configurations.
    void solve(int d){
        if(layers.empty())return;
        int a=64-d;
        if(a==56){
            std::set<W> canon;
            for(W x:layers)canon.insert(normal<W,7>(x));
            cout<<"Q7 full normalization "<<layers.size()<<" -> "<<canon.size()<<std::endl;
            layers.swap(canon);
        }
        Search work;
        work.total=(a==56?112:111);
        work.goal=work.total-13;
        work.span=112-work.total;
        work.tieByZeros=a==56;
        work.globalMinimum=work.project=true;
        U begin=next,batch=0;
        for(W A:layers){
            U idx=next++;
            if(idx<start || idx>=stop)continue;
            int e=0,lo=14,hi=-1;
            array<int,7> c;
            for(int i=0;i<7;i++){c[i]=edges(A,i);e+=c[i];}
            require(size(A)==a && std::is_sorted(c.begin(),c.end()),"Q7 representative");
            for(int delta=0;delta<=work.span;delta++){
                int v=work.total+delta,b=v-a;
                work.maxOppositeEdges[delta]=a==56?e:b-1;
                unsigned widths=0;
                for(int t=0;t<=13;t++){
                    int f=min(work.maxOppositeEdges[delta],b-max(1,(t+1)/2));
                    if(e+f+t<v-13 || e+f<7*t)continue;
                    int need=0;
                    for(int x:c)need+=max(0,t-x);
                    if(need>f)continue;
                    widths|=1u<<t;
                    lo=min(lo,t);hi=max(hi,t);
                }
                work.validWidths[delta]=widths;
            }
            if(lo<=hi)hi=split_cap(c,d,hi);
            if(lo<=hi)hi=profiles::cap(A,c,hi,lo);
            if(lo<=hi){
                ++entered;
                require(!work.test(A,lo,hi),"expected exhaustive mode");
            }
            ++used;++batch;
            if(next%(a==56?2048:100000)==0){
                cout<<"Checkpoint section="<<section<<" next="<<next<<" a="<<a<<" ";
                work.stats(int(batch));work.report(a);
            }
        }
        cout<<"Batch ["<<begin<<","<<next<<") a="<<a<<" ";
        work.stats(int(batch));work.report(a);
        for(int delta=0;delta<=work.span;delta++){
            int n=work.total+delta-111;
            local[n]+=work.byExtra[delta];
            for(int j=0;j<3;j++){
                survived[n][j]+=work.survivedBySize[delta][j];
                unresolved[n][j]|=work.possibleBySize[delta][j];
            }
        }
        layers.clear();
    }
    void generate(int d){
        int floor=d==8?44:extension::minimum(d);
        extension::Layer gen;
        for(int v=32;v>=(65-d)/2;--v){
            int n=0;
            for(U l:six[v]){
                gen.run(l,d,floor);
                ++n;
                if(n%1000==0)cout<<"Q6 v="<<v<<" scanned="<<n<<" current="<<layers.size()
                    <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
                // A repeated mask in distinct batches is harmless.
                if(d<8 && layers.size()>=1600000)solve(d);
            }
        }
        cout<<"Q7 a="<<64-d<<" floor="<<floor<<" root calls="<<gen.considered
            <<" free="<<gen.prechecked<<" joins="<<gen.joins<<" trim="<<gen.nodes
            <<" emitted="<<gen.emitted<<" before orientation="<<gen.retained
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        solve(d);
    }
    int run(){
        if(section=="balanced")generate(8);
        else for(int d=7;d>=0;--d)generate(d);
        bool whole=start==0 && stop>=next;
        require(used>0 && used==min(stop,next)-start,"empty or incomplete requested interval");
        cout<<(whole?"FULL":"PARTIAL")<<" section="<<section<<" range=["<<start<<","<<min(next,stop)
            <<") total="<<next<<" entered="<<entered<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        for(int n=(section=="balanced"?1:0);n<=1;n++){
            cout<<"v="<<111+n<<" exterior="<<local[n]<<" survivors 220..222";
            for(int j=0;j<3;j++){
                cout<<" "<<survived[n][j];
                require(unresolved[n][j]==bool(survived[n][j]),"counter disagreement");
            }
            cout<<std::endl;
        }
        return unresolved[1][2]?1:0;
    }
};
U index(const char* input){
    std::string s=input;
    require(!s.empty() && s.find_first_not_of("0123456789")==std::string::npos,"bad index");
    return std::stoull(s);
}
}
#ifndef CHECKS_ONLY
int main(int argc,char**argv){
    require(argc>=2 && argc<=4,"choose balanced or large, optionally START and STOP");
    std::string section=argv[1];
    require(section=="balanced" || section=="large","unknown section");
    U start=argc>=3?run::index(argv[2]):0;
    U stop=argc==4?run::index(argv[3]):std::numeric_limits<U>::max();
    require(start<stop,"empty range");
    run::setup();run::controls();
    run::Session session{section,start,stop};
    return session.run();
}
#endif
