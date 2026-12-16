// Standalone integer verifier. No submissions are read.
// Process the halved record in original order or a separately aligned row union.
// Every mask bit in a Row is a residue of an allowed omitted class.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <set>
#include <ctime>
using namespace std;
using U = uint64_t;
constexpr int N=1170;
constexpr int MAX=338;
constexpr int GROUPS=64;
constexpr int WORDS=6;
vector<int> primes, rec;
bool old[N], locksite[N], on[N];
int residue(int x,int p){return (x%p+p)%p;}
struct Row {
    int prime;
    int size[MAX], hit[MAX];
    vector<int> members[MAX];
    U by[64][WORDS], nonempty;
    int freq[64],words;
    int at[N];
    void add(int r, int n) {
        assert(0<=n && n<64);
        by[n][r/64]|=U(1)<<(r%64);
        nonempty|=U(1)<<n;
        ++freq[n];
    }
    void move(int x,int delta){
        int r=at[x];
        if(r<0)return;
        int prev=size[r];
        by[prev][r/64]^=U(1)<<(r%64);
        if(!--freq[prev])nonempty^=U(1)<<prev;
        hit[r]+=old[x]*delta;
        add(r,size[r]+=delta);
    }
    void init(int p,int d){
        prime=p;words=(p+63)/64;
        nonempty=0;
        for(auto& a:by)fill(begin(a),end(a),0);
        fill(begin(freq),end(freq),0);
        for(int r=0;r<p;++r){
            members[r].clear();
            int m=0,b=0;
            bool allowed=true;
            for(int v=r;v<=d;v+=p)if(on[v]){
                members[r].push_back(v);
                ++m;b+=old[v];allowed &= !locksite[v];
            }
            for(auto v:members[r])at[v]=allowed?r:-1;
            size[r]=m;hit[r]=b;
            if(allowed)add(r,m);
        }
        assert(nonempty);
    }
};
Row rows[GROUPS];
unsigned long long visited;
int roots;
int bit(U mask){return __builtin_ctzll(mask);}
void alter(int x,U rest,int dir){
    on[x]=(dir>0);
    for(U b=rest;b;b&=b-1)rows[bit(b)].move(x,dir);
}
void visit(U todo,int room,int spare){
    ++visited;
    if((visited&1048575)==0 && clock()/double(CLOCKS_PER_SEC)>240) {
        cerr<<"CPU guard"<<endl;exit(4);
    }
    // A zero-cost choice makes the whole constraint redundant.
    int minima[64],k=0;
    for(U b=todo;b;b&=b-1){
        int i=bit(b);
        int m=bit(rows[i].nonempty);
        if(!m)todo^=U(1)<<i;
        else {
            if(m>spare)return;
            minima[k++]=m;
        }
    }
    if(!todo){cerr<<"unresolved leaf"<<endl;exit(3);}
    int pick=bit(todo);
    Row &g=rows[pick];
    todo^=U(1)<<pick;
    // Sum the largest outstanding mandatory sizes, discounting one
    // intersection per pair when the moduli product exceeds the diameter.
    if(g.prime>=37){
        sort(minima+1,minima+k,greater<int>());
        for(int i=1;i<k && minima[i]>i;++i)spare-=minima[i]-i;
        // 'spare' is now only an upper bound on the current expense.
    }
    int cap=spare;
    if(cap<minima[0])return;
    int later=0;
    if(g.prime>=37)for(int i=1;i<k && minima[i]>i;++i)later+=minima[i]-i;
    for(U mask=g.nonempty;mask;mask&=mask-1){
        int n=bit(mask);if(n>cap)break;
        for(int w=0;w<g.words;++w)for(U choices=g.by[n][w];choices;choices&=choices-1){
            int r=w*64+bit(choices);
            if(g.hit[r]>room)continue;
            int removed[64],len=0;
            for(int x:g.members[r])if(on[x]){
                removed[len++]=x;
                alter(x,todo,-1);
            }
            assert(len==n);
            visit(todo,room-g.hit[r],cap+later-n);
            while(len)alter(removed[--len],todo,1);
        }
    }
}
void root(int l,int d,int f,int g,int need, const vector<pair<int,int>>& fixed) {
    int spare=-343,room=-need;
    for(int i=0;i<=d;++i){
        locksite[i]=(i==0)||(f>=0 && i==d)||(f>0 && (i==f||i==d-g));
        on[i]=locksite[i] || f<=0 || (i>f && i<d-g);
        old[i]=binary_search(rec.begin(),rec.end(),l+i);
        for(auto [p,r]:fixed)if(residue(l+i,p)==r)on[i]=false;
        if(locksite[i]&&!on[i])return;
        spare+=on[i];room+=on[i]&&old[i];
    }
    if(spare<0||room<0)return;
    // Apply unit constraints to a fixed point in reverse prime order.
    vector<int> pending;
    bool repeat;
    do {
        repeat=false;pending.clear();
        for(auto it=primes.rbegin();it!=primes.rend();++it){
            int p=*it;
            int n=0,only=-1;
            bool skip=false;
            for(int r=0;r<p;++r){
                int cost=0,b=0;
                bool ban=false;
                for(int i=r;i<=d;i+=p)if(on[i]){cost++;b+=old[i];ban|=locksite[i];}
                if(!cost){skip=true;break;}
                if(!ban && cost<=spare && b<=room){n++;only=r;}
            }
            if(skip)continue;
            if(!n)return;
            if(n==1){
                for(int i=only;i<=d;i+=p)if(on[i]){on[i]=false;--spare;room-=old[i];}
                repeat=true;
            }else pending.push_back(p);
        }
    }while(repeat);
    reverse(pending.begin(),pending.end());
    assert(pending.size()<GROUPS);
    for(size_t i=0;i<pending.size();i++)rows[i].init(pending[i],d);
    ++roots;
    visit((U(1)<<pending.size())-1,room,spare);
}
int main(int argc,char** argv){
    assert(argc==3);
    int loss=atoi(argv[1]),mode=atoi(argv[2]);
    for(int x;cin>>x;){assert(x%2==0);rec.push_back(x/2);}
    assert(rec.size()>=342 && rec.size()<=344 && is_sorted(rec.begin(),rec.end()));
    int need=int(rec.size())-loss;
    vector<pair<int,int>> fixed;
    for(int p=3;p<=343;p+=2){
        bool prime=true;
        for(int i=3;i*i<=p;i+=2)if(p%i==0)prime=false;
        if(!prime)continue;
        primes.push_back(p);
        vector<int> count(p);
        for(int i:rec)++count[i%p];
        int ways=0,choice=-1;
        for(int i=0;i<p;i++)if(count[i]<=loss){++ways;choice=i;}
        if(ways==1)fixed.emplace_back(p,choice);
    }
    // The lower index of an actual match is <= loss, the upper >= need-1.
    for(int l=rec[need-1]-1169;l<=rec[loss];++l){
        if(!mode) root(l,1169,-1,-1,need,fixed);
        else for(int d=1167;d<=1169;++d){
            if(mode==1)root(l,d,0,0,need,fixed);
            else for(int f=1;f<=d-1165;++f)for(int g=1;g<=d-1165;++g)root(l,d,f,g,need,fixed);
        }
    }
    cout<<"independent mode "<<mode<<" required overlap "<<need<<" roots "<<roots<<" calls "<<visited
        <<" CPU "<<clock()/double(CLOCKS_PER_SEC)<<" passed"<<endl;
}
