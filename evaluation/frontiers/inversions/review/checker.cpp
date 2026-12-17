#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
constexpr int M=15,J=30,N=M*J;
int p[N],s[N],m[N],H;
array<vector<int>,M> row;
struct Order {
    array<int,J> a;
    int cost,width;
};
struct State {
    array<int,N> r={},q={};
    array<vector<int>,M> domain;
};
vector<Order> perm[M];
int slots[M]={0,1,1,1,1,1,1,2,2,2,2,2,3,3,4};
int cap=27,special;
void gen(int z,int i,int inv,int b,array<int,J> a) {
    if(i==J){
        if(inv>b+1) return;
        Order o; o.cost=inv;o.width=b;
        for(int j=0;j<J;j++)o.a[j]=row[z][a[j]];
        perm[z].push_back(o);return;
    }
    // Insert the new, largest rank i, passing d lower ranks.
    for(int d=0;d<=i && d+inv<=5;d++){
        a[i-d]=i;gen(z,i+1,inv+d,b,a);
        if(d<i){a[i-d]=a[i-d-1];b=max(b,i-a[i-d]);}
    }
}
long long rounds=0,nodes=0;
void describe(State& st) {
    for(int z=0;z<M;z++){
        int c[6]={};for(int i:st.domain[z])c[perm[z][i].cost]++;
        fprintf(stderr,"M%2d ",z);for(int k:c)fprintf(stderr," %5d",k);fprintf(stderr,"\n");
    }
}
bool prop(State& st) {
    auto &r=st.r,&q=st.q;
    bool go=true;
    while(go){
        rounds++;go=false;
        for(int i=0;i<N;i++)if(i%M)r[i]=max(r[i],r[i-1]+p[i-1]);
        for(int i=N-1;i>=0;i--)if(i%M)q[i-1]=max(q[i-1],q[i]+p[i]);
        int floor[M],total=0;
        for(int z=0;z<M;z++) {
            auto& v=st.domain[z];int n=0;
            int bestR[N],bestQ[N],a[J],t;
            for(int x:row[z])bestR[x]=bestQ[x]=H;
            floor[z]=6;
            for(int i:v){
                auto& o=perm[z][i];t=0;
                int j=0;
                for(int x:o.a){
                    a[j++]=max(r[x],t);t=a[j-1]+p[x];if(t+q[x]>H)break;
                }
                if(j<J||t+q[o.a.back()]>H)continue;
                v[n++]=i;floor[z]=min(floor[z],o.cost);t=0;
                for(j=J-1;j>=0;j--){
                    int x=o.a[j];bestR[x]=min(bestR[x],a[j]);
                    t=max(t,q[x]);bestQ[x]=min(bestQ[x],t);t+=p[x];
                }
            }
            v.resize(n);if(!n)return false;
            total+=floor[z];
            for(int x:row[z]){
                if(bestR[x]>r[x]||bestQ[x]>q[x])go=true;
                r[x]=bestR[x];q[x]=bestQ[x];
            }
        }
        if(total>cap)return false;
        for(int z=0;z<M;z++){
            auto& v=st.domain[z];int n=0;
            for(int i:v)if(total-floor[z]+perm[z][i].cost<=cap)v[n++]=i;
            if(n<(int)v.size()){go=true;v.resize(n);}
        }
    }
    return true;
}
bool solve(State st,int depth=0) {
    nodes++;
    if(!prop(st))return false;

    int count[5]={1,6,5,2,1},best=6,pos=-1;
    bool has[M][5]={};
    for(int z:{9,4,1,6,3,10,0,7,8,11,2,14,12,13,5}){
        int n=0,k=-1;
        for(int i:st.domain[z]){
            int t=perm[z][i].cost-(z==special);
            if(!has[z][t]){has[z][t]=true;n++;k=t;}
        }
        if(n==1&&--count[k]<0)return false;
        if(n>1&&n<best)best=n,pos=z;
    }
    if(pos<0)return true; // propagation did not refute these slots
    for(int z=0;z<M;z++){
        auto& v=st.domain[z];
        int k=perm[z][v.front()].cost;
        if(all_of(v.begin(),v.end(),[&](int i){return perm[z][i].cost==k;}))continue;
        v.erase(remove_if(v.begin(),v.end(),[&](int i){return !count[perm[z][i].cost-(z==special)];}),v.end());
        if(v.empty())return false;
    }
    for(int k=0;k<5;k++)if(count[k]&&has[pos][k]){
        State u=st;auto& v=u.domain[pos];
        v.erase(remove_if(v.begin(),v.end(),[&](int i){return perm[pos][i].cost!=k+(pos==special);}),v.end());
        if(solve(u,depth+1))return true;
    }
    return false;
}
int main(int argc,char**argv){
    H=atoi(argv[1]);if(argc>2)cap=atoi(argv[2]);
    State st;
    for(int i=0;i<N;i++){
        if(scanf("%d%d%d",m+i,p+i,s+i)!=3)abort();
        row[m[i]].push_back(i);
    }
    for(int z=0;z<M;z++){
        sort(row[z].begin(),row[z].end(),[](int i,int j){return s[i]<s[j];});
        array<int,J> a{};
        gen(z,0,0,0,a);
        for(int i=0;i<(int)perm[z].size();i++)st.domain[z].push_back(i);
    }
    fprintf(stderr,"%zu orders on each machine\n",perm[0].size());
    if(argc>3){
        // Independent statistics and check of every generated rank permutation.
        int n[6]={};
        for(const auto& o:perm[0]){
            int cost=0,b=0;bool seen[J]={};
            for(int j=0;j<J;j++){
                auto rank=[&](int k){return int(find(row[0].begin(),row[0].end(),o.a[k])-row[0].begin());};
                int r=rank(j);assert(r<J&&!seen[r]);seen[r]=true;
                for(int k=0;k<j;k++)if(rank(k)>r){cost++;b=max(b,rank(k)-r);}
            }
            assert(cost==o.cost&&b==o.width);n[cost]++;
        }
        for(int x:n)printf(" %d",x);
        puts("");
        for(int d=0;d<=2;d++){
            State y;
            for(int z=0;z<M;z++)for(int i:st.domain[z])if(perm[z][i].width<=d)y.domain[z].push_back(i);
            for(int h:{1782,1783}){
                H=h;auto w=y;bool ok=prop(w);
                printf("b<=%d H=%d propagation %s\n",d,h,ok?"OPEN":"EXCLUDED");
                if(h==1783){
                    assert(ok);
                    for(int z=0;z<M;z++)assert(w.domain[z].front()==0);
                    for(int i=0;i<N;i++)assert(w.r[i]<=s[i]&&w.q[i]+p[i]+s[i]<=H);
                }
                if(!d&&h==1782)assert(!ok);
            }
        }
        return 0;
    }
    bool open=false;
    for(int extra=-1;extra<M;extra++){
        special=extra;
        State y;
        for(int z=0;z<M;z++)for(int i:st.domain[z]){
            const auto& o=perm[z][i];
            int t=o.cost-(z==extra); if(t>=0&&t<=4&&t<=o.width)y.domain[z].push_back(i);
        }
        open=solve(y);
        fprintf(stderr,"special=%d nodes=%lld\n",extra,nodes);
        if(open)break;
    }
    printf("H=%d cap=%d %s nodes=%lld rounds=%lld\n",H,cap,open?"OPEN":"EXCLUDED",nodes,rounds);
}
