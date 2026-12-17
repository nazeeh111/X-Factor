// Test initial sieves whose common forbidden point is a small dyadic rational.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using u64=unsigned long long;
constexpr int K=343, W=1169;
constexpr int H=70;
using Minima=array<unsigned char,H>;
int N,B;
double seconds;
u64 placements=0, roots=0, calls=0;
vector<unsigned char> rough;
vector<int> large;
bool prime(int p){
    for(int i=2;i*i<=p;i++)if(p%i==0)return false;
    return p>1;
}
struct Row {
    bool banned;
    int n;
    int x[32];
    int cost;
};
struct Level {
    int p;
    Row row[K];
};
Level L[H];
int depth;
bool active[W+1];
unsigned short cls[W+1][H];
int saved_s,saved_a;
void tick(){
    if(double(clock())/CLOCKS_PER_SEC>seconds) {
        cerr<<"cutoff at "<<saved_s<<" step "<<saved_a<<" roots "<<roots<<" calls "<<calls<<"\n";
        exit(2);
    }
}
void search(int slack, Minima mincost) {
    if((++calls&1048575)==0)tick();
    int pick=-1,cost=0;
    int freq[33]={};
    for(int i=0;i<depth;++i) if(mincost[i]) {
        ++freq[mincost[i]];
        if(mincost[i]>cost){cost=mincost[i];pick=i;}
    }
    if(pick<0) {
        cout<<"SURVIVORS\n";
        for(int x=0;x<=W;x++) if(active[x])cout<<2*x<<" ";
        cout<<"\n";
        exit(1);
    }
    // Distinct chosen rows for distinct large primes meet in at most one point.
    int g=0,lb=0;
    for(int j=cost;j>g;--j)while(freq[j]&&j>g) {
        lb+=j-g++;
        freq[j]--;
    }
    if(lb>slack)return;
    Level &P=L[pick];
    for(int r=0;r<P.p;++r){
        Row &R=P.row[r];
        if(R.banned||R.cost>slack)continue;
        int log[32],n=0,before=R.cost;
        Minima m=mincost;
        for(int h=0;h<R.n;h++){
            int x=R.x[h];
            if(!active[x])continue;
            active[x]=false;
            log[n++]=x;
            for(int j=0;j<depth;j++) {
                Row &Q=L[j].row[cls[x][j]];
                --Q.cost;
                if(!Q.banned&&Q.cost<m[j])m[j]=Q.cost;
            }
        }
        assert(n==before&&R.cost==0&&m[pick]==0);
        search(slack-n,m);
        for(int h=0;h<n;h++){
            int x=log[h];
            active[x]=true;
            for(int j=0;j<depth;j++)++L[j].row[cls[x][j]].cost;
        }
    }
}

bool ok(int z){return rough[abs(z)]!=0;}

void solve(int a,int s,int d,int u,int v){
    saved_s=s; saved_a=a;
    fill(active,active+W+1,false);
    vector<int> xs={0,d};
    for(int x=u;x<=v;x++)if(ok(s+a*x))xs.push_back(x);
    if(xs.size()<K)return;
    for(int x:xs)active[x]=true;
    ++roots;
    depth=0;
    Minima m{};
    for(int p:large) {
        Level &P=L[depth];
        P.p=p;
        for(int r=0;r<p;r++){
            auto &t=P.row[r];
            t.banned=false;t.cost=t.n=0;
        }
        for(int x:xs) {
            int r=x%p;
            cls[x][depth]=r;
            auto &t=P.row[r];
            assert(t.n<32);
            t.x[t.n++]=x;
            ++t.cost;
        }
        for(int x:{0,u,v,d})P.row[x%p].banned=true;
        int best=32;
        for(int r=0;r<p;r++)if(!P.row[r].banned)best=min(best,P.row[r].cost);
        if(best>0)m[depth++]=best;
    }
    search(int(xs.size())-K,m);
}

int main(int argc,char**argv){
    if(argc!=4)return 3;
    B=atoi(argv[1]);N=atoi(argv[2]);seconds=atof(argv[3]);
    assert(41<=B&&B<=79&&N>=2000&&N<=100000000&&seconds>0);
    rough.assign(N+1,1);
    for(int p=3;p<=K;p++)if(prime(p)){
        if(p<=B)for(int x=0;x<=N;x+=p)rough[x]=0;
        else large.push_back(p);
    }
    assert(large.size()<H);
    for(int a=1;1167*a<=2*N;a*=2){
        const int start=max(-N,-(W*a)/2), last=N-1167*a;
        for(int r=0;r<a&&start+r<=last;r++){
            int s=start+r;
            if(a!=1&&s%2==0)continue;
            int n=0;
            for(int x=0;x<1167;x++)n+=ok(s+a*x);
            for(;s<=last;s+=a){
                n+=ok(s+1167*a);
                if(n>=K-2&&ok(s)) {
                    int count=n;
                    for(int d=1167;d<=W&&s+a*d<=N;d++){
                        int t=s+a*d;
                        if(d>1167)count+=ok(t);
                        if(count<K||s+t<0||!ok(t))continue;
                        ++placements;
                        for(int u=1;u<=d-1165;u++)if(ok(s+a*u))
                            for(int v=1165;v<d;v++)if(ok(s+a*v))solve(a,s,d,u,v);
                    }
                }
                n-=ok(s);
            }
        }
        tick();
    }
    cout<<"bound "<<B<<" radius "<<N<<" placements "<<placements<<" roots "<<roots<<" calls "<<calls<<" complete\n";
}
