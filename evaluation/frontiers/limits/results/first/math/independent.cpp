// Independent verifier. Every offset is in half units. No submitted source is included.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
#include <ctime>
using namespace std;
using V=vector<int>;
constexpr int W=1171;
constexpr int K=343;
V primes;
long long calls;
int roots;
struct Bin {
    V positions;
    int marked=0, size=0;
    bool required=false;
};
struct Layer {
    int p,empty;
    vector<Bin> bins;
    V options;
} layers[70];
int count_layers;
bool present[W], marked[W], required[W];
Bin* lookup[W][70];
int undo[W], top;
void flip(int x,int j,int delta){
    present[x]=delta==1;
    for(int i=j+1;i<count_layers;++i){
        Bin& b=*lookup[x][i];
        if(!b.size) --layers[i].empty;
        b.marked+=delta*marked[x];
        b.size+=delta;
        if(!b.size) ++layers[i].empty;
    }
}
// A branch is an omission of a nonempty class. Never enumerate subsets
// of survivors. Empty residue choices are inherited by every subset.
bool explore(int j,int free_total,int free_marked){
    ++calls;
    while(j<count_layers && layers[j].empty) ++j;
    if(j==count_layers) return true;
    if(!free_total) return false;
    auto &row=layers[j];
    for(int r:row.options){
        auto &c=row.bins[r];
        if(c.marked>free_marked || c.size>free_total) continue;
        int saved=top;
        for(int x:c.positions) if(present[x]){
            undo[top++]=x;
            flip(x,j,-1);
        }
        assert(top-saved==c.size);
        bool answer=explore(j+1,free_total-c.size,free_marked-c.marked);
        while(top>saved) flip(undo[--top],j,1);
        if(answer) return true;
    }
    return false;
}
// At each root force singleton choices repeatedly. Costs can only get
// harder to pay. Both available amounts drop by the losses already made.
bool decide(int D,int want,int cutoff){
    int retained=0,n=0;
    for(int x=0;x<=D;++x){
        if(required[x]&&!present[x]) return false;
        if(present[x]) {retained+=marked[x]; ++n;}
    }
    if(n<K || retained<want) return false;
    bool change=true;
    while(change){
        change=false;
        for(int p:primes){
            if(p>cutoff) break;
            int cost[344]={},all[344]={};
            bool protected_class[344]={};
            for(int x=0;x<=D;++x) if(present[x]){
                int r=x%p;
                ++all[r]; cost[r]+=marked[x];
                protected_class[r]|=required[x];
            }
            if(find(all,all+p,0)!=all+p) continue;
            int holes=0,chosen=0;
            for(int r=0;r<p;++r)
                if(!protected_class[r]&&all[r]<=n-K&&cost[r]<=retained-want){
                    ++holes; chosen=r;
                }
            if(!holes) return false;
            if(holes==1) {
                for(int x=chosen;x<=D;x+=p) present[x]=false;
                retained-=cost[chosen]; n-=all[chosen]; change=true;
            }
        }
    }
    count_layers=0;
    for(int p:primes){
        if(p>cutoff) break;
        auto &layer=layers[count_layers];
        layer.bins.assign(p,Bin());
        layer.options.clear();
        layer.empty=0; layer.p=p;
        for(int x=0;x<=D;++x) if(present[x]){
            Bin &c=layer.bins[x%p];
            c.positions.push_back(x);
            c.marked+=marked[x]; c.required|=required[x];
            ++c.size;
            lookup[x][count_layers]=&c;
        }
        for(int r=0;r<p;++r){
            Bin &c=layer.bins[r];
            if(!c.size) ++layer.empty;
            if(!c.required && c.size<=n-K && c.marked<=retained-want)
                layer.options.push_back(r);
        }
        if(!layer.empty) ++count_layers;
    }
    ++roots;
    return explore(0,n-K,retained-want);
}
bool investigate(const V &ref,int loss,int mode,int cutoff) {
    int want=int(ref.size())-loss;
    int maxd=mode==3?1170:1169;
    vector<int> isref(W,0);
    for(int x:ref) isref.at(x)=1;
    for(int L=-maxd;L<=1170;++L) {
        // Use loose start limits from just one common point.
        int in=0;
        for(int x:ref) in+=L<=x && x<=L+maxd;
        if(in<want) continue;
        for(int x=0;x<=maxd;++x)
            marked[x]=(0<=L+x && L+x<W && isref[L+x]);
        for(int D=(mode==1||mode==2?1167:maxd);D<=maxd;++D) {
            int maxgap=(mode==2?D-1165:1);
            for(int g=1;g<=maxgap;++g) for(int h=1;h<=maxgap;++h) {
                for(int x=0;x<=D;++x) {
                    present[x]=!x||x==D||(x>=g&&x<=D-h);
                    required[x]=!x||(mode && x==D)||(mode==2 && (x==g||x==D-h));
                }
                if(decide(D,want,cutoff)) {
                    cout<<"pool at "<<L<<" "<<D<<" "<<g<<" "<<h<<"\n";
                    return true;
                }
            }
        }
    }
    return false;
}
int main(){
    bool prime[344]; fill(prime,prime+344,true);
    for(int p=2;p<=343;++p) if(prime[p]){
        for(int n=p*p;n<=343;n+=p) prime[n]=false;
        if(p>2) primes.push_back(p);
    }
    assert(primes.size()==67);
    string name; int m,loss,mode,cut,expect;
    while(cin>>name>>m>>loss>>mode>>cut>>expect) {
        V ref(m);
        for(int &x:ref){cin>>x; assert(cin&&x%2==0); x/=2;}
        assert(m>=342 && m<=344 && is_sorted(ref.begin(),ref.end()));
        assert(adjacent_find(ref.begin(),ref.end())==ref.end());
        roots=0;calls=0; double start=double(clock())/CLOCKS_PER_SEC;
        bool found=investigate(ref,loss,mode,cut);
        cout<<name<<" roots "<<roots<<" nodes "<<calls<<" found "<<found
            <<" cpu "<<(double(clock())/CLOCKS_PER_SEC-start)<<endl;
        if(found!=expect) return 2;
    }
    return cin.eof()?0:3;
}
