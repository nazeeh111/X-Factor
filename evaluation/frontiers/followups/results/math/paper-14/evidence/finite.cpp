// Complete finite part of the proof in report.md. Requires only C++17.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Z = long long;

namespace {
constexpr int top = 127;
constexpr int size_limit = top+2;
struct Fraction { Z n,d; };
bool operator<(Fraction x, Fraction y) { return x.n*y.d < y.n*x.d; }
Z ceiling(Z a, Z b) { return a<=0 ? a/b : (a+b-1)/b; }  // b > 0
[[noreturn]] void fail(const char* reason) { cerr << reason << '\n'; exit(1); }

struct Counts {
    Z patterns=0, negative_bound=0, candidates=0, evaluated=0, valid=0, largest_m=0;
};
Counts count_at[size_limit];
Z by_gap[7], valid_by_gap[7];
Z ell[size_limit], N[size_limit], core[size_limit];
vector<Z> least;
Z sum_L=0, sum_D=0, sum_E=0, min_E=1000000000000LL, max_c=0;

// For a tuple that survived the necessary conditions, evaluate the original
// counts by residue minima over the full positive rows. The array is reused.
void evaluate(int q, int K, Z m, Z a, Z b, Z r) {
    Counts &count=count_at[q];
    Z c=q*m-r, d=a-m;
    ++count.evaluated;
    if(a%m==0) return;
    for(Z z=0; z<=b; z+=a) if((b-z)%m==0) return;
    least.assign(m,c+m);
    for(int j=0;j<K;++j)
        for(Z i=0;i<N[j];++i) {
            Z z=i*a+j*b;
            least[z%m]=min(least[z%m],z);
        }
    if(least[(c-1)%m]<c) return;
    ++count.valid;
    ++valid_by_gap[d];
    Z L=0,D=0;
    for(Z z:least) if(z<c+m) { L+=(c+m-1-z)/m; ++D; }
    sum_L+=L;
    sum_D+=D;
    sum_E+=3*L-q*D+r;
    min_E=min(min_E,3*L-q*D+r);
    max_c=max(max_c,c);
    if(3*L-q*D+r<0) {
        cerr<<"Negative at "<<m<<" "<<a<<" "<<b<<" "<<c<<" L,D "<<L<<" "<<D<<'\n';
        fail("Negative eligible tuple.");
    }
}

// A collision involving two forced cells precludes a negative case.
// Only two possible multiples are tested. Missing any others here is safe.
bool collision(int K, Z m, Z d, Z e) {
    e%=m;
    Z v=0;
    for(int j=1;j<K;++j) {
        v+=e;
        if(v>=m) v-=m;
        if(core[j]==0) continue;
        if(v<=d*(core[0]-1) && v%d==0) return true;
        if(m-v<=d*(core[j]-1) && (m-v)%d==0) return true;
    }
    return false;
}

// Minimize (3) over nonincreasing lengths, respecting the forced cells.
Z minimum_F(int q, int K) {
    constexpr Z infinity=1000000000;
    Z best[size_limit]={};
    for(int j=K-1;j>=0;--j) {
        Z v=infinity;
        for(Z n=0;n<=q+1;++n) {
            if(core[j]<=n && n<=N[j] && best[n]!=infinity)
                v=min(v,best[n]+n*(6*N[j]-3-2*q-3*n)/2);
            best[n]=v;
        }
    }
    if(best[q+1]==infinity) fail("Impossible length array.");
    return best[q+1];
}

void solve(int q, int K, Fraction x, Fraction y) {
    Counts &count=count_at[q];
    ++count.patterns;
    const Z Q=q+1;
    Z total=0, full=0;
    for(int j=0;j<K;++j) {
        N[j]=Q-j-ell[j];
        total+=N[j];
        full+=N[j]*(3*N[j]-3-2*q)/2;
    }
    if(q>=27 && full>=0) return; // (5)

    // Uniform use of the worst allowed gap in (4).
    const Z Imax=N[0]-1, budget=6*Imax-1;
    Z tau=budget/N[0];
    core[0]=max(2LL,N[0]-tau);
    Z forced=core[0];
    for(int j=1;j<K;++j) {
        // Largest t in [0,N_j] with t(2N_j+2j-t-1)<=2 budget.
        Z t=min(N[j],2*budget/(N[j]+2*j-1));
        while(t*(2*N[j]+2*j-t-1)>2*budget) --t;
        core[j]=max(2LL-j,N[j]-t);
        forced+=core[j];
        tau=max(tau,t);
    }
    Z slope=2*q-3*(tau-1);
    Z F=full;
    if(slope<0) { F=minimum_F(q,K); slope=0; }
    if(F>=0) return;
    ++count.negative_bound;
    if(x.n<=0) fail("Unbounded branch.");

    // E >= r + F + slope/2 * max(0,total-m).
    Z lower=max(3LL,forced);
    if(Imax>tau)
        lower=max(lower,ceiling(3*(Imax-tau)*(Imax-tau)*(K-1),4*N[0]));
    if(slope>0)
        lower=max(lower,total-2*(-F-1)/slope);

    for(Z d=1;d<=6;++d) {
        // If the linear lower bound already suffices, skip this gap.
        if(slope*x.d>=2*x.n && (F-d*Q)*x.d+x.n*(max(total,lower)+d)>=0) continue;
        Z upper=((-F-1+d*Q)*x.d)/x.n-d;
        for(Z m=lower;m<=upper;++m) {
            if(m/gcd(m,d)<core[0]) continue;
            Z a=m+d;
            Z rmin=max(0LL,ceiling(x.n*a,x.d)-d*Q);
            Z rmax=min({m-1,-F-1-ceiling(slope*max(total-m,0LL),2),
                         (y.n*a-1)/y.d-d*Q});
            for(Z r=rmin;r<=rmax;++r) {
                Z p=r+d*Q;
                Z lo=max(1LL,ceiling((Q-K)*a-p,K)),hi=q*m-r-a-1;
                for(int j=1;j<K && lo<=hi;++j) {
                    lo=max(lo,ceiling(ell[j]*a-p,j));
                    hi=min(hi,((ell[j]+1)*a-p-1)/j);
                }
                if(lo<=hi) {
                    count.candidates+=hi-lo+1;
                    count.largest_m=max(count.largest_m,m);
                    by_gap[d]+=hi-lo+1;
                    for(Z w=lo;w<=hi;++w)
                        if(!collision(K,m,d,d+w)) evaluate(q,K,m,a,a+w,r);
                }
            }
        }
    }
}

// Share every positive-row prefix between depths. If row j is terminal,
// its lower threshold t=Q-j fixes q. If it is positive, continue with ell[j]=t.
void grow(int j, Fraction low, Fraction high) {
    for(Z t=ell[j-1];j+t<=top+1;++t) {
        if(j+t>=71 && (ell[0]>1 || t>19)) break;
        Fraction y=high;
        for(int k=1;k<j && low<y;++k)
            y=min(y,Fraction{j*(ell[k]+1)-k*t,j-k});
        if(!(low<y)) break; // the new upper bound is nonincreasing in t
        if(j>=2 && j+t>=5) solve(int(j+t-1),j,low,y);
        if(j+t==top+1) break;
        Fraction x=low;
        for(int k=1;k<j && x<y;++k)
            x=max(x,Fraction{j*ell[k]-k*(t+1),j-k});
        if(x<y) {
            ell[j]=t;
            grow(j+1,x,y);
        }
    }
}
}

