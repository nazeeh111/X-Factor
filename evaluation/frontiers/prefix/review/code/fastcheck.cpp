// Compare the row recursion against raw enumeration of small labelled row
// products. The only optional change to the solver is to zero all charges.
#define ROW_CHECK
#include "fasttiles.hpp"
#include "examples.hpp"
#include "extra.hpp"
namespace brute {
using namespace tile;
int cases=0,skipped=0,negatives=0,low=0,twos=0;
Word total=0,local=0,paid=0,positive=0,retained=0;
bool raw(Mask a,Mask b,int maxf,int& width){
    bool present[256],seen[256]={};
    int degrees[256]={},by[8]={},st[256],f=0;
    for(int i=0;i<256;i++)present[i]=((i<128?a:b)>>(i%128))&1;
    int e=0;
    for(int i=0;i<256;i++)if(present[i])for(int j=0;j<8;j++){
        int y=i^(1<<j);
        if(y<i||!present[y])continue;
        if(++degrees[i]>2||++degrees[y]>2)return false;
        ++e;++by[j];
        if(i>=128)++f;
    }
    if(e<98||f>maxf||by[7]!=*min_element(by,by+8))return false;
    int tiny=0;
    for(int i=0;i<256;i++)if(present[i]&&!seen[i]){
        int top=1,n=0,twice=0;
        st[0]=i;seen[i]=true;
        while(top){
            int j=st[--top];twice+=degrees[j];n++;
            for(int k=0;k<8;k++){
                int y=j^(1<<k);
                if(present[y]&&!seen[y]){st[top++]=y;seen[y]=true;}
            }
        }
        if(twice!=2*(n-1)||(n<=2&&++tiny>2))return false;
    }
    low+=e==98;twos+=tiny==2;
    width=by[7];
    return true;
}
bool compatible(Mask a,Mask b,int t){
    int need=max(1,220-2*(q7.count(a)+q7.count(b)+t));
    int cost[joint::K]={},single[8][joint::K],both[8][joint::K];
    for(int i=0;i<8;i++){
        U a0=gather(a,i),b0=gather(b,i),wanted=0;
        for(unsigned s=a0;s;s&=s-1){
            int bit=__builtin_ctz(s),x=i+8*bit,d=(b>>x)&1;
            for(int j=0;j<7;j++)d+=(a>>(x^(1<<j)))&1;
            if(d<=1)wanted|=1u<<bit;
        }
        int v[joint::K];
        joint::bound(a0,b0,a0^wanted,0,v,single[i],both[i]);
        for(int k=0;k<joint::K;k++)cost[k]+=v[k];
    }
    for(int k=0;k<joint::K;k++){
        // Enumerate all possible pairs of rows receiving omissions.
        int best=0;
        for(int i=0;i<8;i++)for(int j=i;j<8;j++)
            best=max(best,i==j?both[i][k]:single[i][k]+single[j][k]);
        if(cost[k]-best-2*joint::lam[k]+(5-joint::mu[k]-joint::nu[k])*need>220)return false;
    }
    return true;
}
struct Check {
    Census actual;
    Search job;
    Search::State state{};
    Word expected[14]={};
    Mask A,B;
    int count=0;
    Check(Mask a,Mask b):job(actual),A(a),B(b){}
    bool prepare(){
        job.A=A;job.eA=q7.count(A);job.maxF=basis::cap(size128(A),job.eA);
        job.lo=max(0,98-job.eA-job.maxF);
        job.hi=min(13,(job.eA+job.maxF)/7);
        job.threshold=0;
        for(int j=0;j<7;j++)job.d[j]=q7.used(A,j);
        for(int i=0;i<8;i++){
            U x=gather(A,i),y=gather(B,i),blocked=0,occupied=0;
            for(U s=x;s;s&=s-1){
                int k=__builtin_ctz(s),id=i+8*k,d=0;
                for(int j=0;j<7;j++)d+=(A>>(id^(1<<j)))&1;
                if(d>=1)occupied|=1u<<k;
                if(d>=2)blocked|=1u<<k;
            }
            job.Af[i]=x;job.blocked[i]=blocked;job.inA[i]=occupied;
            Entry& e=entry(x,blocked);
            if(e.highest-pop(y)>2)return false;
            auto& v=job.opts[i];
            for(auto r:e.list[pop(y)])if(r.mask==y)v.push_back(r);
            ensure(v.size()==1,"known row absent");
            for(int same=1;same>=0;same--)for(auto r:e.list[pop(y)])if(v.size()<3&&r.mask!=y){
                if((r.t==v[0].t)==bool(same))v.push_back(r);
            }
            state.choices[i]=bit(v.size())-1;
        }
        for(int& v:job.order)v^=cases&7;
        return true;
    }
    void enumerate(int at,Mask b){
        if(at<8){
            for(auto v:job.opts[at])enumerate(at+1,b|scatter(v.mask,at));
            return;
        }
        ++total;int t;
        if(!raw(A,b,job.maxF,t)){ensure(B!=b,"lost raw witness");return;}
        ++local;
        if(!compatible(A,b,t)){++paid;return;}
        ++expected[t];++retained;positive+=t>0;
    }
    void run(){
        if(!prepare()){++skipped;return;}
        ++cases;
        enumerate(0,0);
        ensure(job.visit(state),"invalid profile");
        for(int t=0;t<=13;t++)ensure(actual.byT[t]==expected[t],"row search or charge mismatch");
        if(actual.seen)++negatives;
    }
};
void run(){
    for(auto x:testRows)
        Check(Mask(x.a)|(Mask(x.b)<<64),Mask(x.c)|(Mask(x.d)<<64)).run();
    for(auto v:extraRows)
        Check(Mask(v.a)|(Mask(v.b)<<64),Mask(v.c)|(Mask(v.d)<<64)).run();
    cout<<"Rows neutral="<<joint::neutral<<" groups="<<cases<<" skipped="<<skipped<<" products="<<total
        <<" edge98="<<low<<" tiny2="<<twos<<" local="<<local<<" charge failures="<<paid<<" retained="<<retained
        <<" positive width="<<positive<<" nonempty groups="<<negatives<<endl;
    ensure(cases&&retained&&total>retained&&negatives,"empty row control");
    if(joint::neutral)ensure(!paid&&positive,"soft control");
    else ensure(paid,"missing charge rejection");
}
}
int main(int argc,char** argv){
    tile::init();ind::ensure(argc==2,"neutral flag");
    joint::neutral=stoi(argv[1]);
    brute::run();
}
