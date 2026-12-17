void budget_tests(mt19937& gen, int max_cap) {
    // Build the test set independently, directly from the 309 clauses.
    vector<pair<int,int>> clauses;
    ifstream roots("roots.txt");
    int w, mask;
    while (roots>>w>>mask) clauses.push_back({max(0,w)+1,mask});
    require(clauses.size()==309, "Wrong clause list");
    constexpr int need[] = {0,14,8,3,1};
    vector<unsigned> choices[5];
    for (int k=1;k<=4;++k) for (unsigned s=0;s<=ALL;++s) {
        bool ok=true;
        for (auto [t,a]:clauses) if (t>=k && !(a&s)) ok=false;
        require(ok==proof::test[k].ok[s] && ok==(rev::exclusions.forced[k-1][s]>=0),
                "Different mask coverage");
        if (ok && __builtin_popcount(s)==need[k]) choices[k].push_back(s);
    }
    for (int k=1;k<=4;++k) cout<<"Minimum covers at "<<k<<": "<<choices[k].size()<<'\n';
    for (int i=0;i<10000;++i) {
        Profile width{};
        unsigned selected=ALL;
        for (int k=1;k<=4;++k) {
            auto& table=choices[k];
            int first=gen()%table.size();
            for (int z=0;;++z) {
                require(z<int(table.size()),"Cannot extend profile");
                unsigned candidate=table[(first+z)%table.size()];
                if ((candidate&selected)==candidate) { selected=candidate;break; }
            }
            for (int j=0;j<M;++j) if (selected&(1u<<j)) width[j]=k;
        }
        for (auto [t,a]:clauses) {
            bool met=false;
            for (int j=0;j<M;++j) if ((a&(1<<j)) && width[j]>=t) met=true;
            require(met,"Profile violates a clause");
        }
        Profile actual=width;
        int bound=26+gen()%(max_cap-3);
        for (int k=26;k<bound;++k) ++actual[gen()%M];
        Box b(bound-22,H);
        for (int j=0;j<M;++j) {
            b.lo[j]=gen()%(actual[j]+1);
            b.hi[j]=actual[j]+gen()%(b.hi[j]-actual[j]+1);
            b.width[j]=width[j]+gen()%(5-width[j]);
        }
        for (;;) {
            b.dirty=0;
            require(b.budget(bound),"Dropped admissible profile");
            for (int j=0;j<M;++j) {
                require(b.lo[j]<=actual[j] && actual[j]<=b.hi[j],"Unsupported tightening");
                auto a=b.lo,c=b.hi;
                a[j]=c[j]=actual[j];
                require(rev::exclusions.feasible(a,c,b.width,bound),"Reverse dropped admissible value");
            }
            if (!b.dirty) break;
        }
    }
}
