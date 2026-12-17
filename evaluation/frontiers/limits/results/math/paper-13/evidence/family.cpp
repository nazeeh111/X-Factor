// Exact radius test with an index of classes eligible at each deletion cap.
// Hybrid: index primes through 89, direct counting for the remaining primes.
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using Word=unsigned long long;
const int K=343, D=1169, C=338, N=89;
int rec[K+1], B, L, R, startPrime;
int mod(int x,int p){int a=x%p;return a<0?a+p:a;}
vector<int> ps;
int zhole[C];
unsigned char live[D+1],inrec[D+1];
struct Group{
    int offset[C+1], points[D+1];
    unsigned char which[D+1];
    unsigned char cnt[C],cntold[C];
    Word ok[2], le[D+2][2],leold[K+1][2];
    bool any(int s,int b)const{
        return (ok[0]&le[s][0]&leold[b][0])|(ok[1]&le[s][1]&leold[b][1]);
    }
    void change(int x,bool down){
        int r=which[x],j=r>>6;
        Word m=Word(1)<<(r&63);
        int c=down?--cnt[r]:cnt[r]++;
        le[c][j]^=m;
        if(inrec[x]){
            int b=down?--cntold[r]:cntold[r]++;
            leold[b][j]^=m;
        }
    }
};
Group g[C];
int frontier;
long long pairsTested,eligible,calls,byprime[C],cuts;
double timeout;
// Count directly above the index cutoff.
bool search(int i,int s,int b);
bool branch(int i,int s,int b,int r){
    const Group &a=g[ps[i]];
    int undo[D+1],n=0;
    for(int j=a.offset[r];j<a.offset[r+1];++j) {
        int x=a.points[j];
        if(live[x]){
            undo[n++]=x;live[x]=0;
            for(int k=i+1;k<frontier;++k)g[ps[k]].change(x,true);
        }
    }
    if(search(i+1,s,b))return true;
    while(n){
        int x=undo[--n];live[x]=1;
        for(int k=i+1;k<frontier;++k)g[ps[k]].change(x,false);
    }
    return false;
}
bool search(int i,int s,int b){
    if((++calls&65535)==0 && double(clock())/CLOCKS_PER_SEC>timeout){
        cout<<"INCOMPLETE at "<<L<<" "<<R<<" calls "<<calls<<endl;exit(2);
    }
    if(i==int(ps.size()))return true;
    int p=ps[i];++byprime[p];
    const Group &a=g[p];
    if(i>=frontier){
        int ids[C],cost[C],loss[C],n=0;
        for(int r=0;r<p;++r){
            if(r==mod(L,p)||r==mod(R,p))continue;
            int c=0,t=0;
            for(int j=a.offset[r];j<a.offset[r+1] && c<=s && t<=b;++j){
                int x=a.points[j];c+=live[x];t+=live[x]&inrec[x];
            }
            if(!c)return search(i+1,s,b);
            if(c<=s && t<=b){ids[n]=r;cost[n]=c;loss[n]=t;++n;}
        }
        for(int j=0;j<n;++j)
            if(branch(i,s-cost[j],b-loss[j],ids[j]))return true;
        return false;
    }
    if(a.any(0,0))return search(i+1,s,b);
    if(!a.any(s,b))return false;
    int maxc=s,maxb=b;
    if(p>=37){
        // Any option at p has at most one point in common with an option
        // at each later q. Thus a future minimum loss m forces m-1
        // ADDITIONAL losses beyond those taken by our current option.
        for(int j=i+1;j<frontier;++j){
            const Group &f=g[ps[j]];
            while(maxc>0 && !f.any(s-maxc+1,b))--maxc;
            while(maxb>0 && !f.any(s,b-maxb+1))--maxb;
        }
    }
    if(!maxc || !a.any(maxc,maxb)){++cuts;return false;}
    for(int half=0;half<2;++half){
        Word mask=a.ok[half]&a.le[maxc][half]&a.leold[maxb][half];
        while(mask){
            int r=half*64+__builtin_ctzll(mask);mask&=mask-1;
            if(branch(i,s-a.cnt[r],b-a.cntold[r],r))return true;
        }
    }
    return false;
}
bool testpair(){
    ++pairsTested;
    int s=-K,b=B-K;
    for(int x=0;x<=R-L;++x){
        live[x]=1;
        for(int p:ps){
            if(p>=startPrime)break;
            if(mod(x+L,p)==zhole[p])live[x]=0;
        }
        inrec[x]=binary_search(rec,rec+K+1,x+L);s+=live[x];b+=live[x]&inrec[x];
    }
    if(s<0||b<0||!live[0]||!live[R-L])return false;
    ++eligible;
    for(int p:ps)if(p>=startPrime){
        Group &a=g[p];
        int nt=0;
        if(p<=N){
            a.ok[0]=a.ok[1]=0;
            for(int t=0;t<=s;++t)a.le[t][0]=a.le[t][1]=0;
            for(int t=0;t<=b;++t)a.leold[t][0]=a.leold[t][1]=0;
        }
        for(int r=0;r<p;++r){
            a.offset[r]=nt;
            int c=0,k=0;
            for(int x=mod(r-L,p);x<=R-L;x+=p)if(live[x]){
                ++c;k+=inrec[x];a.points[nt++]=x;
                if(p<=N)a.which[x]=r;
            }
            if(p<=N){
                assert(c<256);
                a.cnt[r]=c;a.cntold[r]=k;
                int h=r>>6;Word m=Word(1)<<(r&63);
                if(r!=mod(L,p)&&r!=mod(R,p))a.ok[h]|=m;
                for(int t=c;t<=s;++t)a.le[t][h]|=m;
                for(int t=k;t<=b;++t)a.leold[t][h]|=m;
            }
        }
        a.offset[p]=nt;
    }
    auto before=calls;
    bool good=search(lower_bound(ps.begin(),ps.end(),startPrime)-ps.begin(),s,b);
    cout<<L<<" "<<R<<" calls "<<calls-before<<"\n";
    if(good){
        cout<<"surviving set:";
        for(int x=0;x<=R-L;++x)if(live[x])cout<<" "<<x+L;
        cout<<endl;
    }
    return good;
}
// Reference for this run: union of all 16 aligned 342-rows.
int main(int argc,char**argv){
    assert(argc==3);B=atoi(argv[1]);timeout=atof(argv[2]);
    assert(B>=0 && B<=50);
    ifstream in("support/optimal342.txt");
    vector<int> a;
    for(int j=0;j<16;++j){
        int row[342];
        for(int &x:row){in>>x;assert(in && x%2==0);}
        bool flipped=row[2]==8;
        for(int v:row)a.push_back(flipped?(2330-v)/2:(v+2)/2);
    }
    sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());
    assert(a.size()==344 && a.front()==1 && a.back()==1165);
    copy(a.begin(),a.end(),rec);
    for(int p=3;p<=K;p+=2){
        bool prime=true;
        for(int q=3;q*q<=p;q+=2)if(p%q==0)prime=false;
        if(prime)ps.push_back(p);
    }
    frontier=upper_bound(ps.begin(),ps.end(),N)-ps.begin();
    for(int p:ps){
        int freq[C]={};for(int x:rec)freq[x%p]++;
        bool changeable=false;int holes=0;
        for(int j=0;j<p;++j)if(!freq[j]){zhole[p]=j;++holes;}
            else if(freq[j]<=B+1)changeable=true;
        if(changeable||holes!=1){startPrime=p;break;}
    }
    assert(startPrime>=7);
    cout<<"B "<<B<<" first branch prime "<<startPrime<<"\n";
    for(L=rec[K-1-B]-D;L<=rec[B+1];++L)
        for(R=L+D-2;R<=L+D;++R)if(testpair()){
            cout<<"CANDIDATE"<<endl;return 0;
        }
    cout<<"pairs "<<pairsTested<<" eligible "<<eligible<<" calls "<<calls<<" lookahead cuts "<<cuts<<"\n";
    for(int p:ps)if(byprime[p])cout<<p<<" "<<byprime[p]<<"\n";
    cout<<"COMPLETE no survivors for B="<<B<<"\n";
}
