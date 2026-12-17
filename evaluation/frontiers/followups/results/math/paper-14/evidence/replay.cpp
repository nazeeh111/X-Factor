// Separate finite replay. Traverse intersections of floor boundaries,
// fix b before choosing a conductor, then count by additive closure.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
namespace {
using Int=long long;
using Word=unsigned long long;
static_assert(sizeof(Word)==8);
constexpr int top=127;
constexpr int W=top+3;
Int ell[W], length_at[W], required[W];
struct Row {
    Int patterns=0, negative=0, candidates=0, tested=0, valid=0, maximum=0;
};
Row results[W];
Int cand_gap[7], valid_gap[7];
Int totL=0,totD=0,totE=0,minimumE=1000000000000LL,highest=0;

[[noreturn]] void stop(const char *why) { cerr<<why<<"\n"; exit(1); }

// Bits mark all attained sums in [0,limit). Adding a generator g
// permits all its multiplicities by binary expansion.
vector<Word> bits;
bool has(Int z) { return (bits[z/64]>>(z%64))&1; }
void include_generator(Int g,Int limit) {
    for(Int shift=g;shift<limit;shift*=2) {
        Int stride=shift/64,offset=shift%64;
        for(Int k=Int(bits.size())-1;k>=stride;--k) {
            Word extra=bits[k-stride]<<offset;
            if(offset!=0 && k>stride) extra|=bits[k-stride-1]>>(64-offset);
            bits[k]|=extra;
        }
    }
}
Int below(Int n) {
    Int total=0;
    for(Int k=0;k<n/64;++k) total+=__builtin_popcountll(bits[k]);
    if(n%64) total+=__builtin_popcountll(bits[n/64]&((Word(1)<<(n%64))-1));
    return total;
}
void check_conductors(Int m,Int a,Int b,Int q,Int rlo,Int rhi,Int K) {
    const Int d=a-m,count=rhi-rlo+1;
    Row &out=results[q];
    out.candidates+=count;
    out.maximum=max(out.maximum,m);
    cand_gap[d]+=count;
    for(Int j=1;j<K;++j) if(required[j]) {
        Int v=(j*b)%m;
        if(v%d==0 && v/d<required[0]) return;
        if((m-v)%d==0 && (m-v)/d<required[j]) return;
    }
    out.tested+=count;
    Int limit=(q+1)*m-rlo;
    bits.assign((limit+63)/64,0);
    bits[0]=1;
    include_generator(m,limit);
    if(has(a)) return;
    include_generator(a,limit);
    if(has(b)) return;
    include_generator(b,limit);
    for(Int c=q*m-rhi;c<=q*m-rlo;++c) if(!has(c-1)) {
        ++out.valid;
        ++valid_gap[d];
        Int L=below(c),D=below(c+m)-L;
        Int E=3*L-q*D+q*m-c;
        totL+=L;
        totD+=D;
        totE+=E;
        minimumE=min(minimumE,E);
        highest=max(highest,c);
        if(E<0) {
            cerr<<m<<" "<<a<<" "<<b<<" "<<c<<" "<<L<<" "<<D<<"\n";
            stop("Negative case in replay.");
        }
    }
}

// Forward recurrence with state equal to the exact current row length.
Int by_width(Int K,Int q) {
    constexpr Int inf=1000000000;
    array<Int,W> prior,current;
    prior.fill(inf);
    prior[q+1]=0;
    for(Int j=0;j<K;++j) {
        current.fill(inf);
        for(Int n=required[j];n<=length_at[j];++n) {
            Int cost=n*(6*length_at[j]-3*n-3-2*q)/2;
            for(Int k=n;k<=q+1;++k) if(prior[k]!=inf)
                current[n]=min(current[n],prior[k]+cost);
        }
        prior=current;
    }
    return *min_element(prior.begin(),prior.end());
}

// A/s is the left boundary of this parameter region.
void cell(Int Q,Int K,Int A,Int s) {
    Int q=Q-1;
    if(q<4 || q>top || (q>=70 && (ell[0]>1 || Q-K>19))) return;
    Row &out=results[q];
    ++out.patterns;
    Int cells=0,levels=0;
    for(Int j=0;j<K;++j) {
        Int n=Q-j-ell[j];
        length_at[j]=n;
        cells+=n;
        levels+=n*(n-1)/2;
    }
    Int F=3*levels-q*cells;
    if(q>=27 && F>=0) return;
    Int I=length_at[0]-1;
    Int largest=0,minimum=0;
    for(Int j=0;j<K;++j) {
        Int n=length_at[j],t=0;
        while(t<n) {
            Int next=t+1;
            if(j==0 ? n*next>=6*I : next*(2*(n+j)-next-1)>=12*I) break;
            t=next;
        }
        required[j]=max(2-j,n-t);
        minimum+=required[j];
        largest=max(largest,t);
    }
    Int penalty=2*q+3-3*largest;
    if(penalty<0) { penalty=0; F=by_width(K,q); }
    if(F>=0) return;
    ++out.negative;
    if(A<=0) stop("Missing positive left boundary.");
    const Int side=max(0LL,I-largest);
    Int packing=3*side*side*(K-1);
    Int start=max(minimum,packing/(4*(I+1)));
    for(Int d=1;d<=6;++d) {
        if(penalty*s>=2*A && s*(F-d*Q)+A*(max(start,cells)+d)>=0) continue;
        for(Int m=start; (m+d)*A<=s*(-F-1+d*Q); ++m) {
            if(4*(I+1)*m<packing || m/gcd(d,m)<required[0]) continue;
            const Int a=m+d;
            const Int rmax=min(m-1,-F-1-(penalty*max(0LL,cells-m)+1)/2);
            if(rmax<0)continue;
            const Int first=max(1LL,((Q-K)*a-rmax-d*Q+K-1)/K);
            const Int last=min(q*m-a-1,((ell[K-1]+1)*a-1-d*Q)/(K-1));
            for(Int w=first;w<=last;++w) {
                Int lo=max(0LL,(Q-K)*a-K*w-d*Q);
                Int hi=min(rmax,q*m-a-w-1);
                for(Int j=0;j<K && lo<=hi;++j) {
                    Int p=ell[j]*a-j*w-d*Q;
                    lo=max(lo,p);
                    hi=min(hi,p+a-1);
                }
                if(lo<=hi) check_conductors(m,a,a+w,q,lo,hi,K);
            }
        }
    }
}

// At (lambda,rho)=(A/s,r/s), rows aligned with an integer
// after the cut move to the lower side of their boundary.
// cut=0 instead specifies a point on an integer lambda line.
void at_vertex(Int A,Int r,Int s,Int cut) {
    const Int start=cut==0?max(2LL,s):cut+s+1;
    Int prev=0;
    for(Int j=0;j<=top+1;++j) {
        Int x=(A+j*r-(cut!=0 && j>cut))/s;
        ell[j]=x;
        if(j>=start) {
            Int low=(cut==0 && j==s)?x:prev;
            for(Int t=low;t<=x && t+j<=top+1;++t) cell(t+j,j,A,s);
        }
        prev=x;
        if(j+x>=top+1 || (j+x>=70 && (ell[0]>1 || x>19))) return;
    }
}
}

