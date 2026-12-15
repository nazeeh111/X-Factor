// Challenge the unbalanced branch using only the older local search.
// No new projection, path-width, vacancy or attachment filter is used.
#include "more/observed.hpp"
#include <string>
namespace rawcheck {
using namespace ind;
Word total=0,solutions=0;
void found(Mask a,Mask b,const Graph& g){
    ++solutions;
    ensure(g.vertices==111&&g.small<=1&&g.edges>=99,"bad local solution");
    if(solutions<=8)
        cout<<"Raw mask e="<<g.edges<<" t="<<g.uses[7]<<" A="<<Word(a)<<" "<<Word(a>>64)
            <<" B="<<Word(b)<<" "<<Word(b>>64)<<endl;
}
void run(int size,Word stride){
    string file="q7-"+to_string(size)+".bin";
    ifstream stream(file,ios::binary);Word n;
    ensure(bool(stream.read((char*)&n,8)),"missing catalogue");
    Partner p;p.observe=found;
    for(Word i=0;i<n;i+=stride){
        Mask a;
        if(stride!=1)stream.seekg(8+16*i);
        ensure(bool(stream.read((char*)&a,16))&&size128(a)==size,"input mask");
        ensure(!p.run(a,111,99,1,16383,7),"unexpected observer stop");
        ++total;
        if(total%100000==0)p.count.report(size,i+1);
    }
    if(stride==1)ensure(stream.peek()==char_traits<char>::eof(),"trailing data");
    p.count.report(size,n);
    cout<<"Unscreened size="<<size<<" records="<<n<<" stride="<<stride<<" cumulative="<<total
        <<" solutions="<<solutions<<endl;
}
}
int main(int argc,char** argv){
    ind::setup();ind::initializeAxes();
    int step=argc>1?stoi(argv[1]):1;
    ind::ensure(step>=1,"step");
    for(int a=64;a>=57;--a)rawcheck::run(a,step);
}
