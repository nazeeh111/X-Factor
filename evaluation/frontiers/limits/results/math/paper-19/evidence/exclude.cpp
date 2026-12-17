#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using namespace std;
constexpr int N = 343;
constexpr int W = 1170;
constexpr int NP = 70;
using Count=uint64_t;
vector<int> primes, P;
bool admissible(const vector<int>& v) {
    for (int p : primes) {
        if (p > int(v.size())) break;
        vector<int> c(p);
        for (int x:v) c[(x%p+p)%p]=1;
        if (find(c.begin(),c.end(),0)==c.end()) return false;
    }
    return true;
}

void verify() {
    for (int p=2;p<=N;++p) {
        bool prime=true;
        for(int d=2;d*d<=p;++d) if(p%d==0) prime=false;
        if(prime) primes.push_back(p);
    }
    assert(primes.size()<=NP);
    ifstream f("support/engelsma.txt");
    for(int x;f>>x;) P.push_back(x);
    assert(f.eof() && P.size()==N && P[0]==0 && P.back()==2340);
    assert(is_sorted(P.begin(),P.end()) && adjacent_find(P.begin(),P.end())==P.end());
    assert(admissible(P));
    ifstream g("support/optimal342.txt");
    int rows=0; vector<vector<int>> R;
    for(string line;getline(g,line);) {
        istringstream s(line); vector<int> v;
        for(int x;s>>x;) v.push_back(x);
        assert(s.eof() && v.size()==342 && v[0]==0 && v.back()==2328);
        assert(is_sorted(v.begin(),v.end())&&adjacent_find(v.begin(),v.end())==v.end());
        assert(admissible(v) && find(R.begin(),R.end(),v)==R.end());
        R.push_back(v);
        for(int d:{2334,2336,2338}) for(int x:{d,2328-d}) {
            v.push_back(x); assert(!admissible(v)); v.pop_back();
        }
        rows++;
    }
    assert(rows==16);
    cout<<"record verified, "<<primes.size()<<" primes and "<<rows<<" optimal rows, 96 extensions excluded"<<endl;
}

struct Class {
    vector<int> points;
    int n, hits;
};
struct Prime {
    int p;
    int empty; // number of empty permissible classes
    Class cls[N];
    vector<int> choices;
};
struct Window {
    int a,b,l,r;
};
struct Search {
    Prime Q[NP];
    int M, index[W][NP];
    bool rec[W], live[W];
    int budget, excess; // room for further record deletions, total further deletions
    int n, a, l, r;
    Count nodes=0, roots=0, limit=0;
    Count byp[N+1]={};
    int stack[W], top;

    bool prepare(Window w, int K) {
        a=w.a; n=1+(w.b-a)/2; l=w.l/2; r=n-1-w.r/2;
        budget=K-N; excess=-N; M=top=0;
        for (int i=0;i<n;i++) {
            live[i]=i==0||i==n-1||(l<=i&&i<=r);
            rec[i]=binary_search(P.begin(),P.end(),a+2*i);
            if(live[i]){budget+=rec[i];excess++;}
        }
        if(budget<0)return false;
        // Sieve every prime up front if at most one residue is affordable.
        for(int p:primes) {
            if(p==2) continue;
            int cnt[N]={},hit[N]={};
            for(int i=0;i<n;i++) if(live[i]) {cnt[i%p]++;hit[i%p]+=rec[i];}
            int possible=0,last=-1;
            bool done=false;
            for(int j=0;j<p;j++) if(j!=0 && j!=l%p && j!=r%p && j!=(n-1)%p && hit[j]<=budget && cnt[j]<=excess){
                if(!cnt[j]) {done=true;break;}
                possible++; last=j;
            }
            if(done) continue;
            if(!possible)return false;
            if(possible==1){
                for(int i=last;i<n;i+=p)if(live[i]){live[i]=false;budget-=rec[i];excess--;}
            }
        }
        for(int p:primes) {
            if(p==2) continue;
            Prime& q=Q[M];
            q.p=p; q.empty=0; q.choices.clear();
            for(int j=0;j<p;j++){
                auto& c=q.cls[j]; c.points.clear(); c.n=c.hits=0;
            }
            for(int i=0;i<n;i++) if(live[i]){
                index[i][M]=i%p; auto& c=q.cls[i%p];
                c.points.push_back(i); c.n++; c.hits+=rec[i];
            }
            for(int j=0;j<p;j++) {
                auto& c=q.cls[j];
                if(!c.n){q.empty++;break;}
                if(j!=0 && j!=l%p && j!=r%p && j!=(n-1)%p && c.hits<=budget && c.n<=excess)
                    q.choices.push_back(j);
            }
            if(q.empty)continue;
            if(q.choices.empty()) return false;
            M++;
        }
        return true;
    }
    void dfs(int k) {
        ++nodes;
        if(limit && nodes>=limit) {
            cout<<"PARTIAL. node limit reached after "<<nodes<<" nodes CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
            stats();exit(0);
        }
        while(k<M && Q[k].empty)k++;
        if(k==M){
            vector<int> v;
            for(int i=0;i<n;i++) if(live[i])v.push_back(a+2*i);
            assert(v.size()==N+excess&&admissible(vector<int>(v.begin(),v.begin()+N)));
            cout<<"COUNTEREXAMPLE POOL";
            for(int x:v)cout<<' '<<x;
            cout<<endl;exit(1);
        }
        if(!excess) return;
        Prime& q=Q[k]; byp[q.p]++;
        for(int j:q.choices) {
            auto& c=q.cls[j];
            if(c.hits>budget||c.n>excess)continue;
            int saved=top;
            budget-=c.hits;excess-=c.n;
            for(int i:c.points)if(live[i]){
                live[i]=false; stack[top++]=i;
                for(int t=k+1;t<M;t++){
                    auto& u=Q[t]; auto& h=u.cls[index[i][t]];
                    h.hits-=rec[i]; u.empty+=(--h.n==0);
                }
            }
            dfs(k+1);
            while(top>saved) {
                int i=stack[--top];live[i]=true;
                for(int t=k+1;t<M;t++){
                    auto& u=Q[t];auto& h=u.cls[index[i][t]];
                    h.hits+=rec[i];u.empty-=(h.n++==0);
                }
            }
            budget+=c.hits;excess+=c.n;
        }
    }
    void stats(){
        cout<<"branches";for(int p:primes)if(byp[p])cout<<" "<<p<<"="<<byp[p];
        cout<<endl;
    }
    void run(int K,int only) {
        assert(0<=K&&K<N);
        int windows=0;
        for(int d:{2334,2336,2338}) if(!only||only==d){
            for(int a=P[N-1-K]-d;a<=P[K];a+=2)
            for(int L=2;L<d-2328;L+=2) for(int R=2;R<d-2328;R+=2){
                windows++;
                if(!prepare({a,a+d,L,R},K))continue;
                roots++;
                cout<<"root "<<a<<' '<<d<<' '<<L<<' '<<R<<" room "<<budget<<' '<<excess<<" active "<<M<<flush;
                auto before=nodes;
                dfs(0);
                cout<<" nodes "<<nodes-before<<endl;
            }
        }
        cout<<"COMPLETE K "<<K<<" diameter "<<only<<" windows "<<windows<<" roots "<<roots<<" nodes "<<nodes<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
        stats();
    }
};
Search searcher;
int main(int argc,char** argv){
    verify();
    if(argc<2)return 0;
    if(argc>2)searcher.limit=stoull(argv[2]);
    searcher.run(stoi(argv[1]),argc>3?stoi(argv[3]):0);
}
