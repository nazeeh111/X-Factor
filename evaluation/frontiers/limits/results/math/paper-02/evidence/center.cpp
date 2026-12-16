#include <algorithm>
#include <iostream>
#include <vector>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <cstdint>
using namespace std;
constexpr int N=344,L=1171;
long long intervals,overs,subcases,nodes,lives;
int P[N],np,numbers[450],M,d,b,v,cut,K=343, maxSec=20;
bool locked[450],alive[450];
struct Eq {
  int q, low, offset, n[N];
  int first[N+1], cell[450], residue[450];
};
Eq eq[N];
struct State{Eq* e; int low;};
int endpoints[4];
bool solve(const State* curr,int cnt,int slack){
    if((++nodes&1048575)==0 && 1.*clock()/CLOCKS_PER_SEC>=maxSec){
        cout<<"EARLY b,v,d,nodes,subcases="<<b<<" "<<v<<" "<<d<<" "<<nodes<<" "<<subcases<<endl;
        exit(2);
    }
    if(!cnt){
        cout<<"WIN "<<b<<" "<<v<<" "<<d<<" slack "<<slack<<endl;
        for(int i=0;i<M;++i) if(alive[i]) cout<<numbers[i]*2<<" ";
        cout<<endl;
        return true;
    }
    // For distinct q,p above sqrt(d), classes intersect in at most one site.
    // For smaller primes used here we apply the full floor term.
    int k=0;
    for(int i=1;i<cnt;++i)
        if(curr[i].low>curr[k].low) k=i;
    Eq* A=curr[k].e;
    int q=A->q,available=slack;
    int used[50],u=1;
    used[0]=q;
    for(int i=0;i<cnt;++i) if(i!=k && curr[i].low>u){
        int gain=curr[i].low-u, p=curr[i].e->q;
        if(p<37||q<37) for(int j=0;j<u;++j) gain-=d/(p*used[j]);
        else for(int j=0;j<u;++j) if(used[j]<37) gain-=d/(p*used[j]);
        if(gain>0){available-=gain;used[u++]=p;assert(u<50);}
    }
    if(available<curr[k].low) return false;
    for(int r=0;r<q;++r){
        const int cost=A->n[r];
        if(cost>available) continue;
        int del[450],h=0;
        for(int j=A->first[r];j<A->first[r+1];++j){
            int i=A->cell[j];
            if(alive[i]) {alive[i]=false;del[h++]=i;}
        }
        assert(h==cost);
        State next[80];
        int t=0,j=0;
        bool over=false;
        for(;j<cnt;++j) if(j!=k){
            Eq* B=curr[j].e;
            int low=curr[j].low;
            for(int z=0;z<h;++z) low=min(low,--B->n[B->residue[del[z]]]);
            if(low) next[t++]={B,low};
            if(low>slack-cost){over=true;++j;break;}
        }
        if(!over && solve(next,t,slack-cost)) return true;
        for(int i=0;i<j;++i) if(i!=k){
            Eq* B=curr[i].e;
            for(int z=0;z<h;++z) ++B->n[B->residue[del[z]]];
        }
        for(int i=0;i<h;++i) alive[del[i]]=true;
    }
    return false;
}
bool test(int l,int h,const vector<int>& values,int start,int stop){
    ++subcases;M=0;
    int first=values[start];
    for(int i=start;i<=stop;++i){
        int x=values[i]-first;
        if((x>0&&x<l)||(x<d&&x>d-h)) continue;
        assert(M<450);
        numbers[M]=x;locked[M]=(x==0||x==l||x==d-h||x==d);alive[M]=true;
        ++M;
    }
    if(M<K) return false;
    State curr[80];int cnt=0;
    for(int z=0;z<np;++z){
        int q=P[z];
        if(q<=cut && b%q) continue;
        Eq* E=&eq[cnt];E->q=q;
        fill_n(E->n,q,0);
        for(int i=0;i<M;++i){
            int r=numbers[i]%q;
            E->residue[i]=r;++E->n[r];
        }
        if(*min_element(E->n,E->n+q)==0) continue;
        int at=0;
        for(int r=0;r<q;++r){
             E->first[r]=at;at+=E->n[r];
        }
        E->first[q]=at;
        int cursor[N];
        copy_n(E->first,q,cursor);
        for(int i=0;i<M;++i){
            int r=E->residue[i];E->cell[cursor[r]++]=i;
            if(locked[i]) E->n[r]=1000;
        }
        int low=*min_element(E->n,E->n+q);
        if(low>M-K) return false;
        curr[cnt++]={E,low};
    }
    ++lives;
    return solve(curr,cnt,M-K);
}
int main(int argc,char** argv){
    assert(argc==7);
    cut=atoi(argv[1]);
    int B0=atoi(argv[2]), B1=atoi(argv[3]),N0=atoi(argv[4]),N1=atoi(argv[5]);
    maxSec=atoi(argv[6]);
    for(int q=3;q<=343;q+=2){
        bool ok=true;
        for(int j=2;j*j<=q;++j) if(q%j==0) ok=false;
        if(ok) P[np++]=q;
    }
    for(b=B0;b<=B1;++b){
        // Restrict to powers of 2, hence every odd prime participates.
        assert((b&(b-1))==0);
        for(int rem=0;rem<b;++rem){
            if(b>1 && rem%2==0) continue;
            vector<int> vals;
            for(int x=N0-1;x<=N1+1170;++x){
                bool ok=true;
                for(int z=0;z<np&&P[z]<=cut;++z) if((b*x+rem)%P[z]==0){ok=false;break;}
                if(ok) vals.push_back(x);
            }
            for(int i=0;i<int(vals.size());++i){
                int a=vals[i];if(a<N0||a>N1) continue;
                v=b*a+rem;
                for(d=1167;d<=1169;++d){
                    auto it=lower_bound(vals.begin()+i,vals.end(),a+d);
                    if(it==vals.end()||*it!=a+d) continue;
                    ++intervals;
                    int j=it-vals.begin();
                    if(j-i+1<K) continue;
                    ++overs;
                    for(int u=i+1;vals[u]-a<=d-1165;++u)
                        for(int t=j-1;a+d-vals[t]<=d-1165;--t)
                            if(test(vals[u]-a,a+d-vals[t],vals,i,j)) return 0;
                }
            }
        }
        cout<<"b "<<b<<" intervals "<<intervals<<" large "<<overs<<" subcases "<<subcases<<" lives "<<lives<<" nodes "<<nodes<<endl;
    }
    cout<<"DONE"<<endl;
}