int main() {
    for(Int s=1;s<=top+1;++s) for(Int r=0;r+s<=top+1;++r) {
        if(gcd(r,s)!=1) continue;
        for(Int l=0;l<8;++l) at_vertex(l*s,r,s,0);
        if(r==0) continue;
        for(Int u=1;u+s<top+1;++u) {
            Int rem=(s-(u*r)%s)%s;
            if(u+s+1+(rem+(u+s)*r-1)/s>top+1) break;
            for(Int l=0;l<8;++l) at_vertex(l*s+rem,r,s,u);
        }
    }
    cout<<"q patterns negative_bound candidates evaluated valid largest_m\n";
    Row all;
    for(int q=4;q<=top;++q) {
        const auto &v=results[q];
        cout<<q<<" "<<v.patterns<<" "<<v.negative<<" "<<v.candidates<<" "
            <<v.tested<<" "<<v.valid<<" "<<v.maximum<<"\n";
        all.patterns+=v.patterns;
        all.negative+=v.negative;
        all.candidates+=v.candidates;
        all.tested+=v.tested;
        all.valid+=v.valid;
        all.maximum=max(all.maximum,v.maximum);
    }
    cout<<"all "<<all.patterns<<" "<<all.negative<<" "<<all.candidates<<" "
        <<all.tested<<" "<<all.valid<<" "<<all.maximum<<"\n";
    cout<<"d candidates valid\n";
    for(int d=1;d<=6;++d) cout<<d<<" "<<cand_gap[d]<<" "<<valid_gap[d]<<"\n";
    cout<<"sum_L sum_D sum_E min_E max_c\n";
    cout<<totL<<" "<<totD<<" "<<totE<<" "<<minimumE<<" "<<highest<<"\n";
    cout<<"No negative eligible tuple.\n";
}
