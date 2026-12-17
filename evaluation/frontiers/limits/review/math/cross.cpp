// Independent C++17 check. Read the seed as space-separated integers on stdin.
// This version stores point indices in lists and backtracks a Boolean array.
#include <algorithm>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using Rows = vector<vector<int>>;
int mod(int x, int p) { return (x % p + p) % p; }
void require(bool ok) { if (!ok) throw runtime_error("inconsistent input or control"); }
struct Check {
    vector<int> seed, points;
    vector<Rows> choices;
    vector<char> alive;
    long long calls = 0;
    int starts = 0, k, budget, span, low, high;
    Check(const vector<int>& a, int b, int d) :
        seed(a), points(a), k(a.size()), budget(b), span(d),
        low(a[k-1-b]-d), high(a[b]) {
        vector<int> primes;
        vector<pair<int,int>> fixed;
        for (int p=2; p<=k; ++p) {
            if (any_of(primes.begin(), primes.end(), [p](int q){return p%q==0;})) continue;
            primes.push_back(p);
            vector<int> count(p);
            for (int x : a) ++count[x%p];
            require(find(count.begin(), count.end(), 0) != count.end());
            // More than b seed points in a residue preclude emptying it.
            if (count_if(count.begin(), count.end(), [b](int n){return n<=b;})==1)
                fixed.emplace_back(p, find(count.begin(), count.end(), 0)-count.begin());
        }
        for (int x=low; x<=high+span; ++x) {
            if (binary_search(seed.begin(), seed.end(), x)) continue;
            if (none_of(fixed.begin(), fixed.end(), [x](auto f){return mod(x, f.first)==f.second;}))
                points.push_back(x);
        }
        for (int p : primes) {
            Rows rows(p);
            for (int i=0; i<(int)points.size(); ++i) rows[mod(points[i],p)].push_back(i);
            if (any_of(rows.begin(), rows.end(), [](const auto& v){return v.empty();})) continue;
            rows.erase(remove_if(rows.begin(), rows.end(), [&](const auto& v){
                return count_if(v.begin(), v.end(), [&](int i){return i<k;})>budget;
            }), rows.end());
            choices.push_back(rows);
        }
        alive.resize(points.size());
    }
    bool visit(int start, int excess, int room) {
        ++calls;
        if ((calls&4095)==0 && clock()>12*CLOCKS_PER_SEC)
            throw runtime_error("incomplete at CPU limit");
        for (int j=start; j<(int)choices.size(); ++j) {
            const auto& rows=choices[j];
            if (any_of(rows.begin(), rows.end(), [&](const auto& row){
                return none_of(row.begin(), row.end(), [&](int i){return alive[i];});
            })) continue;
            for (const auto& row : rows) {
                int count=0, old=0;
                for (int i : row) if (alive[i]) {
                    ++count;
                    old+=(i<k);
                    if (old>room || count>excess) break;
                }
                if (old>room || count>excess) continue;
                vector<int> removed;
                for (int i : row) if (alive[i]) { alive[i]=0; removed.push_back(i); }
                if (visit(j+1, excess-count, room-old)) return true;
                for (int i : removed) alive[i]=1;
            }
            return false;
        }
        return true;
    }
    bool run() {
        for (int x : points) if (low<=x && x<=high) {
            ++starts;
            int excess=-k, room=budget-k;
            for (int i=0; i<(int)points.size(); ++i) {
                alive[i]=(x<=points[i] && points[i]<=x+span);
                excess+=alive[i];
                if (i<k) room+=alive[i];
            }
            if (excess>=0 && room>=0 && visit(0,excess,room)) return true;
        }
        return false;
    }
};
int main(int argc,char** argv) {
    vector<int> a;
    for (int x; cin>>x;) a.push_back(x);
    require(cin.eof() && a.size()==343 && a.front()==0 && a.back()==2340);
    require(is_sorted(a.begin(),a.end()) && adjacent_find(a.begin(),a.end())==a.end());
    require(Check(a,0,2340).run());
    require(!Check(a,0,2338).run());
    cout<<"Zero-edit controls passed"<<endl;
    for (int j=1; j<argc; ++j) {
        int b=stoi(argv[j]);
        require(b>=0 && b<=20);
        Check test(a,b,2338);
        bool found=test.run();
        cout<<"b "<<b<<" starts "<<test.starts<<" calls "<<test.calls<<" ";
        cout<<(found?"feasible":"excluded")<<" cumulative cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if (found) return 2;
    }
}
