// Alternative evaluation of the residual parameter ranges. No Apéry table
// or geometry routines. Intersect p intervals at fixed m and b, and use
// ordinary unbounded-sum membership with integer prefix counts.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>
#include <stdexcept>
#include <vector>

using namespace std;

void check(bool ok,const char* why) {
    if (!ok) throw runtime_error(why);
}
struct Record {
    long long attempts=0, valid=0;
    int minimum=numeric_limits<int>::max(), maximum=0;
};
int main(int argc, char** argv) {
    check(argc==3,"usage: residual ranges_file cover_log");
    ifstream ranges(argv[1]), log(argv[2]);
    check(bool(ranges) && bool(log),"could not open inputs");
    Record depth[199]{}, gap[7]{};
    long long Lsum=0,Dsum=0,Esum=0;
    int q,lo,hi,J,seen=0;
    set<int> cs;
    while (ranges>>q) {
        ++seen;
        check(bool(ranges>>lo>>hi>>J) && 4<=q && q<=198 && 4<=lo &&
              lo<=hi && hi<=999 && 1<=J && J<=q, "bad range");
        vector<int> starts(J);
        int F=0;
        for (int j=0;j<J;++j) {
            int& s=starts[j];
            check(bool(ranges>>s) && (j==0 ? s==0 : starts[j-1]<s) && s<=q,"bad start");
            for (int t=s;t<=q;++t) F+=2*q-3*t;
        }
        for (int m=lo;m<=hi;++m) {
            int startB=max(m+2,q*m/J+1), stopB=q*m-1;
            for (int j=1;j<J;++j) {
                startB=max(startB,(starts[j]-1)*m/j+1);
                stopB=min(stopB,((starts[j]+1)*m-1)/j);
            }
            int stop=(q+1)*m;
            vector<unsigned char> reachable(stop);
            vector<int> prefix(stop+1);
            auto add=[&](int g) {
                for (int x=g;x<stop;++x) reachable[x]|=reachable[x-g];
            };
            for (int b=startB;b<=stopB;++b) {
                int lowP=max(0,stop-J*b), highP=min(m-1,q*m-b-1);
                for (int j=1;j<J;++j) {
                    lowP=max(lowP,starts[j]*m-j*b);
                    highP=min(highP,(starts[j]+1)*m-j*b-1);
                }
                for (int d=1;d<=6 && d<m && d<b-m;++d) {
                    int last=min(highP,d*(2*q-3)-1-F);
                    if (last<lowP) continue;
                    int span=last-lowP+1;
                    depth[q].attempts+=span;
                    gap[d].attempts+=span;
                    fill(reachable.begin(),reachable.end(),0);
                    reachable[0]=1;
                    add(m);
                    if (reachable[m+d]) continue;
                    add(m+d);
                    if (reachable[b]) continue;
                    add(b);
                    prefix[0]=0;
                    for (int x=0;x<stop;++x) prefix[x+1]=prefix[x]+reachable[x];
                    for (int p=lowP;p<=last;++p) {
                        int c=q*m-p;
                        if (reachable[c-1]) continue;
                        int L=prefix[c], D=prefix[c+m]-prefix[c], E=3*L-q*D+p;
                        check(E>=0,"negative result");
                        ++depth[q].valid;
                        ++gap[d].valid;
                        depth[q].minimum=min(depth[q].minimum,E);
                        depth[q].maximum=max(depth[q].maximum,c);
                        Lsum+=L;
                        Dsum+=D;
                        Esum+=E;
                        cs.insert(c);
                    }
                }
            }
        }
    }

    string line,tag;
    getline(log,line);
    long long cells,budget,nranges,mcap,direct,valid,minE,maxC;
    long long all=0,good=0;
    for (int i=4;i<=198;++i) {
        check(bool(log>>q>>cells>>budget>>nranges>>mcap>>direct>>valid>>minE>>maxC)
              && q==i,"bad depth row");
        const auto& z=depth[i];
        check(z.attempts==direct && z.valid==valid && z.maximum==maxC
              && (z.valid? z.minimum:-1)==minE,"depth counts or extrema differ");
        all+=z.attempts;
        good+=z.valid;
    }
    check(bool(log>>tag>>cells>>budget>>nranges>>mcap>>direct>>valid>>minE>>maxC)
          && tag=="total" && nranges==seen && direct==all && valid==good,"bad totals");
    for (int d=1;d<=6;++d) {
        int index;
        check(bool(log>>tag>>index>>direct>>valid) && tag=="gap" && index==d &&
              gap[d].attempts==direct && gap[d].valid==valid,"gap counts differ");
    }
    long long countC,left,right,l,d,e;
    check(bool(log>>tag>>line>>countC>>left>>right) && tag=="direct" &&
          line=="conductors" && countC==int(cs.size()) && !cs.empty() &&
          left==*cs.begin() && right==*cs.rbegin(),"conductors differ");
    check(bool(log>>tag>>l>>d>>e) && tag=="sums" && l==Lsum && d==Dsum && e==Esum,
          "aggregate values differ");
    check(bool(log>>tag) && tag=="PASS","incomplete primary log");
    cout<<"ranges "<<seen<<" tested "<<all<<" eligible "<<good
        <<"\nsums "<<Lsum<<" "<<Dsum<<" "<<Esum<<"\nPASS\n";
}