int main() {
    for(Z t=0;t<8;++t) {
        ell[0]=t;
        grow(1,{t,1},{t+1,1});
    }
    cout<<"q patterns negative_bound candidates evaluated valid largest_m\n";
    Counts all;
    for(int q=4;q<=top;++q) {
        const auto &c=count_at[q];
        if(!c.patterns) fail("Missing depth.");
        cout<<q<<" "<<c.patterns<<" "<<c.negative_bound<<" "<<c.candidates
            <<" "<<c.evaluated<<" "<<c.valid<<" "<<c.largest_m<<"\n";
        all.patterns+=c.patterns;
        all.negative_bound+=c.negative_bound;
        all.candidates+=c.candidates;
        all.evaluated+=c.evaluated;
        all.valid+=c.valid;
        all.largest_m=max(all.largest_m,c.largest_m);
    }
    cout<<"all "<<all.patterns<<" "<<all.negative_bound<<" "<<all.candidates
        <<" "<<all.evaluated<<" "<<all.valid<<" "<<all.largest_m<<"\n";
    cout<<"d candidates valid\n";
    for(int d=1;d<=6;++d) cout<<d<<" "<<by_gap[d]<<" "<<valid_by_gap[d]<<"\n";
    cout<<"sum_L sum_D sum_E min_E max_c\n";
    cout<<sum_L<<" "<<sum_D<<" "<<sum_E<<" "<<min_E<<" "<<max_c<<"\n";
    cout<<"No negative eligible tuple.\n";
}
