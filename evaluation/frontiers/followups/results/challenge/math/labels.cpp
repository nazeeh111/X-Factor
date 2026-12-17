#include "direct.hpp"
// Enumerate by precomputed divisors m of S, then direct modular checks.
// Format the main table exactly as requested by the paper, for hashing.
using Catalog=map<pair<int,int>,int>;
int tri(int n) {
    int x=0;
    while(n>=x+1)n-=++x;
    return x;
}
void tally(const Catalog &cat,int d,string id,ofstream *ofile=nullptr) {
    Totals z;
    for(auto kv:cat) {
        auto [m,b]=kv.first;
        int q=kv.second;
        LL n=z.hits,l=z.L,w=z.D,e=z.E;
        int score=z.minE;
        auto last=z.wit;
        z.minE=1000000000;
        z.run(m,d,b,1,q);
        if(ofile)*ofile<<d<<" "<<m<<" "<<b<<" "<<q<<" "<<z.hits-n<<" "<<z.L-l<<" "<<z.D-w<<" "<<z.E-e<<" "<<z.minE<<"\n";
        if(score<=z.minE) {z.minE=score;z.wit=last;}
    }
    z.report(id,d);
}
int main(){
    constexpr int LIMIT=82000;
    vector<vector<int>> factors(LIMIT);
    for(int m=1;m<LIMIT;++m)for(int w=m;w<LIMIT;w+=m)factors[w].push_back(m);
    ofstream of("pairs");
    for(int d=3;d<=6;++d){
        int r=d-1;
        for(int version=0;version<=(d<6?1:0);++version) {
            int high=version?2*d*d-2*d+1:42;
            Catalog wide,narrow;
            LL count=0,divides=0,tied=0,passed=0,eq=0;
            auto coarse=[=](int x){return min(r,tri(x*d+r*r-1)-x);};
            for(int x=2;x<=high;++x)for(int y=1;y<x;++y) {
                int T=x-y;
                if(coarse(x)+coarse(y)+(r-2)*r<=0)continue;
                int Q=d*T+d*d+r*r;
                for(int H=1;H<=T;++H) {
                    int J=d*H+d+r*r;
                    for(int u=1;u<d;++u)for(int v=1;v<d;++v) if(u!=v && (T>H || v>u)) {
                        int e=v-u;
                        for(int j=0;j+H<=J;++j) {
                            ++count;
                            int S=(x*d-u)*H+j*(d*T+e);
                            assert(S<LIMIT);
                            int rect=(x+1)*(j+1)+(y+1)*H;
                            for(auto it=factors[S].rbegin();it!=factors[S].rend()&&*it>=rect+version;++it) {
                                int m=*it,a=m+d;
                                if((T*a+e)%H)continue;
                                int b=(T*a+e)/H;
                                if((x*d-u+j*b)%m)continue;
                                int p=(x*d-u+j*b)/m;
                                ++divides;
                                if(version && p+x>Q)continue;
                                array<int,7> col{},row{},val{};
                                for(int h=0;h<=J;++h) {
                                    int W=h*b;
                                    if(W>=(Q+1)*m)break;
                                    for(int z=(W/m+1)*m;z<=W+d*high;z+=m){
                                        int i=(z-W+d-1)/d;
                                        int res=W+i*d-z;
                                        if(!res)continue;
                                        int number=W+i*a;
                                        if(number>=(Q+1)*m)continue;
                                        if(val[res]==0 || number<val[res]){
                                            val[res]=number;row[res]=h;col[res]=i;
                                        }
                                    }
                                }
                                if(col[u]!=x || col[v]!=y || (!version && (row[u]!=j || row[v]!=j+H)))continue;
                                ++tied;eq+=rect==m;
                                int n=r-count_if(col.begin()+1,col.begin()+d,[](int t){return !t;});
                                int sWide=0,sNarrow=0;
                                for(int i=1;i<d;++i)if(col[i]){
                                    int h=col[i];
                                    int s=d*h-i;
                                    int limit=s+n*r-1;
                                    int w=min(r,tri(limit+(version?i:0))-h);
                                    int cnt=0;
                                    for(int a0=0;a0<h+n*r-1 && a0<limit;++a0){
                                        int near=(a0*a+b/2)/b;
                                        if(abs(a0*a-near*b)<s) {
                                            limit-=a0+1;
                                            ++cnt;
                                        }
                                    }
                                    int f=min(r,cnt-h);
                                    sWide+= (i==u || i==v)?w:max(0,w);
                                    sNarrow+=(i==u || i==v)?f:max(0,f);
                                }
                                if(sWide>0) {
                                    int& qq=wide[{m,b}];qq=max(qq,Q);
                                }
                                if(sNarrow>0){
                                    assert(sWide>0);++passed;
                                    int& qq=narrow[{m,b}];qq=max(qq,Q);
                                }
                            }
                        }
                    }
                }
            }
            cout<<"d "<<d<<" paper "<<(version?13:22)<<" parameters "<<count<<" divides "<<divides<<" tied "<<tied<<" equality "<<eq<<" passed "<<passed<<endl;
            if(!version)tally(narrow,d,"22",&of);
            tally(wide,d,version?"13-as-filed":"22-relaxed");
        }
    }
}
