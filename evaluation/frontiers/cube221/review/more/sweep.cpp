// Enumerate every unbalanced first layer of a possible Q8 linear forest
// on 112 vertices with at least 99 edges and at most two small components.
// Observe each realized mask and bound its possible global continuation.
#include "observed.hpp"
#include "extension.hpp"
namespace sweep {
using namespace ind;
ofstream out;
Word examples=0,byEdge[112]={},meeting[5]={},genuine=0;
int highest=-1;
void record(Mask a,Mask b,const Graph& g){
    ensure(g.vertices==112&&g.edges>=99&&g.edges<112&&g.small<=2,"wrong local realization");
    ext::Bound bound(ext::Set{{a,b}});
    ensure(bound.edges==g.edges&&bound.v==g.vertices,"different induced graph");
    auto r=bound.analyze();
    ++byEdge[g.edges];++examples;
    for(int i=0;i<=4;++i)meeting[i]+=r.maximum>=108+i;
    if((examples<=8)||r.maximum>highest){
        cout<<"Candidate "<<examples<<" e="<<g.edges<<" tiny="<<g.small<<" A="<<Word(a)<<" "<<Word(a>>64)
            <<" B="<<Word(b)<<" "<<Word(b>>64)<<" incident="<<r.independent<<" possibleOpposite="<<r.maximum<<endl;
    }
    highest=max(highest,r.maximum);
    out.write(reinterpret_cast<const char*>(&a),sizeof a);
    out.write(reinterpret_cast<const char*>(&b),sizeof b);
}
void positive(Mask a,Mask b,const Graph& g){
    ensure(a==2825082889ULL&&b==118764233ULL&&g.edges==20,"observer control");
    ++genuine;
}
void controls(){
    Partner p;
    p.observe=positive;p.exact=true;p.witness=118764233ULL;
    ensure(!p.run(2825082889ULL,24,20,2,8,5)&&genuine==1,"lost or repeated observation");
    cout<<"Q6 exact positive observed once while continuing."<<endl;
}
void go(int upper,int lower,Word offset,Word end){
    string name="more/records112-"+to_string(upper)+"-"+to_string(lower)+"-"+to_string(offset)+"-"+to_string(end)+".bin";
    ensure(!ifstream(name,ios::binary),"would overwrite previous attempt");
    out.open(name,ios::binary);ensure(bool(out),"open witness records");
    for(int a=upper;a>=lower;a--){
        ifstream input("q7-"+to_string(a)+".bin",ios::binary);
        Word n=0;
        input.read(reinterpret_cast<char*>(&n),sizeof n);
        ensure(bool(input)&&offset<=n,"catalogue input");
        if(offset)input.seekg(sizeof n+offset*sizeof(Mask));
        cout<<"Input size "<<a<<" count="<<n<<" from="<<offset<<" to="<<min(end,n)<<endl;
        Partner p;p.observe=record;
        Mask prev=0;
        Word i=offset;
        for(;i<min(end,n);i++){
            Mask A;
            input.read(reinterpret_cast<char*>(&A),sizeof A);
            ensure(bool(input)&&size128(A)==a&&A>prev,"invalid input order");
            prev=A;
            // A forest of 112 vertices has at most 111 edges. Its least
            // direction occurs at most 13 times. All widths 0..13 enter.
            ensure(!p.run(A,112,99,2,16383,7),"observer stopped search");
            if((i+1)%100000==0){
                p.count.report(a,i+1);
                out.flush();ensure(bool(out),"flushing witnesses");
            }
        }
        if(i==n)ensure(input.peek()==char_traits<char>::eof(),"trailing records");
        p.count.report(a,i);
        cout<<"Completed size "<<a<<" ["<<offset<<","<<i<<") of "<<n<<" cumulative masks="<<examples<<endl;
        offset=0;
    }
    out.close();ensure(bool(out),"witness output closed");
    cout<<"Complete observations="<<examples<<" largest possible opposite bound="<<highest<<" records="<<name<<endl;
    cout<<"Order-112 counts by edges";
    for(int e=99;e<=111;e++)cout<<" e"<<e<<"="<<byEdge[e];
    cout<<endl;
    for(int i=0;i<=4;i++)cout<<"M>="<<219+i<<" remain after upper bound="<<meeting[i]<<endl;
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();sweep::controls();
    if(argc==1)return 0;
    int upper=std::stoi(argv[1]),lower=argc>=3?std::stoi(argv[2]):upper;
    auto start=argc>=4?std::stoull(argv[3]):0;
    auto end=argc>=5?std::stoull(argv[4]):~ind::Word(0);
    ind::ensure(upper<=64&&upper>=lower&&lower>=57,"must use only 57 through 64");
    sweep::go(upper,lower,start,end);
}
