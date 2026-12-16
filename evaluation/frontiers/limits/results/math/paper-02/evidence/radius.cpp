// Exact bounded-distance search. Index x stands for a physical position 2*x.
// All internal coordinate indices x-a are in [0,d].
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <ctime>
using namespace std;

constexpr int K=343, L=1171, N=344;
int R, cut, d, a, leftgap, rightgap;
vector<int> pset, primes;
bool inc[L]; // reference tuple
long long cases, leaves, nodes, wins, shifts;
double maxsecs;
int mod(int x,int q){return (x%q+q)%q;}
bool ref(int x){return x>=0 && x<L && inc[x];}
int omitted[N], cost[N], other[N], Pcost[N][N], cap, gain;
bool blocked[N][N], active[L], orig[L];
vector<int> entries[N][N], variables, changed, extra;
int lowercost[N]; // minimal removals of remaining reference sites when changing prime
int options[N][N], nopt[N];
// Current pool is defined by active[].
// Remaining budget for loss of reference sites is rem; maximum loss of any sites is slack.
// Need to omit some class for each changed prime, and for every prime above cut.
bool solver(const vector<int>& need,int rem,int slack){
    if(rem<0 || slack<0) return false;
    if((++nodes&65535)==0 && double(clock())/CLOCKS_PER_SEC>maxsecs){
        cout<<"EARLY at "<<d<<" "<<a<<" "<<leftgap<<" "<<rightgap
            <<" leaves "<<leaves<<" nodes "<<nodes<<endl;
        exit(2);
    }
    int branch=0,fewest=N;
    vector<int> next;
    for(int q:need){
        int m=0;
        bool done=false;
        for(int r=0;r<q;++r) if(!blocked[q][r] && (q>cut || r!=omitted[q])){
            int c=0,b=0;
            for(int i:entries[q][r]) if(active[i]) {++c;b+=orig[i];}
            if(!c){done=true;break;}
            if(c<=slack && b<=rem) options[q][m++]=r;
        }
        if(done) continue;
        if(m==0) return false;
        nopt[q]=m;
        if(m<fewest){fewest=m;branch=q;}
        next.push_back(q);
    }
    if(!branch){
        cout<<"WIN at d,a,gaps "<<d<<" "<<a<<" "<<leftgap<<" "<<rightgap<<endl;
        for(int i=0;i<=d;++i) if(active[i]) cout<<2*i<<" ";
        cout<<endl;
        ++wins;
        return true;
    }
    int q=branch;
    next.erase(find(next.begin(),next.end(),q));
    // Below the call no one inspects this prime again, so options[q] is preserved.
    for(int k=0;k<fewest;++k){
        int r=options[q][k],nb=0,nc=0,used[L];
        for(int i:entries[q][r]) if(active[i]){
            active[i]=false;used[nc++]=i;nb+=orig[i];
        }
        bool win=solver(next,rem-nb,slack-nc);
        for(int j=0;j<nc;++j) active[used[j]]=true;
        if(win) return true;
    }
    return false;
}
vector<int> tail;
bool split(int t,int count){
    if(t==int(variables.size())){
        if(count<K) return false;
        ++leaves;
        int slack=count-K;
        // Bonferroni on all initially retained sites of any chosen prefix
        int required=0;
        for(int q:changed){
            int best=N;
            for(int r=0;r<q;++r) if(r!=omitted[q] && !blocked[q][r]){
                int c=Pcost[q][r];
                if(c>cap || c>=best) continue;
                for(int i:entries[q][r]) if(!orig[i] && active[i]) ++c;
                best=min(best,c);
            }
            if(best>slack) return false;
            for(int p:changed){
                if(p==q) break;
                best-=(d/(p*q)+1);
            }
            required+=best;
            if(required>slack) return false;
        }
        auto need=changed;
        for(int q:tail){
            bool satisfied=false;
            for(int r=0;r<q && !satisfied;++r) if(!Pcost[q][r]){
                satisfied=true;
                for(int i:entries[q][r]) if(active[i]) {satisfied=false;break;}
            }
            if(!satisfied) need.push_back(q);
        }
        return solver(need,cap,slack);
    }
    int q=variables[t],r=omitted[q];
    if(!blocked[q][r]){
        int used[L],nc=0;
        for(int i:entries[q][r]) if(active[i]){active[i]=false; used[nc++]=i;}
        bool win=split(t+1,count-nc);
        for(int j=0;j<nc;++j) active[used[j]]=true;
        if(win) return true;
    }
    if(lowercost[q]>cap) return false;
    // Greedy subfamily inclusion-exclusion lower bound on reference-site losses.
    int lb=lowercost[q];
    vector<int> chosen{q};
    for(int p:changed){
        int w=lowercost[p];
        for(int f:chosen) w-=1+d/(p*f);
        if(w>0){lb+=w;chosen.push_back(p);}
    }
    if(lb>cap) return false;
    changed.push_back(q);
    bool win=split(t+1,count);
    changed.pop_back();
    return win;
}
bool process(){
    auto outside=[](int i){return (i>0 && i<leftgap)||(i<d && i>d-rightgap);};
    int base=0,sz=0;
    for(int i=0;i<=d;++i){
        orig[i]=ref(a+i);
        active[i]=!outside(i);
        if(active[i] && orig[i]) ++base;
    }
    cap=R-(K-base);
    if(cap<0) return false;
    int ends[4]={0,leftgap,d-rightgap,d};
    variables.clear();
    for(int q:primes) if(q<=cut){
        // all primes here have unique reference omissions
        int r=mod(other[q]-a,q);
        omitted[q]=r;
        if(cost[q]>cap+(K-base)){
            for(int i:ends) if(i%q==r) return false;
            for(int i=r;i<=d;i+=q) active[i]=false;
        }else variables.push_back(q);
    }
    for(int i=0;i<=d;++i) sz+=active[i];
    if(sz<K) return false;
    ++shifts;
    tail.clear();
    for(int q:primes){
        if(q<=cut && cost[q]>R) continue;
        for(int r=0;r<q;++r){
            Pcost[q][r]=0;
            blocked[q][r]=false;
            entries[q][r].clear();
        }
        for(int i:ends) blocked[q][i%q]=true;
        for(int i=0;i<=d;++i) if(active[i]){
            int r=i%q;
            Pcost[q][r]+=orig[i];
            entries[q][r].push_back(i);
        }
        if(q>cut){
            bool done=false;
            for(int r=0;r<q;++r) if(entries[q][r].empty()){done=true;break;}
            if(!done) tail.push_back(q);
        }else{
            lowercost[q]=N;
            for(int r=0;r<q;++r) if(!blocked[q][r] && r!=omitted[q])
                lowercost[q]=min(lowercost[q],Pcost[q][r]);
            if(blocked[q][omitted[q]] && lowercost[q]>cap) return false;
        }
    }
    ++cases;
    long long l=leaves,n=nodes;
    bool win=split(0,sz);
    cout<<d<<" "<<a<<" "<<leftgap<<" "<<rightgap<<" "<<K-base<<" "<<leaves-l<<" "<<nodes-n<<endl;
    return win;
}
int main(int argc,char** argv){
    assert(argc>=3);
    R=atoi(argv[1]); cut=atoi(argv[2]);
    assert(R>=0 && R<K && cut>=3 && cut<127);
    maxsecs=argc>3?atof(argv[3]):180;
    ifstream in("support/engelsma.txt");
    int x;
    while(in>>x){
        assert(0<=x && x%2==0 && x/2<L && !inc[x/2]);
        inc[x/2]=true;
        pset.push_back(x/2);
    }
    assert(pset.size()==K && is_sorted(pset.begin(),pset.end()));
    for(int q=3;q<=K;q+=2){
        bool prime=true;
        for(int j=2;j*j<=q;++j) if(q%j==0) prime=false;
        if(!prime) continue;
        primes.push_back(q);
        int hist[N]={};
        for(int z:pset) ++hist[z%q];
        int empty=0;cost[q]=K;
        for(int r=0;r<q;++r) if(hist[r]) cost[q]=min(cost[q],hist[r]);
        else {other[q]=r; ++empty;}
        assert(empty>0 && (q>cut || empty==1));
    }
    cout<<"budget "<<R<<" split "<<cut<<"\nD a gaps outside leaves solver_nodes"<<endl;
    int d0=argc>4?atoi(argv[4]):1167,d1=argc>5?atoi(argv[5]):1169;
    assert(d0>=1167&&d0<=d1&&d1<=1170);
    for(d=d0;d<=d1;++d)
        for(a=pset[K-1-R]-d;a<=pset[R];++a)
            for(leftgap=1;leftgap<=d-1165;++leftgap)
                for(rightgap=1;rightgap<=d-1165;++rightgap)
                    if(process()) return 0;
    cout<<"DONE shifts "<<shifts<<" cases "<<cases<<" leaves "<<leaves<<" nodes "<<nodes<<" wins "<<wins<<endl;
}
