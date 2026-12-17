// Exhaustively sieve even improvements after aligning to the supplied record.
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>
#include <array>
using namespace std;
constexpr int K=343, D=1169, cap=340;
using U64=unsigned long long;
int P[K], B, L,R, firstp, lastp;
vector<int> primes;
int mod(int x,int p){int a=x%p; return a<0?a+p:a;}
bool isP(int x){ return binary_search(P,P+K,x); }
int onP[cap][cap],mn[cap],hole[cap];
int start_r[cap][cap+1], pool[cap][D+1], order_r[cap][cap], degrees[cap];
unsigned char active[D+1], old[D+1];
long long nodes[cap],calls,passed,placements,attempts,unbranched[cap];
double stop_cpu;
void tally(){
    cout<<"attempts "<<attempts<<" eligible "<<placements<<" nodes "<<calls<<" leaves "<<passed<<"\n";
    for(int p:primes) if(nodes[p]) cout<<p<<" "<<nodes[p]<<" skipped "<<unbranched[p]<<"\n";
}
bool dfs(int i,int surplus,int budget){
    if((++calls&8191)==0 && double(clock())/CLOCKS_PER_SEC > stop_cpu){
        tally();cout<<"INCOMPLETE time cap\n";exit(2);
    }
    if(i==(int)primes.size() || primes[i]>lastp){
        ++passed;cout<<"candidate "<<L<<" "<<R<<" "<<surplus<<" "<<budget<<'\n';
        for(int x=L;x<=R;++x) if(active[x-L])cout<<x<<" ";
        cout<<'\n';return true;
    }
    const int p=primes[i];++nodes[p];
    // If any valid class is empty, take no further losses for this p.
    int ids[cap],cs[cap],bs[cap],n=0;
    for(int j=0;j<degrees[p];++j){
        int r=order_r[p][j],c=0,b=0;
        for(int k=start_r[p][r];k<start_r[p][r+1];++k){
            int x=pool[p][k];c+=active[x];b+=active[x]&old[x];
        }
        if(!c){++unbranched[p];return dfs(i+1,surplus,budget);}
        if(c<=surplus&&b<=budget){ids[n]=r;cs[n]=c;bs[n]=b;++n;}
    }
    for(int j=0;j<n;++j){
        int r=ids[j],nn=0,undo[D+1];
        for(int k=start_r[p][r];k<start_r[p][r+1];++k){
            int x=pool[p][k];if(active[x]){active[x]=0;undo[nn++]=x;}
        }
        if(dfs(i+1,surplus-cs[j],budget-bs[j]))return true;
        while(nn)active[undo[--nn]]=1;
    }
    return false;
}
bool solve(){
    ++attempts;
    int z=0,a=0;
    for(int x=L;x<=R;++x){
        bool ok=true;
        for(int p:primes) {
            if(p>=firstp)break;
            if(mod(x,p)==hole[p]){ok=false;break;}
        }
        if(!ok&&(x==L||x==R))return false;
        active[x-L]=ok;old[x-L]=isP(x);
        z+=ok;a+=ok && old[x-L];
    }
    if(z<K||a<K-B)return false;
    ++placements;
    for(int p:primes){
        if(p<firstp||p>lastp)continue;
        int n=0;
        degrees[p]=0;
        for(int r=0;r<p;++r){
            start_r[p][r]=n;
            if(r==mod(L,p)||r==mod(R,p)) continue;
            int b=0;
            for(int x=mod(r-L,p);x<=R-L;x+=p)if(active[x]){pool[p][n++]=x;b+=old[x];}
            if(r==hole[p]&&degrees[p]){
                order_r[p][degrees[p]++]=order_r[p][0];order_r[p][0]=r;
            }else order_r[p][degrees[p]++]=r;
        }
        start_r[p][p]=n;
    }
    long long prev=calls;
    bool res=dfs(lower_bound(primes.begin(),primes.end(),firstp)-primes.begin(),z-K,a+B-K);
    cout<<L<<" "<<R<<" lost "<<K-a<<" calls "<<calls-prev<<"\n";
    return res;
}
int main(int argc,char**argv){
    assert(argc>=3);
    B=atoi(argv[1]);stop_cpu=atof(argv[2]);lastp=argc>3?atoi(argv[3]):337;
    assert(B>=0 && B<100);
    ifstream in("support/engelsma.txt");
    for(int i=0;i<K;++i){int x;in>>x;assert(in && x%2==0);P[i]=x/2;assert(!i||P[i]>P[i-1]);}
    assert(P[0]==0 && P[K-1]==1170);
    for(int p=3;p<=K;p+=2){
        bool prime=true;
        for(int q=3;q*q<=p;q+=2)if(p%q==0)prime=false;
        if(!prime)continue;
        assert(p<cap);primes.push_back(p);
        for(int x:P)++onP[p][x%p];
        mn[p]=K;hole[p]=-1;
        for(int r=0;r<p;++r)if(onP[p][r])mn[p]=min(mn[p],onP[p][r]);else hole[p]=r;
        assert(hole[p]>=0);
        if(!firstp){
            if(mn[p]<=B)firstp=p;
            else assert(count(onP[p],onP[p]+p,0)==1);
        }
    }
    cout<<"B "<<B<<" first branch prime "<<firstp<<" sieve up to "<<lastp<<'\n';
    for(L=P[K-1-B]-D;L<=P[B];++L)
        for(R=L+D-2;R<=L+D;++R) if(solve()){
            tally();cout<<"CHECK CANDIDATE\n"; return 0;
        }
    tally();cout<<"COMPLETE: no survivors at budget "<<B<<'\n';
}
