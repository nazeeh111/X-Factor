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
// order q by increasing size, branch on first unsatisfied.
// Lower bounds using a greedy inclusion-exclusion subfamily.
long long searchVisits;
int complement(int first,int const* need, int n, int const* weight){
    int chosen[N],m=1,total=0; chosen[0]=first;
    for(int i=1;i<n;++i){
        int q=need[i], w=weight[i];
        if(w<=m) continue;
        w-=m;
        for(int j=0;j<m;++j) {if(chosen[j]>=37 && q>=37) break; w-=d/(chosen[j]*q);}
        if(w>0){chosen[m++]=q;total+=w;}
    }
    return total;
}
int cnt[N][N], pc[N][N];
bool solver2(int const* need,int n,int rem,int slack){
    if(rem<0||slack<0) return false;
    if((++nodes&65535)==0 && double(clock())/CLOCKS_PER_SEC>maxsecs){
        cout<<"EARLY at "<<d<<" "<<a<<" "<<leftgap<<" "<<rightgap
            <<" leaves "<<leaves<<" nodes "<<nodes<<endl;
        exit(2);
    }
    // As long as the earlier prime is satisfied, simply advance past it.
    int next[N],wa[N],wb[N],m=0,most=0;
    for(int j=0;j<n;++j){
        int q=need[j],ma=N,mb=N;
        for(int r=0;r<q;++r) {
            if(blocked[q][r] || (q<=cut && r==omitted[q])) continue;
            int c=cnt[q][r];
            if(!c){ma=0;break;}
            int b=pc[q][r];
            if(c<=slack && b<=rem){
                ma=min(ma,c);
                mb=min(mb,b);
            }
        }
        if(ma==0) continue;
        if(ma>slack || mb>rem) return false;
        next[m]=q;
        wa[m]=ma;
        wb[m]=mb;
        ++m;
    }
    if(!m){
        cout<<"WIN at d,a,gaps "<<d<<" "<<a<<" "<<leftgap<<" "<<rightgap<<endl;
        for(int i=0;i<=d;++i) if(active[i]) cout<<2*i<<" ";
        cout<<endl;
        ++wins;
        return true;
    }
    int q=next[0];
    int A=slack-complement(q,next,m,wa);
    int B=rem-complement(q,next,m,wb);
    if(A<wa[0]||B<wb[0]) return false;
    for(int r=0;r<q;++r){
        if(cnt[q][r]>A||pc[q][r]>B||blocked[q][r]||(q<=cut&&r==omitted[q])) continue;
        int used[L],nc=0;
        for(int i:entries[q][r]) if(active[i]){
            active[i]=false;used[nc++]=i;
            for(int j=1;j<m;++j){
                int p=next[j],s=i%p;
                --cnt[p][s];pc[p][s]-=orig[i];
            }
        }
        bool win=solver2(next+1,m-1,rem-pc[q][r],slack-nc);
        for(int k=0;k<nc;++k){
            int i=used[k];active[i]=true;
            for(int j=1;j<m;++j){
                int p=next[j],s=i%p;
                ++cnt[p][s];pc[p][s]+=orig[i];
            }
        }
        if(win) return true;
    }
    return false;
}
bool solver(const vector<int>& need,int rem,int slack){
    for(int q:need) for(int r=0;r<q;++r){
        pc[q][r]=Pcost[q][r];
        int m=0;
        for(int j:entries[q][r]) m+=active[j];
        cnt[q][r]=m;
    }
    return solver2(need.data(),int(need.size()),rem,slack);
}
// Current pool is defined by active[].
// Remaining budget for loss of reference sites is rem; maximum loss of any sites is slack.
// Need to omit some class for each changed prime, and for every prime above cut.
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
