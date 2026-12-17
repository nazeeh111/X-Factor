// Cross-checks, not needed as assumptions in the proof.
// Build with assertions enabled. Both production evaluators are called below.
#ifdef NDEBUG
#error Rebuild with assertions enabled
#endif
#define TEST_DRIVER
#include "small.cpp"
#include "large.cpp"
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;

constexpr int limit=128;

// Independent direct count. Generate the monoid by reachability and mark
// pair sums of positive members, including self sums. No residues are used.
struct Direct {
    vector<char> present, sum;
    Direct(int m,int a,int b,int end) : present(end),sum(end) {
        present[0]=1;
        for (int x=0;x<end;++x) if (present[x])
            for (int g:{m,a,b}) if (x+g<end) present[x+g]=1;
        for (int x=1;x<end;++x) if (present[x])
            for (int y=x;x+y<end;++y) if (present[y]) sum[x+y]=1;
    }
    Result read(int m,int a,int b,int c) const {
        int L=accumulate(present.begin(),present.begin()+c,0);
        int D=accumulate(sum.begin()+c,sum.begin()+c+m,0);
        int q=1+(c-1)/m;
        bool valid=m<a && a<b && b<c && !sum[a] && !sum[b] && !present[c-1];
        return {L,D,3*L-q*D+q*m-c,valid};
    }
};

void examples() {
    for (auto x : {array<int,4>{19,26,27,90}, {13,19,21,51}, {60,66,79,416},
                   {5,10,13,32}, {20,21,41,70}, {15,18,23,46}, {19,23,41,41}}) {
        auto [m,a,b,c]=x;
        auto r=Direct(m,a,b,c+m).read(m,a,b,c);
        cout<<"example "<<m<<" "<<a<<" "<<b<<" "<<c<<" valid "<<r.valid;
        if (r.valid) cout<<" L "<<r.L<<" D "<<r.D<<" E "<<r.E;
        cout<<'\n';
        if (b==27) assert(r.valid && r.E==-1);
        else if(b==21) assert(r.valid && r.E==0);
        else if(b==79) assert(r.valid && r.E==10);
        else assert(!r.valid);
    }
}

void throughLimit() {
    for (int d=1;d<=7;++d) {
        long long ok=0,invalid=0,high=0,common=0,zero=0,negative=0,nonmultiple=0;
        int minimum=inf,first=limit+1;
        array<bool,limit+1> reached{};
        for(int m=2;m+d+1<limit;++m) {
            int a=m+d;
            array<int,CAP> bare;
            initializeBare(m,a,bare);
            for(int b=a+1;b<limit;++b) {
                Direct oracle(m,a,b,limit+m);
                bool primitive=(a%m!=0 && bare[b%m]>b);
                assert(primitive==(!oracle.sum[a] && !oracle.sum[b]));
                int visits=0; array<bool,limit+1> visited{};
                for(int q=b/m+1;q<=(limit+m-1)/m;++q) {
                    scanCutoffs(m,a,b,q,[&](int c,int L,int D,int E,bool noPredecessor) {
                        if(c>limit) return;
                        assert(!visited[c]); visited[c]=true;
                        ++visits;
                        Result r=oracle.read(m,a,b,c);
                        assert(q==1+(c-1)/m && c>b);
                        assert(r.valid==(primitive && noPredecessor));
                        assert(L==r.L && D==r.D && E==r.E);
                        if (m>d*q) {
                            int M=min(Q,(m-1)/d);
                            Result z=countRows(m,a,b,q,q*m-c,Diagram(m,a,b,M));
                            assert(r.valid==z.valid && r.L==z.L && r.D==z.D && r.E==z.E);
                        }
                        if (!r.valid) { ++invalid; return; }
                        ++ok;
                        reached[c]=true;
                        first=min(first,c);
                        high+=q>=4;
                        common+=gcd(m,gcd(a,b))>1;
                        nonmultiple+=(c%m!=0);
                        zero+=(E==0);
                        negative+=(E<0);
                        minimum=min(minimum,E);
                        if(E<0) {
                            assert(d==7 && q>=4 && m<=d*q*q);
                            if (m<=d*q) assert(b<=bLimit(m,a,d,q));
                        }
                    });
                }
                assert(visits==limit-b);
            }
        }
        int holes=count(reached.begin()+first,reached.end(),false);
        cout<<"direct "<<d<<" valid "<<ok<<" invalid "<<invalid<<" depth_ge_4 "<<high
            <<" common_factor "<<common<<" nonmultiple "<<nonmultiple<<" minimum "<<minimum
            <<" zeros "<<zero<<" negative "<<negative<<" first "<<first<<" holes "<<holes<<'\n';
    }
}

// Fixed deterministic sample. Directly minimize all pairs in the cap
// triangle by value and then by j, without using any row exclusions.
uint32_t state=749007;
int draw(int n) {
    assert(n>0);
    state^=state<<13; state^=state>>17; state^=state<<5;
    return state%unsigned(n);
}
void largeSample() {
    long long cells=0,eligible=0;
    for(int it=0;it<30000;++it) {
        int d=1+draw(6), q=4+draw(96);
        int m=d*q+1+draw((it%2==0)?3*d*q:59000), a=m+d;
        int t=it%5==0 ? 0 : it%5==1 ? m-1 : draw(m);
        int c=q*m-t;
        int b=a+1+draw(min(c-a-1,(it%3==0)?2*m:c));
        int M=min(Q,(m-1)/d);
        Diagram rows(m,a,b,M);
        vector<int> w(m,inf),row(m,-1);
        for(int j=0;j<=M;++j) for (int i=0;i*a+j*b<(M+1)*m;++i) {
            int z=i*a+j*b,r=z%m;
            if(z<w[r]) { w[r]=z; row[r]=j; }
        }
        for(int j=0;j<=M;++j) for(int i=0;i*a+j*b<(M+1)*m;++i) {
            int z=i*a+j*b,r=z%m;
            assert(rows.has(i,j)==(z==w[r] && j==row[r]));
            ++cells;
        }
        int L=0,D=0;
        for (int z:w) if (z<c+m) {
            ++D;
            if (z<c) L+=1+(c-1-z)/m;
        }
        bool valid=(w[(c-1)%m]>=c);
        for(int i=0;i*a<=b;++i) if((b-i*a)%m==0) valid=false;
        Result z=countRows(m,a,b,q,t,rows);
        assert(valid==z.valid && L==z.L && D==z.D && 3*L-q*D+t==z.E);
        if (valid) { ++eligible; assert(z.E>=0); }
    }
    cout<<"sample 30000 eligible "<<eligible<<" diagram_cells "<<cells<<"\n";
}
int main() {
    examples();
    throughLimit();
    largeSample();
}
