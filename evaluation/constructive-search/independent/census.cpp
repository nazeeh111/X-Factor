#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using std::array;
using ll = std::int64_t;
using S = array<ll,3>;
using M = array<array<int,6>,6>;
using Both = array<M,2>;
using Triple = array<int,3>;
struct Row { int id; S s{}; Both m{}; };
struct Group {
    array<Row,20> rows;
    // bound[pos][count] is a coordinate-wise maximum over (count)-subsets
    // drawn from the suffix starting at pos.
    array<array<S,5>,21> bound{};
    std::vector<Both> m;
    std::vector<int> mask_index = std::vector<int>(1 << 20, -1);
};
array<Group,4> groups;
array<S,5> later{};
array<int,16> path;
S cutoff;
ll target, leaves=0, winners=0, exact=0;
array<Triple,20> triples, complements;
array<int,20> signs;

ll subdet(const M& m, const Triple& r, const Triple& c) {
    ll a=m[r[0]][c[0]], b=m[r[0]][c[1]], d=m[r[0]][c[2]];
    ll e=m[r[1]][c[0]], f=m[r[1]][c[1]], g=m[r[1]][c[2]];
    ll h=m[r[2]][c[0]], i=m[r[2]][c[1]], j=m[r[2]][c[2]];
    return a*(f*j-g*i)+b*(g*h-e*j)+d*(e*i-f*h);
}

ll full_det(const M& m) {
    // Laplace expansion along the first three rows.
    const Triple top{0,1,2}, bottom{3,4,5};
    ll value=0;
    for(int i=0;i<20;i++)
        value += signs[i]*subdet(m,top,triples[i])*subdet(m,bottom,complements[i]);
    return value;
}

bool possible(const M& m) {
    // Use a different sequence of partitions from the sealed executable.
    for (int j : {0,4,6,2,8,1,7,3,5,9}) {
        const auto& a=triples[j];
        const auto& b=complements[j];
        if(subdet(m,a,a)*subdet(m,b,b)<target) return false;
    }
    return true;
}

Both add_both(const Both& a, const Both& b) {
    Both x;
    for(int t=0;t<2;t++) for(int i=0;i<6;i++) for(int j=0;j<6;j++)
        x[t][i][j]=a[t][i][j]+b[t][i][j];
    return x;
}

void count(int g,int pos,int need,int mask,const S& acc,const Both& prefix) {
    if(need==0) {
        const Group& group=groups[g];
        int option=group.mask_index[mask];
        assert(option>=0);
        if(g==3) {
            ++leaves;
            const Both all=add_both(prefix,group.m[option]);
            if(!possible(all[0]) || !possible(all[1])) return;
            ++exact;
            ll d0=full_det(all[0]), d1=full_det(all[1]);
            if(d0>=target && d1>=target) {
                ++winners;
                auto p=path;
                std::sort(p.begin(),p.end());
                std::cout << "winner";
                for(int id:p) std::cout << ' ' << id;
                std::cout << " dets " << d0 << ' ' << d1 << '\n';
            }
        } else {
            Both next=add_both(prefix,group.m[option]);
            count(g+1,0,4,0,acc,next);
        }
        return;
    }
    const Group& group=groups[g];
    for(int i=pos;i<=20-need;i++) {
        const Row& r=group.rows[i];
        bool ok=true;
        // Each available suffix shrinks independently of row order.
        for(int j=0;j<3;j++) {
            if(acc[j]+group.bound[i][need][j]+later[g+1][j]<cutoff[j]) return;
        }
        S chosen;
        for(int j=0;j<3;j++) {
            chosen[j]=acc[j]+r.s[j];
            if(chosen[j]+group.bound[i+1][need-1][j]+later[g+1][j]<cutoff[j]) ok=false;
        }
        if(ok) {
            path[4*g+4-need]=r.id;
            count(g,i+1,need-1,mask|(1<<i),chosen,prefix);
        }
    }
}

int main() {
    assert(std::cin >> target >> cutoff[0] >> cutoff[1] >> cutoff[2]);
    array<Row,80> catalog;
    for (int k=0;k<80;k++) {
        Row& r=catalog[k];
        r.id=k;
        for(ll& v:r.s) std::cin >> v;
        for(M& m:r.m) {
            array<int,6> v;
            for(int& x:v) std::cin >> x;
            for(int i=0;i<6;i++) for(int j=0;j<6;j++) m[i][j]=v[i]*v[j];
        }
    }
    int k=0;
    for(int a=0;a<6;a++) for(int b=a+1;b<6;b++) for(int c=b+1;c<6;c++) {
        triples[k]={a,b,c};
        int n=0;
        for(int j=0;j<6;j++) if(j!=a && j!=b && j!=c) complements[k][n++]=j;
        signs[k]=((a+b+c+3)%2 ? -1 : 1);
        ++k;
    }
    const array<int,4> order{3,1,0,2};
    for(int g=0;g<4;g++) {
        Group& group=groups[g];
        std::copy_n(catalog.begin()+20*order[g],20,group.rows.begin());
        std::sort(group.rows.begin(),group.rows.end(),[](const Row& a,const Row& b){return a.s[2]>b.s[2];});
        // Walk bit patterns directly, avoiding any dependence on generated 4-subset lists.
        for(unsigned mask=0;mask<(1u<<20);mask++) if(__builtin_popcount(mask)==4) {
            Both m{};
            unsigned bits=mask;
            while(bits) {
                int pos=__builtin_ctz(bits);
                m=add_both(m,group.rows[pos].m);
                bits&=bits-1;
            }
            group.mask_index[mask]=int(group.m.size());
            group.m.push_back(m);
        }
        assert(group.m.size()==4845);
        for(int pos=19;pos>=0;pos--) for(int n=1;n<=std::min(4,20-pos);n++)
            for(int j=0;j<3;j++) {
                ll take=group.rows[pos].s[j]+group.bound[pos+1][n-1][j];
                group.bound[pos][n][j]=(n==20-pos ? take : std::max(take,group.bound[pos+1][n][j]));
            }
    }
    for(int g=3;g>=0;g--) for(int j=0;j<3;j++) later[g][j]=later[g+1][j]+groups[g].bound[0][4][j];
    count(0,0,4,0,S{},Both{});
    std::cout << "trace_survivors " << leaves << " passed_all_fischer " << exact << " winners " << winners << '\n';
}
