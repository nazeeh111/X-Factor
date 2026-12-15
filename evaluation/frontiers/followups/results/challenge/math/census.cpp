#include "direct.hpp"
// Unfiltered ordered triples. Write the two-generator monoid explicitly,
// then add translates by ALL multiples of b. Scan sorted generated integers
// in order to work on whole intervals of missing predecessors.
constexpr int endc=2048;
int main(){
    int thresholds[]={80,120,128,200,256,400,512,1024,endc};
    for(int d=1;d<=6;++d) {
        LL raw=0,excluded=0,admissible=0,zeros=0,runs=0;
        LL delta[endc+2]={},shared[endc+2]={},deep[endc+2]={};
        int maxq=0;
        for(int m=2;m+d+1<endc;++m){
            int a=m+d;
            int limit=endc+m;
            bool twogen[4096]={};
            vector<int> base;
            for(int i=0;i<limit;i+=a)for(int j=i;j<limit;j+=m)twogen[j]=true;
            for(int i=0;i<limit;++i)if(twogen[i])base.push_back(i);
            for(int b=a+1;b<endc;++b) {
                raw+=endc-b;
                if(a%m==0 || twogen[b]){excluded+=endc-b;continue;}
                bool common=gcd(gcd(m,d),b)>1;
                U present[64]={};
                for(int j=0;j<limit;j+=b) {
                    for(int x:base){
                        int h=x+j;if(h>=limit)break;
                        present[h/64]|=U(1)<<(h%64);
                    }
                }
                int vals[4097],n=0;
                for(int k=0;k*64<limit;++k)
                    for(U w=present[k];w;w&=w-1)vals[n++]=k*64+__builtin_ctzll(w);
                vals[n]=limit;
                int ptr=0;
                for(int i=0;i<n && vals[i]+1<endc;++i) {
                    if(vals[i]<b)continue;
                    int c0=vals[i]+2,c=min(endc,vals[i+1]);
                    if(c<c0)continue;
                    int q=(c+m-1)/m;
                    assert((c0+m-1)/m==q);
                    while(vals[ptr]<c+m)++ptr;
                    int score=3*(i+1)+q*(m-ptr+i+1)-c;
                    assert(score>=0);
                    maxq=max(maxq,q);zeros+=score==0;++runs;
                    admissible+=c-c0+1;
                    ++delta[c0];--delta[c+1];
                    if(common){++shared[c0];--shared[c+1];}
                    if(q>=4){++deep[c0];--deep[c+1];}
                }
            }
        }
        LL n=0,a=0,h=0,nh=0,v=0,nv=0;
        int s=0;
        cout<<d<<" raw "<<raw<<" badgen "<<excluded<<" eligible "<<admissible<<" runs "<<runs<<" zeros "<<zeros<<" maxq "<<maxq;
        for(int c=1;c<=endc;++c) {
            a+=delta[c];n+=a;s+=(a>0);
            h+=shared[c];nh+=h;v+=deep[c];nv+=v;
            if(binary_search(begin(thresholds),end(thresholds),c))cout<<" c"<<c<<" "<<n<<" "<<nh<<" "<<nv;
        }
        assert(n==admissible);
        cout<<" at2048 "<<a<<" conductors "<<s<<endl;
    }
}
