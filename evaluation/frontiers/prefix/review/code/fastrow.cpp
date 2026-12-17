// One ordered input stream. The local maxima select the search method
// independently for each record, without changing the required widths.
#include "fasttiles.hpp"
namespace crossing219 {
using namespace ind;
void run(int a,const string& name,Word lo,Word hi,Word step,int maxLoss){
    ensure((a==55||a==56)&&step>0&&maxLoss>=0&&maxLoss<=2,"scope");
    tile::init();
    ifstream file(name,ios::binary);
    Word n=0;
    ensure(bool(file.read((char*)&n,8))&&lo<=n&&lo<=hi,"range");
    file.seekg(0,ios::end);ensure(Word(file.tellg())==8+16*n,"size");
    hi=min(hi,n);
    cout<<"Size "<<a<<" input "<<name<<" records="<<n<<" from="<<lo<<" to="<<hi<<" stride="<<step<<endl;
    Partner p;p.dismiss=check219::dismiss;p.observe=check219::found;
    tile::Census stats;
    Word rows=0,total=0,empty=0;
    for(Word i=lo;i<hi;i+=step){
        Mask s;
        file.seekg(8+16*i);ensure(bool(file.read((char*)&s,16))&&size128(s)==a,"input record");
        int e=q7.count(s);ensure(e>=48,"high interval");
        double start=double(clock())/CLOCKS_PER_SEC;
        int slack=tile::loss(s);
        if(slack<0){
            ++empty;
        }else if(slack<=maxLoss){
            tile::Split q(stats);
            ensure(q.categorize(s,0,13,110),"invalid tile job");
            ++rows;
        }else{
            int active=basis::active(s,a,e,true);
            if(active)ensure(!p.run(s,111,98,2,active),"wrong observer");
        }
        ++total;
        double cpu=double(clock())/CLOCKS_PER_SEC-start;
        if(total<=3||total%500==0||cpu>0.5){
            cout<<"Seen "<<i<<" slack="<<slack<<" last="<<cpu<<" ";
            stats.show();
        }
    }
    cout<<"Rows="<<rows<<" empty="<<empty<<" direct="<<(total-rows-empty)<<" maxloss="<<maxLoss<<endl;
    stats.show();
    p.count.report(a,hi);
    cout<<"Closed "<<name<<" ["<<lo<<","<<hi<<") of "<<n<<" stride="<<step<<" cumulative="<<total
        <<" candidates="<<(check219::cases+stats.passed)<<" direct="<<(check219::compared+stats.seen)
        <<" best="<<max(check219::upper,stats.largest)<<" remaining="<<(check219::residual+stats.beyond[0])<<endl;
}
}
int main(int argc,char** argv){
    ind::ensure(argc==6||argc==7,"order input start stop step [max loss]");
    crossing219::run(stoi(argv[1]),argv[2],stoull(argv[3]),stoull(argv[4]),stoull(argv[5]),argc==7?stoi(argv[6]):2);
}
