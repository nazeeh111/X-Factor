#include "fast_partner.cpp"
namespace ind {
// The small oracle uses graph traversal on numeric labels. Compare the
// bounded search to it for every Q4 mask and every nonempty set of widths.
struct Reference {
    int e=0,d[4]={},tiny=0;
    bool read(int mask){
        int adjacency[16]={};
        for(int i=0;i<16;i++)if(mask&(1<<i)){
            for(int j=i+1;j<16;j++)if(mask&(1<<j)){
                if(__builtin_popcount(i^j)!=1)continue;
                adjacency[i]|=1<<j;
                adjacency[j]|=1<<i;
                ++e;++d[__builtin_ctz(i^j)];
            }
        }
        for(int neighbors:adjacency)if(__builtin_popcount(neighbors)>2)return false;
        while(mask){
            int active=mask&-mask;
            mask-=active;
            int v=0,twice=0;
            while(active){
                int i=__builtin_ctz(active);active&=active-1;
                active|=adjacency[i]&mask;mask&=~adjacency[i];
                twice+=__builtin_popcount(adjacency[i]);v++;
            }
            if(twice!=2*v-2)return false;
            tiny+=v<=2;
        }
        return true;
    }
};
void differential(){
    Partner p;
    int good=0,exact=0,quota=0,queries=0,yes=0,partial=0,naive=0,sourceStronger=0;
    for(int a=0;a<256;a++){
        int table[3][9][4];
        for(auto& limits:table)for(auto& counts:limits)for(int& high:counts)high=-1;
        bool allowed=false;
        for(int b=0;b<256;b++){
            Reference q;
            bool real=q.read(a+256*b);
            Graph z;
            ensure(z.inspect(a,b,3)==real,"Q4 graph mismatch");
            if(!real)continue;
            good++;
            if(!b)allowed=true;
            ensure(z.edges==q.e&&z.small==q.tiny,"Q4 totals");
            // Arbitrary partial choices, even when the split is not minimum.
            for(int parity=0;parity<2;parity++){
                int full=0;
                for(int x=0;x<8;x++)if(((a&b)&(1<<x))&&(__builtin_popcount(x)%2==parity))full|=1<<x;
                for(int f=full;;f=(f-1)&full){
                    int sources=0,one=0,live=0,touched=0,contacts=0,hEdges=0;
                    for(int x=0;x<8;x++)if(!(a&(1<<x))){
                        int nb=(1<<(x^1))|(1<<(x^2))|(1<<(x^4));
                        if(!(nb&f))continue;
                        touched++;
                        if(__builtin_popcount(nb&f)==1){
                            sources|=nb&f;one++;
                            if(nb&~a)live|=nb&f;
                        }
                        if(b&(1<<x)){
                            contacts++;
                            hEdges+=__builtin_popcount(nb&b&~a);
                        }
                    }
                    int m=__builtin_popcount(f);
                    int cap=(m+__builtin_popcount(sources))/2;
                    ensure(contacts<=cap && hEdges<=__builtin_popcount(live),"distinct-source capacity");
                    sourceStronger+=cap<min({m,touched,(m+one)/2});
                    partial++;
                    if(!f)break;
                }
            }
            // The false bound permits only one B edge per crossing away
            // from the free graph. A genuine positive can require two.
            int free=b&~a;
            for(int j=0;j<8;j++)if((a&b)&(1<<j))for(int dim=1;dim<=4;dim*=2)free&=~(1<<(j^dim));
            auto edges=[](int s){
                int v=0;for(int i=0;i<8;i++)if(s&(1<<i))for(int j=0;j<i;j++)
                    if((s&(1<<j))&&__builtin_popcount(i^j)==1)++v;
                return v;
            };
            naive+=edges(b)>edges(free)+q.d[3];
            if(q.d[3]>*min_element(q.d,q.d+4)||q.tiny>2)continue;
            int t=q.d[3],v=__builtin_popcount(b),total=v+__builtin_popcount(a);
            for(int lim=q.tiny;lim<=2;lim++)table[lim][v][t]=max(table[lim][v][t],q.e);
            p.exact=true;p.witness=b;
            ensure(p.run(a,total,q.e,q.tiny,1<<t,3)&&p.answer==Mask(b),"Q4 exact positive lost");
            exact++;
            if(q.tiny){
                ensure(!p.run(a,total,q.e,q.tiny-1,1<<t,3),"Q4 reduced quota accepted");
                quota++;
            }
        }
        if(!allowed)continue;
        p.exact=false;
        for(int q=0;q<=2;q++)for(int v=0;v<=8;v++)for(int choices=1;choices<16;choices++){
            int optimum=-1;
            for(int w=0;w<4;w++)if((choices>>w)&1)optimum=max(optimum,table[q][v][w]);
            for(int test=max(0,optimum);test<=optimum+1;test++){
                bool got=p.run(a,v+__builtin_popcount(a),test,q,choices,3);
                if(got!=(test<=optimum)){
                    cerr<<"mismatch a="<<a<<" bsize="<<v<<" q="<<q<<" widths="<<choices
                        <<" expected="<<optimum<<" tried="<<test<<" got="<<got<<endl;
                    throw runtime_error("Q4 discrepancy");
                }
                queries++;yes+=got;
            }
        }
    }
    ensure(good==14911&&naive>0&&partial>0,"unexpected exhaustive controls");
    cout<<"Q4 forests="<<good<<" fixed="<<exact<<" stricter quota rejected="<<quota
        <<" arbitrary-width thresholds="<<queries<<" positive="<<yes
        <<" partial choices="<<partial<<" stricter source cap="<<sourceStronger
        <<" false one-edge allowance loses="<<naive<<endl;
}
Mask make(Word l,Word h){return (Mask(h)<<64)|l;}
void fixtures(){
    struct Case {Word lo,hi,otherLo,otherHi;int e;};
    // Three earlier 114-vertex controls after a deletion, and an actual
    // path layer with both crossing colours. The constants come only from
    // the control part of the packet. The exclusion consumes no examples.
    Case rows[]={
        {10850739854311461225ULL,7595436866968905878ULL,7595436866968903830ULL,10850739854311461225ULL,91},
        {16436761914238886916ULL,2009982142156315620ULL,2009946957783179288ULL,16436761931553227795ULL,88},
        {16436761931553185794ULL,2009982142156315620ULL,2009946923423442968ULL,16436761931553227795ULL,85},
        {3333105299317558064ULL,10492347004698775588ULL,10492382184775901387ULL,7944772647455005700ULL,95}
    };
    for(auto q:rows){
        Mask A=make(q.lo,q.hi),B=make(q.otherLo,q.otherHi);
        Graph g;
        ensure(g.inspect(A,B,7)&&g.small<=2&&g.edges==q.e&&g.uses[7]==*min_element(g.uses,g.uses+8),"bad Q8 control");
        Partner p;p.exact=true;p.witness=B;
        int widths=1<<g.uses[7];
        ensure(p.run(A,g.vertices,g.edges,g.small,widths)&&p.answer==B,"Q8 exact mask lost");
        ensure(!p.run(A,g.vertices,g.edges+1,2,widths),"fixed mask extra edge");
        p.exact=false;
        ensure(!p.run(A,g.vertices,100,2,widths),"100 achieved in control");
        cout<<"Q8 fixture vertices="<<g.vertices<<" edges="<<g.edges<<" tiny="<<g.small
            <<" directions";
        for(int d:g.uses)cout<<" "<<d;
        cout<<" exact recovered, extra edge rejected, all opposite masks below 100"<<endl;
    }
    Partner boundary;
    auto A=make(10836058273164585109ULL,1612686237068002658ULL);
    ensure(!boundary.run(A,114,101,2,(1<<11)|(1<<12)),"earlier boundary case");
    cout<<"Q8 boundary widths 11,12 at v114 target 101 reject"<<endl;
}
void full(int from,int through,Word start,Word stop) {
    for(int a=from;a>=through;a--){
        ifstream input("q7-"+to_string(a)+".bin",ios::binary);
        Word n=0;
        input.read((char*)&n,sizeof n);
        ensure(bool(input),"missing or short Q7 file");
        cout<<"Input size "<<a<<" count="<<n<<" from="<<start<<" to="<<min(stop,n)<<endl;
        ensure(start<=n,"offset");
        if(start)input.seekg(sizeof n+start*sizeof(Mask));
        Mask previous=0;
        Partner p;
        Word k=start;
        for(;k<min(n,stop);k++){
            Mask A;
            input.read((char*)&A,sizeof A);
            ensure(bool(input)&&A>previous&&size128(A)==a,"corrupt record");
            previous=A;
            if(p.run(A)){
                Mask B=p.answer;
                cout<<"Counterexample A=("<<Word(A)<<","<<Word(A>>64)<<") B=("
                    <<Word(B)<<","<<Word(B>>64)<<")"<<endl;
                throw runtime_error("candidate survives");
            }
            if((k+1)%100000==0)p.count.report(a,k+1);
        }
        if(k==n)ensure(input.peek()==char_traits<char>::eof(),"trailing masks");
        p.count.report(a,k);
        cout<<"Completed size "<<a<<" ["<<start<<","<<k<<") of "<<n<<endl;
        start=0;
    }
    cout<<"No realization in the specified catalogue interval."<<endl;
}
}
int main(int argc,char** argv) {
    ind::setup();ind::initializeAxes();
    if(argc==1){ind::differential();ind::fixtures();return 0;}
    int upper=stoi(argv[1]);
    int lower=argc>=3?stoi(argv[2]):upper;
    ind::Word offset=argc>=4?stoull(argv[3]):0;
    ind::Word stop=argc>=5?stoull(argv[4]):~ind::Word(0);
    ind::ensure(upper<=64&&upper>=lower&&lower>=57,"size interval");
    ind::full(upper,lower,offset,stop);
}
