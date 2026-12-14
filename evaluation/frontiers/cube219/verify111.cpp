// Remaining 111-vertex case at length 220. For the tight case
// E = 98 choose a minimum cut missing the four end transitions.
#include "join111.hpp"
#include <fstream>
#include <limits>

namespace scan {
using boundary111::Search;

// If the 56-face has e edges, put it first iff the 55-face has
// at most this many. A negative cap requests the other orientation.
int first56(int e){
    if(e<41)return -1;
    if(e==41)return 45;
    return min(51,max(e,min(e+3,48)));
}
int limit(int a,int e){
    if(a==56)return first56(e);
    int other=55;
    while(other>=0 && first56(other)>=e)--other;
    return other;
}
void checkPolicy(){
    int left=0,right=0;
    for(int x=0;x<56;x++)for(int y=0;y<55;y++)for(int t=0;t<=13;t++){
        if(x+y+t<98 || x+y<7*t || 2*x+t>112 || 2*y+t>110)continue;
        if(y<=first56(x)){
            require(x>=41 && (x>42 || y<=45) && (x!=43 || y<=46),"56 orientation");
            ++left;
        }else{
            require(y>=46 && x<=limit(55,y),"55 orientation");
            ++right;
        }
    }
    require(left==817 && right==465,"orientation counts");
    cout<<"Scalar orientations 56 first="<<left<<" 55 first="<<right<<std::endl;
}
void setup(){
    init();face_table();join::setup();profiles::setup();
    catalog();
    require(six[29].size()==1939 && six[32].size()==6,"small catalogue");
    for(auto& list:five)std::vector<Small>().swap(list);
    prism::setup();supplement::setup();
    checkPolicy();
}
struct Group {
    Search work{};
    int a,e;
    U attempted=0,eligible=0;
    Group(int first,int edges):a(first),e(edges){
        work.globalMinimum=true;
        work.useTightCase=true;
        work.project=true;
        work.maxOppositeEdges[0]=limit(a,e);
    }
    void tryMask(W A,const array<int,7>& c){
        int lo=14,hi=-1;
        ++attempted;
        work.validWidths[0]=0;
        for(int t=0;t<=13;t++){
            int f=min(work.maxOppositeEdges[0],111-a-max(1,(t+1)/2));
            int debt=0;
            for(int x:c)debt+=max(0,t-x);
            if(e+f+t<98 || f<debt)continue;
            work.validWidths[0]|=1u<<t;
            lo=min(lo,t);
            hi=max(hi,t);
        }
        if(lo<=hi)hi=split_cap(c,64-a,hi);
        if(lo<=hi)hi=profiles::cap(A,c,hi,lo);
        if(lo<=hi){
            ++eligible;
            require(!work.test(A,lo,hi),"exhaustive mode");
        }
    }
};
struct Totals {
    U scans=0,eligible=0,tests=0,exterior=0,passed=0;
    bool any=false;
    void finish(Group& g){
        auto& s=g.work;
        cout<<"Group a="<<g.a<<" e="<<g.e<<" cap="<<s.maxOppositeEdges[0]<<" masks="<<g.attempted
            <<" entered="<<g.eligible<<" tests="<<s.seen[13]<<" exterior="<<s.genuine
            <<" survivors 220 "<<s.survived
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        scans+=g.attempted;
        eligible+=g.eligible;
        tests+=s.seen[13];
        exterior+=s.genuine;
        passed+=s.survived;
        any|=s.unresolved;
    }
};
U number(const char* value){
    std::string s=value;
    require(!s.empty() && s.find_first_not_of("0123456789")==std::string::npos,"bad number");
    return std::stoull(s);
}
int solve(const char* filename,U first,U last){
    std::ifstream src(filename);
    require(src.good(),"input catalogue");
    U next=0,counts[2]={};
    int oldA=0,oldE=0;
    W previous=0;
    Totals totals;
    Group active(56,41);
    for(;;){
        src>>std::ws;
        if(src.eof())break;
        int a,e;
        U low,high;
        require(bool(src>>a>>e>>low>>high),"invalid record");
        W A=W(low)|(W(high)<<64);
        require((a==56 && e>=41 && e<56) || (a==55 && e>=46 && e<55),"bad stratum");
        require(!oldA || a<oldA || (a==oldA && (e>oldE || (e==oldE && A>previous))),"catalogue order");
        ++counts[a-55];
        previous=A;oldA=a;oldE=e;
        W inner;
        require(size(A)==a && forest(A,full_adj,inner),"bad 7-face");
        array<int,7> c;
        int actual=0;
        for(int i=0;i<7;i++){c[i]=edges(A,i);actual+=c[i];}
        require(actual==e && std::is_sorted(c.begin(),c.end()),"invalid direction counts");
        U index=next++;
        if(index<first || index>=last)continue;
        if(a!=active.a || e!=active.e){
            if(active.attempted)totals.finish(active);
            active=Group(a,e);
        }
        active.tryMask(A,c);
        int step=e>=50?250:e>=48?1024:a==56?8192:50000;
        if(active.attempted%step==0){
            cout<<"Checkpoint next="<<next<<" a="<<a<<" e="<<e
                <<" group="<<active.attempted<<" tests="<<active.work.seen[13]
                <<" exterior="<<active.work.genuine<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        }
    }
    if(active.attempted)totals.finish(active);
    require(counts[0]==2308704 && counts[1]==772134,"incomplete catalogue");
    require(first<next && totals.scans==min(next,last)-first,"scan coverage");
    bool full=first==0 && last>=next;
    cout<<(full?"FULL":"PARTIAL")<<" range=["<<first<<","<<min(next,last)<<") total="<<next
        <<" entered="<<totals.eligible<<" tests="<<totals.tests<<" exterior="<<totals.exterior
        <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
    require(totals.any==bool(totals.passed),"survivor count overflow");
    cout<<"v=111 survivors 220 "<<totals.passed<<std::endl;
    return totals.any?1:0;
}
}
#ifndef CHECKS_ONLY
int main(int argc,char**argv){
    require(argc>=2 && argc<=4,"catalogue [first [last]]");
    U start=argc>=3?scan::number(argv[2]):0;
    U stop=argc==4?scan::number(argv[3]):std::numeric_limits<U>::max();
    require(start<stop,"invalid interval");
    scan::setup();
    return scan::solve(argv[1],start,stop);
}
#endif
