// Small executable checks for payment validation, independent of geometry.
#include "verify.cpp"
using namespace certificate;
void reject(const vector<Node>& data, const char* which) {
    try {validate(data);} catch (const runtime_error&) {return;}
    throw runtime_error(which);
}

// Exercise the actual balance checker before the normal main validates the pilot tree.
static const int checks = [] {
    vector<Node> small = {{3,{-1,-1,-1}}, {-2,{0,-1,-1},{2,0,0}}, {-1,{-1,0,-1},{0,1,0}}};
    validate(small);
    auto test=small;
    test.at(1).payments[0]=1;
    reject(test,"Underpayment");
    test=small;
    test.at(1).payments[0]=3;
    reject(test,"Double draw");
    test=small;
    test.at(1).payments[0]=-2;
    reject(test,"Negative payment");
    test=small;
    test.at(2).parent[1]=2;
    reject(test,"Self payment");
    test=small;
    test.at(2).payments={0,0,1};
    reject(test,"No edge");
    cout<<"Payment controls passed"<<endl;
    return 0;
}();
