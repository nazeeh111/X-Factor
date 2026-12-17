// Consequences of individual machine sets excluded at makespan 1782.
// This file is included within namespace proof after defining M, ALL and Profile.
struct Hit {
    bool ok[ALL+1]{};
    unsigned essential[ALL+1]{};
    unsigned char minimum[ALL+1]{};
    int cost(unsigned lower, unsigned possible) const {
        return __builtin_popcount(lower & ~possible) + minimum[lower & possible];
    }
    void init(const vector<unsigned>& tests) {
        // minimum[S] is the smallest cardinality of any hitting superset.
        for (int i=ALL; i>=0; --i) {
            unsigned s=i;
            ok[s]=all_of(tests.begin(),tests.end(),[&](unsigned x){return (s&x)!=0;});
            if (ok[s]) minimum[s]=__builtin_popcount(s);
            else {
                minimum[s]=M+1;
                for (unsigned u=ALL^s;u;u&=u-1)
                    minimum[s]=min(minimum[s],minimum[s | (u & -u)]);
            }
        }
        for (unsigned s=0;s<=ALL;++s) if (ok[s]) {
            for (unsigned u=s;u;u&=u-1)
                if (!ok[s ^ (u & -u)]) essential[s] |= u & -u;
        }
    }
};
Hit test[5];
void prior() {
    ifstream f("roots.txt");
    array<vector<unsigned>,5> tests;
    for (int i=0;i<309;++i) {
        int width=9;
        unsigned mask=0;
        require(bool(f>>width>>mask) && width>=-1 && width<=3 && mask>0 && mask<=ALL,
                "Invalid root");
        for (int k=1;k<=1+max(0,width);++k) tests[k].push_back(mask);
    }
    string junk;
    require(!(f>>junk),"Extra roots");
    int expected[]={0,14,8,3,1};
    for (int k=1;k<=4;++k) {
        test[k].init(tests[k]);
        require(test[k].minimum[0]==expected[k],"Wrong movement minimum");
    }
}
