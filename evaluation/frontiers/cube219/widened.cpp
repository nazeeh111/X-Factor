// Cross-check all first masks with 51 or more edges with the older, less restrictive
// opposite-face search. This file does not include join111.hpp.
#include "join.hpp"
#include <fstream>

struct Wider {
    shared_least::Search solver{};
    U masks=0;
    int a,e,cap;
    Wider(int sizeA,int edgesA,int opposite):a(sizeA),e(edgesA),cap(opposite){
        solver.total=111;
        solver.goal=98;
        solver.tinyCap=2;
        solver.project=true;
        solver.globalMinimum=true;
        solver.maxOppositeEdges[0]=cap;
    }
    void tryMask(W A){
        ++masks;
        W inner;
        require(size(A)==a && forest(A,full_adj,inner),"invalid first face");
        int actual=0;
        for(int i=0;i<7;i++)actual+=edges(A,i);
        require(actual==e,"wrong edge group");
        // Deliberately skip the width screens on A and run the parent
        // join with every width, including those ruled out by incidence.
        require(!solver.test(A,0,13),"widened search stopped");
        if(masks%25==0)cout<<"Progress a="<<a<<" e="<<e<<" masks="<<masks
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
    }
    bool finish()const{
        cout<<"Wider a="<<a<<" e="<<e<<" cap="<<cap<<" masks="<<masks
            <<" tests="<<solver.seen[13]<<" exterior="<<solver.genuine
            <<" edge98="<<solver.edgeHistogram[98]<<" survivors220="<<solver.survived[0]
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        return !solver.possibleBySize[0][0] && !solver.survived[0];
    }
};

int main(int argc,char**argv){
    require(argc==2,"choose a verified catalogue");
    init();face_table();join::setup();catalog();
    for(auto& row:five)std::vector<Small>().swap(row);
    prism::setup();
    Wider left(56,51,51),top(56,52,51),right(55,51,50);
    std::ifstream input(argv[1]);
    require(input.good(),"input file");
    U count=0,lowHalf,highHalf;
    int a,e;
    while(input>>a>>e>>lowHalf>>highHalf){
        ++count;
        W A=W(lowHalf)|(W(highHalf)<<64);
        if(a==left.a && e==left.e)left.tryMask(A);
        if(a==top.a && e==top.e)top.tryMask(A);
        if(a==right.a && e==right.e)right.tryMask(A);
        if(e>=51)require((a==56 && (e==51 || e==52)) || (a==55 && e==51),"unexpected high group");
    }
    require(input.eof() && count==3080838 && left.masks==397 && top.masks==63 && right.masks==498,"incomplete widened test");
    bool firstOK=left.finish(),topOK=top.finish(),secondOK=right.finish();
    return firstOK && topOK && secondOK?0:1;
}
