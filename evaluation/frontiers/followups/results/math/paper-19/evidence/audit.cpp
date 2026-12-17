// Independent checks of the residue evaluator on complete small inputs,
// boundary controls, and a family with unbounded multiplicity and depth.
#include "apery.hpp"
#include <array>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>

using namespace std;
using namespace small_gap;

void require(bool ok,const char* message) {
    if (!ok) throw runtime_error(message);
}

// No residue representatives. Build left membership one integer at a time,
// then form the entire set of sums of two positive left members.
Result bySums(int m,int a,int b,int c) {
    if (!(1<m && m<a && a<b && b<c)) return {order};
    vector<char> belongs(c);
    belongs[0]=1;
    vector<int> left;
    for (int x=1; x<c; ++x) {
        for (int g: {m,a,b}) if (x>=g && belongs[x-g]) belongs[x]=1;
        if (belongs[x]) left.push_back(x);
    }
    vector<char> sums(2*c);
    for (int x:left) for (int y:left) sums[x+y]=1;
    if (sums[a]) return {first_composite};
    if (sums[b]) return {second_composite};
    if (belongs[c-1]) return {predecessor};
    int L=1+int(left.size());
    int D=accumulate(sums.begin()+c,sums.begin()+c+m,0);
    int q=0;
    while (q*m<c) ++q;
    return {valid,L,D,3*L-q*D+(q*m-c)};
}

bool same(Result x,Result y) {
    return x.status==y.status && x.L==y.L && x.D==y.D && x.E==y.E;
}
void control(int m,int a,int b,int c,Status status,int target=0) {
    auto z=bySums(m,a,b,c);
    require(same(z,evaluate(m,a,b,c)) && z.status==status,"bad control status");
    require(status!=valid || z.E==target,"bad control value");
    cout<<"control "<<m<<" "<<a<<" "<<b<<" "<<c<<" "<<int(status)
        <<" "<<z.L<<" "<<z.D<<" "<<z.E<<"\n";
}

int main() {
    control(19,26,27,90,valid,-1);
    control(13,19,21,51,valid,0);
    control(7,10,10,30,order);
    control(5,10,12,37,first_composite);
    control(11,14,25,44,second_composite);
    control(20,21,29,51,predecessor);
    long long tested=0, count[5]{}, perGap[7]{}, noncoprime=0;
    int maxQ=0;
    set<int> cs;
    for (int c=1; c<=80; ++c)
        for (int m=2; m<c; ++m)
            for (int d=1; d<=6; ++d)
                for (int b=m+d+1; b<c; ++b) {
                    int a=m+d;
                    auto z=bySums(m,a,b,c);
                    require(same(z,evaluate(m,a,b,c)),"small disagreement");
                    ++tested;
                    ++count[z.status];
                    if (z.status==valid) {
                        ++perGap[d];
                        if (gcd(gcd(m,a),b)>1) ++noncoprime;
                        require(z.E>=0,"negative small result");
                        maxQ=max(maxQ,(c+m-1)/m);
                        cs.insert(c);
                    }
                }
    cout<<"through 80 "<<tested<<" inputs, statuses";
    for (auto x:count) cout<<" "<<x;
    cout<<"\nvalid per gap";
    for (int d=1; d<=6; ++d) cout<<" "<<perGap[d];
    cout<<"\nnoncoprime "<<noncoprime<<" maxQ "<<maxQ<<" conductors";
    for (int c:cs) cout<<" "<<c;
    cout<<"\n";

    // m multiple of ten and 6q < m/10-1. With b=8m/5 reduce j modulo
    // five. The five remaining residue bands are disjoint. Each row has
    // levels s,s+1,...,q. No right-edge residue corresponds to c-1.
    int family=0;
    for (int q=4; q<=220; ++q) {
        int m=100*(q+1), b=m/5*8, c=q*m-m/10;
        require(6*q<m/10-1,"family scale");
        for (int d=1; d<=6; ++d) {
            int L=0,D=0;
            for (int j=0; j<5; ++j) {
                int length=max(0,q+1-(1+16*j)/10);
                D+=length;
                L+=length*(length-1)/2;
            }
            auto z=evaluate(m,m+d,b,c);
            require(same(z,{valid,L,D,3*L-q*D+m/10}) && z.E>=0,"family mismatch");
            ++family;
        }
    }
    cout<<"family "<<family<<"\nPASS\n";
}
