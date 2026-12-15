// Each table indexes the machines that can pay for a particular width.
// A singleton intersection with an earlier certificate forces that choice.
struct Premises {
    static constexpr int S = 1<<A;
    int forced[4][S]{};
    int count[4][S]{};

    void load() {
        ifstream input("roots.txt");
        vector<pair<int,int>> roots;
        int w,m;
        while (input>>w>>m) {
            check(-1<=w && w<=3 && m>0 && m<S,"Unexpected width or mask");
            roots.emplace_back(w<0?0:w,m);
        }
        check(input.eof() && roots.size()==309,"Wrong number of earlier exclusions");
        for (int i=0;i<4;++i) {
            for (int conf=0;conf<S;++conf) {
                for (const auto& row:roots) if (row.first>=i) {
                    int only=row.second&conf;
                    if (!only) { forced[i][conf]=-1; break; }
                    if (!(only&(only-1))) forced[i][conf]|=only;
                }
                count[i][conf]=forced[i][conf]<0 ? A+1 : __builtin_popcount(conf);
            }
            // Subset transform of the whole array rather than a recursive cover test.
            for (int bit=1;bit<S;bit*=2)
                for (int conf=0;conf<S;++conf)
                    count[i][conf]=min(count[i][conf],count[i][conf|bit]);
        }
        check(count[0][0]==14 && count[1][0]==8 && count[2][0]==3 && count[3][0]==1,
              "Incorrect exclusion family");
    }

    bool feasible(const Counts& lo,const Counts& hi,const Counts& span,int bound) const {
        int allowed[4]{}, taken[4]{};
        for (int j=0;j<A;++j) {
            bound-=max(0,lo[j]-4);
            for (int i=0; i<min({4,hi[j],span[j]}); ++i) allowed[i]|=1<<j;
            for (int i=0; i<min(4,lo[j]); ++i) taken[i]|=1<<j;
        }
        for (int i=0;i<4;++i) {
            int fixed=forced[i][allowed[i]];
            if (fixed<0) return false;
            int paid=taken[i]&allowed[i];
            // Machines outside the allowed set can still consume inversions.
            bound-=__builtin_popcount(taken[i]^paid)+count[i][paid|fixed];
        }
        return bound>=0;
    }
};
Premises exclusions;
