// Exact local order-111 fixtures for the exploratory 221-edge exclusion.
// These tests isolate the new vacancy condition from the local solver.
#define EXPERIMENT_AS_LIBRARY
#include "elevenx.cpp"
#include <array>
#undef EXPERIMENT_AS_LIBRARY
namespace direct {
using namespace ind;
int jobs=0,kept=0,unbalanced=0,shortfirst=0,nonzero=0,extra=0,denied=0,target=0,nonzeroGood=0,unbalancedGood=0;
int witnesses[3][2]={};
bool meets(Mask a,Mask b){
    int size=size128(a),cost=size-q7.count(a),t=size128(a&b);
    Mask j=a&b,need=0,tiny=0;
    for(Mask s=a;s;){
        int x=take(s),d=size128(q7.adj[x]&a);
        if(!d&&!(b&(Mask(1)<<x)))tiny|=Mask(1)<<x;
        if(!d||(d==1&&!(b&(Mask(1)<<x))))need|=Mask(1)<<x;
    }
    int x0=max(1,2*cost-t-1);
    int slack=(223-7*x0-2*cost)/2;
    int upper=slack>=13?64:max(56,48+slack);
    for(int p=-1;p<128;p++){
        if(size128(tiny)+(p>=0)>1)continue;
        Mask selected=need;
        if(p>=0){
            Mask v=Mask(1)<<p;
            if(!(v&selected))continue;
            selected^=v;
        }
        int cap=0,valid=1;
        for(int c=0;c<2;c++){
            Mask r=selected&(c?~q7.even:q7.even),all=0;
            for(Mask s=r;s;)all|=q7.adj[take(s)];
            if(size128(all&~a)-size128(r&j)>29)valid=0;
            cap+=2*size128(r)+size128((c?q7.even:~q7.even)&~a&~all);
        }
        if(valid&&cap>=111-upper)return true;
    }
    return false;
}
void sample(Mask a,Mask b){
    int va=size128(a),vb=size128(b);
    ensure(va+vb==111,"order");
    Graph g;
    if(!g.inspect(a,b,7)||g.small>1||g.edges<80||g.uses[7]!=*min_element(g.uses,g.uses+8))return;
    if(max(va,vb)>=57){
        if(va<vb)swap(a,b);
    }else if(q7.count(a)<q7.count(b)||(q7.count(a)==q7.count(b)&&va<vb))swap(a,b);
    int n=size128(a),f=q7.count(b),t=g.uses[7],e=q7.count(a);
    int top=n==55?e-1:n==56?e:110-n;
    ensure(top>=f,"orientation");
    int w[7];for(int k=0;k<7;k++)w[k]=q7.used(a,k);
    if(g.edges>=99)ensure(envelope::widths(a,e,111-n,top,t,t,w)==(1<<t),"envelope");
    bool pass=meets(a,b);
    int branch=n>=57?0:n==56?1:2;
    if((pass&&witnesses[branch][1]<2)||(!pass&&witnesses[branch][0]<2)){
        cout<<"Controlled "<<pass<<" order="<<n<<" e="<<g.edges<<" width="<<t
            <<" A="<<Word(a)<<" "<<Word(a>>64)<<" B="<<Word(b)<<" "<<Word(b>>64)<<endl;
    }
    witnesses[branch][int(pass)]++;
    target+=g.edges>=99;
    Partner p;
    p.exact=true;p.witness=b;
    ensure(p.run(a,111,g.edges,1,1<<t)==pass,"direct calculation mismatch");
    if(pass){
        ensure(p.answer==b,"other answer");
        ensure(!p.run(a,111,g.edges+1,1,1<<t),"extra edge");
        ++extra;
        unbalancedGood+=n>=57;nonzeroGood+=t>0;
    }else ++denied;
    ++jobs;kept+=pass;shortfirst+=n==55;unbalanced+=n>=57;nonzero+=t>=1;
    if(g.edges<97)return;
    filter::Profile index;index.labels(a,b);
    ext::Bound s(ext::Set{{a,b}});
    auto ans=projected::Fast(s).run();
    ensure(max(ans.byP[0],ans.byP[1])<=index.bound(111),"screen relation");
    if(jobs%50==1)projected::agree(ans,s.analyze());
}
void run(){
    const Word layer[3][4]={
        {10838359358483032470ULL,115902218922390ULL,7608384069219805590ULL,7608434193246819945ULL},
        {7608433999976240745ULL,42363729520170601ULL,10838218724073826688ULL,7523660198235761046ULL},
        {7393105642792587369ULL,1854422620989801ULL,11053638430916962454ULL,38669143572584086ULL}
    };
    for(auto& record:layer)for(int k=0;k<8;k++){
        Mask masks[2]={};
        for(int i=0;i<256;i++)if(record[i/64]&(Word(1)<<(i%64))){
            int x=(i&((1<<k)-1))|((i>>(k+1))<<k);
            masks[(i>>k)&1]|=Mask(1)<<x;
        }
        for(int j=0;j<2;j++)for(Mask s=masks[j];s;s&=s-1)sample(masks[j]^(s&-s),masks[1-j]);
    }
    const Word previous[3][4]={
        {10850739854311461225ULL,7595436866968905878ULL,7595436866968903830ULL,10850739854311461225ULL},
        {16436761914238886916ULL,2009982142156315620ULL,2009946957783179288ULL,16436761931553227795ULL},
        {16436761931553185794ULL,2009982142156315620ULL,2009946923423442968ULL,16436761931553227795ULL}
    };
    for(auto& record:previous)for(int k=0;k<8;k++){
        Mask masks[2]={};
        for(int i=0;i<256;i++)if(record[i/64]&(Word(1)<<(i%64))){
            int x=(i&((1<<k)-1))|((i>>(k+1))<<k);
            masks[(i>>k)&1]|=Mask(1)<<x;
        }
        for(int j=0;j<2;j++)for(Mask s=masks[j];s;s&=s-1){
            Mask left=masks[j]^(s&-s);
            if(nonzeroGood<160||unbalancedGood<160)for(Mask v=left;v;v&=v-1)sample(left^(v&-v),masks[1-j]);
            if(nonzeroGood<160||unbalancedGood<160)
                for(Mask v=masks[1-j];v;v&=v-1)sample(left,masks[1-j]^(v&-v));
        }
    }
    cout<<"Vacancy rejected="<<denied<<" at least 99 edges="<<target<<" retained unbalanced="<<unbalancedGood<<" retained nonzero width="<<nonzeroGood<<endl;
    cout<<"Order 111 controls="<<jobs<<" vacancy permitted="<<kept<<" extra-edge negatives="<<extra
        <<" unbalanced="<<unbalanced<<" first 55="<<shortfirst<<" positive width="<<nonzero<<endl;
}
}
int main(){
    ind::setup();ind::initializeAxes();envelope::initialize();ind::local::setup();projected::setup();filter::init();
    direct::run();
}
