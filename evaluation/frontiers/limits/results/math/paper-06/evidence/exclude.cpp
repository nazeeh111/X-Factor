// Exhaustive search close to a given admissible set. All x coordinates in
// the sieve are in units of two and may be negative.
#include <algorithm>
#include <cassert>
#include <climits>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
constexpr int K=343;
vector<int> primes,P;
int rem(int x,int p){ int a=x%p; return a<0?a+p:a; }
bool admissible(const vector<int>& X){
    if(set<int>(X.begin(),X.end()).size()!=X.size()) return false;
    for(int p:primes) if(p<=(int)X.size()){
        bool used[K]={};
        int filled=0;
        for(int x:X) if(!used[rem(x,p)]){
            ++filled;
            used[rem(x,p)]=true;
        }
        if(filled==p) return false;
    }
    return true;
}
void input(){
    for(int i=2;i<=K;i++){
        bool prime=true;
        for(int j=2;j*j<=i;j++) if(i%j==0) prime=false;
        if(prime) primes.push_back(i);
    }
    ifstream f("support/engelsma.txt"); int x;
    while(f>>x) P.push_back(x);
    assert(f.eof() && P.size()==K && is_sorted(P.begin(),P.end()));
    assert(P.front()==0 && P.back()==2340 && admissible(P));
    auto bad=P; bad.back()=2339; assert(!admissible(bad));
    for(int &t:P){assert(t%2==0); t/=2;}
    ifstream g("support/optimal342.txt"); string s; int n=0, tests=0;
    set<vector<int>> distinct;
    while(getline(g,s)){
        vector<int> row; istringstream line(s);
        while(line>>x) row.push_back(x);
        if(row.empty()) continue;
        assert(row.size()==342 && row.front()==0 && row.back()==2328);
        assert(is_sorted(row.begin(),row.end()) && admissible(row));
        distinct.insert(row); ++n;
        for(int d : {2334,2336,2338}) for(int a : {d,2328-d}){
            row.push_back(a); assert(!admissible(row)); ++tests;
            row.pop_back();
        }
    }
    assert(n==16 && distinct.size()==16 && tests==96);
    cout<<"record OK, odd control rejected, 16 distinct rows OK, 96 extensions excluded\n";
}
int B, first, leftend, rightend, gap;
unsigned long long nodes[K+1],limit=0,visits;
struct Site{
    int x;
    bool alive,inP;
};
struct Class{
    vector<int> sites;
    bool mandatory=false;
};
vector<Site> sites;
Class tab[K][K];
vector<int> lowergap,uppergap;
bool gapok(const vector<int>& inds){
    for(int i:inds) if(sites[i].alive) return true;
    return false;
}
#ifdef FAST
void search(int,int,int);
#include "lookahead.hpp"
#endif
void search(int j,int n,int k){
    if(n<K || k<K-B) return;
    if(!gapok(lowergap) || !gapok(uppergap)) return;
    if(limit && visits>=limit){cout<<"ABORTED on node limit\n";exit(2);}
    ++visits; ++nodes[j];
    for(;j<(int)primes.size();j++){
        int p=primes[j];
#ifdef FAST
        if(p==37){fast::enter(j,n,k);return;}
#endif
        // If any residue is absent, no further action is necessary.
        bool empty=false;
        for(int a=0;a<p;a++){
            bool seen=false;
            for(int i:tab[j][a].sites) if(sites[i].alive){seen=true;break;}
            if(!seen){empty=true;break;}
        }
        if(empty) continue;
        if(n==K) return;
        for(int a=0;a<p;a++){
            const Class& c=tab[j][a];
            if(c.mandatory) continue;
            int t=0,h=0,undo[1170];
            for(int i:c.sites) if(sites[i].alive){
                undo[t++]=i;
                h+=sites[i].inP;
                if(t>n-K || h>k-K+B) break;
            }
            if(t>n-K || h>k-K+B) continue;
            for(int l=0;l<t;l++) sites[undo[l]].alive=false;
            search(j+1,n-t,k-h);
            for(int l=0;l<t;l++) sites[undo[l]].alive=true;
        }
        return;
    }
    vector<int> A; for(auto s:sites) if(s.alive) A.push_back(2*s.x);
    cout<<"SURVIVOR "<<n<<" points, "<<k<<" common\n";
    for(int t:A) cout<<t<<" ";
    cout<<endl;
    assert(admissible(A));
    exit(1);
}
bool ok[6000]; // stored with +2000 shift
void run(){
    fill(begin(ok),end(ok),true);
    for(first=1;first<(int)primes.size();first++){
        int p=primes[first],cnt[K]={},missing=0;
        for(int x:P) ++cnt[x%p];
        for(int a=0;a<p;a++) if(!cnt[a]) ++missing;
        if(missing!=1) break;
        int m=*max_element(cnt,cnt+p);
        for(int a=0;a<p;a++) if(cnt[a]) m=min(m,cnt[a]);
        if(m<=B) break;
        for(int x=-1169;x<=2339;x++) if(!cnt[rem(x,p)]) ok[x+2000]=false;
    }
    cout<<"B "<<B<<" first variable prime "<<primes.at(first)<<"\n";
    int trials=0;
    for(int L=P[K-1-B]-1169;L<=P[B];L++) for(int d=1167;d<=1169;d++){
        int R=L+d;
        if(!ok[L+2000]||!ok[R+2000]) continue;
        lowergap.clear();uppergap.clear();sites.clear();
        int k=0;
        for(int x=L;x<=R;x++) if(ok[x+2000]){
            bool inP=binary_search(P.begin(),P.end(),x);
            k+=inP;
            if(0<x-L && x-L<d-1164) lowergap.push_back(sites.size());
            if(0<R-x && R-x<d-1164) uppergap.push_back(sites.size());
            sites.push_back(Site{x,true,inP});
        }
        if(k<K-B || lowergap.empty() || uppergap.empty()) continue;
        ++trials;
        for(int j=first;j<(int)primes.size();j++){
            int p=primes[j];
            for(int a=0;a<p;a++) tab[j][a]=Class{};
            for(int i=0;i<(int)sites.size();i++){
                int x=sites[i].x;
                Class &c=tab[j][rem(x,p)];
                c.sites.push_back(i);
                if(x==L || x==R) c.mandatory=true;
            }
        }
        auto was=visits;
        search(first,sites.size(),k);
        cout<<"L "<<L<<" d "<<d<<" initial "<<sites.size()<<" overlap "<<k<<" nodes "<<visits-was<<"\n";
    }
    cout<<"totals by recursion index (next prime before skips):";
    for(int j=first;j<=(int)primes.size();j++) if(nodes[j]) cout<<" "<<(j==(int)primes.size()?0:primes[j])<<"="<<nodes[j];
    cout<<"\nCLOSED B="<<B<<" placements="<<trials<<" nodes="<<visits<<"\n";
}
int main(int argc,char** argv){
    input();
    B=argc>=2?stoi(argv[1]):13;
    if(argc>=3) limit=stoull(argv[2]);
    assert(B>=1 && B<K);
    run();
}
