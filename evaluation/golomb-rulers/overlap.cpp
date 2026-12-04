// Independent overlap decision by precomputing forbidden retained subsets for each outside point.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>

using Mask = std::uint32_t;
struct Point {
    int x;
    std::vector<std::vector<Mask>> conflicts;
};
std::vector<int> ref, additions, witness;
std::vector<Point> points;
unsigned n, order, keep, need;
int cap;
std::uint64_t leaves, nodes, eliminated;
std::uint64_t choose(unsigned a, unsigned b) {
    if (b>a) return 0;
    std::uint64_t v=1;
    for(unsigned i=1;i<=b;i++) v=v*(a+1-i)/i;
    return v;
}
bool make(std::vector<int>& retained, const std::vector<unsigned>& pool, unsigned i, std::set<int> ds) {
    if(additions.size()==need) {
        witness=retained;
        witness.insert(witness.end(),additions.begin(),additions.end());
        return true;
    }
    for(;i+need-additions.size()<=pool.size();i++) {
        int x=points[pool[i]].x;
        auto next=ds;
        bool ok=true;
        for(int y:retained) {int d=std::abs(x-y); if(d>cap||!next.insert(d).second) {ok=false;break;}}
        if(!ok) continue;
        for(int y:additions) {int d=std::abs(x-y); if(d>cap||!next.insert(d).second) {ok=false;break;}}
        if(!ok) continue;
        additions.push_back(x);
        if(make(retained,pool,i+1,next)) return true;
        additions.pop_back();
    }
    return false;
}
bool visit(unsigned start, unsigned left, Mask fixed, int first, const std::vector<unsigned>& pool) {
    nodes++;
    if(pool.size()<need) {eliminated+=choose(n-start,left);return false;}
    if(!left) {
        leaves++;
        std::vector<int> retained;
        for(unsigned i=0;i<n;i++) if(fixed&(1u<<i)) retained.push_back(ref[i]);
        std::set<int> ds;
        for(int x:retained) for(int y:retained) if(x>y) ds.insert(x-y);
        return make(retained,pool,0,ds);
    }
    for(unsigned j=start;j+left<=n;j++) {
        int lo=(fixed?first:ref[j]);
        if(ref[j]-lo>cap) {eliminated+=choose(n-j-1,left-1);continue;}
        Mask next=fixed|(1u<<j);
        std::vector<unsigned> still;
        for(unsigned p:pool) {
            bool valid=true;
            for(Mask m:points[p].conflicts[j]) if((m&next)==m) {valid=false;break;}
            if(valid) still.push_back(p);
        }
        if(visit(j+1,left-1,next,lo,still))return true;
    }
    return false;
}
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    cap=std::stoi(argv[1]);order=std::stoi(argv[2]);unsigned kmax=std::stoi(argv[3]);
    int x;while(std::cin>>x)ref.push_back(x);
    n=ref.size();
    if(n<2||n>30||kmax>=n||order<n||!std::is_sorted(ref.begin(),ref.end()))return 2;
    std::set<int> initial;
    for(unsigned j=0;j<n;j++)for(unsigned i=0;i<j;i++)
       if(ref[j]==ref[i]||!initial.insert(ref[j]-ref[i]).second)return 2;
    for(x=ref.front()-cap;x<=ref.back()+cap;x++) {
        if(std::binary_search(ref.begin(),ref.end(),x))continue;
        Point p{x,std::vector<std::vector<Mask>>(n)};
        for(unsigned i=0;i<n;i++) {
            int d=std::abs(x-ref[i]);
            if(d>cap)p.conflicts[i].push_back(1u<<i);
            for(unsigned j=0;j<i;j++)
                if(d==std::abs(x-ref[j]))p.conflicts[i].push_back((1u<<i)|(1u<<j));
            for(unsigned b=0;b<n;b++)for(unsigned a=0;a<b;a++)
                if(d==ref[b]-ref[a])p.conflicts[std::max(i,b)].push_back((1u<<i)|(1u<<a)|(1u<<b));
        }
        points.push_back(p);
    }
    std::vector<unsigned> pool;for(unsigned i=0;i<points.size();i++)pool.push_back(i);
    for(unsigned k=0;k<=kmax;k++) {
        keep=n-k;need=order-keep;nodes=leaves=eliminated=0;
        bool found=visit(0,keep,0,0,pool);
        if(found) {
            std::sort(witness.begin(), witness.end());
            std::cout<<"FOUND "<<k;for(int y:witness)std::cout<<" "<<y;std::cout<<std::endl;
            return 0;
        }
        if(eliminated+leaves!=choose(n,keep))return 3;
        std::cout<<"excluded "<<k<<" subsets "<<(eliminated+leaves)<<" full-leaves "<<leaves<<" nodes "<<nodes<<std::endl;
    }
}
