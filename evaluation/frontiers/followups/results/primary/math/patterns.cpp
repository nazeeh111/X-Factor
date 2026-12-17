// An independent small-depth check. Generate all *subsets* of possible
// distinct row lengths instead of following the report's floor tree.
// Use direct shifts of integer generating series at fixed b.
#define main integer_verify_main
#include "independent.cpp"
#undef main
int main() {
    const Z scale=720720; // lcm(1,...,16)
    for(int q=4;q<=15;q++) {
        const int Q=q+1;
        int patterns=0,candidates=0,mmax=0;
        Z primitiveOrNot=0;
        Totals totals;
        for(unsigned mask=1;mask<(1u<<Q);mask++) {
            vector<int> sizes;
            for(int length=Q;length;length--) if((mask>>(length-1))&1u)sizes.push_back(length);
            int K=int(sizes.size());
            if(K<2)continue;
            // With lambda=(rho+dQ)/a and y=b/a, a real realization has
            // L_j <= lambda+j y < L_j+1, and lambda+K y >= Q.
            // Project to lambda by all lower vs upper constraints on y.
            auto l=[&](int j){return Q-(j==K?0:sizes[j]);};
            Z lower=scale*l(0), upper=lower+scale;
            for(int i=1;i<=K&&lower<upper;i++)for(int j=1;j<i;j++) {
                upper=min(upper,(i*(l(j)+1)-j*l(i))*(scale/(i-j)));
                if(i!=K) lower=max(lower,(i*l(j)-j*(l(i)+1))*(scale/(i-j)));
            }
            if(lower>=upper)continue;
            patterns++;
            // Forward minimum over exact row lengths of the kept prefix.
            int huge=10000000;
            vector<int> prev(Q+1,huge);
            prev[Q]=0;
            for(int j=0;j<K;j++) {
                vector<int> next(Q+1,huge);
                int contribution=0;
                for(int kept=0;kept<=sizes[j];kept++) {
                    if(kept+j>=2) for(int old=kept;old<=Q;old++)
                        if(prev[old]!=huge) next[kept]=min(next[kept],prev[old]+contribution);
                    contribution+=3*(sizes[j]-kept-1)-q;
                }
                prev.swap(next);
            }
            int F=*min_element(prev.begin(),prev.end());
            if(F>=0)continue;
            assert(lower>0);
            candidates++;
            for(int d=1;d<=6;d++) {
                int cap=int((d*Q-F-1)*scale/lower-d);
                mmax=max(mmax,cap);
                for(int m=3;m<=cap;m++) {
                    int a=m+d;
                    int rhoMax=min({m-1,-1-F,int((upper*a-1)/scale)-d*Q});
                    int rhoMin=max(0,int((lower*a+scale-1)/scale)-d*Q);
                    if(rhoMin>rhoMax)continue;
                    int begin=max(a+1,(Q*m-rhoMax+K-1)/K),end=q*m-1-rhoMin;
                    for(int j=1;j<K;j++)
                        end=min(end,((l(j)+1)*a-d*Q-rhoMin-1)/j);
                    if(end<begin)continue;
                    Series base,G;
                    base.init(Q*m);base.extend(m);
                    bool primitive=!base.at(a);
                    base.extend(a);
                    for(int b=begin;b<=end;b++) {
                        int lo=max(rhoMin,Q*m-K*b),hi=min(rhoMax,q*m-1-b);
                        for(int j=1;j<K;j++) {
                            int threshold=l(j)*a-j*b-d*Q;
                            lo=max(lo,threshold);hi=min(hi,threshold+a-1);
                        }
                        if(lo>hi)continue;
                        primitiveOrNot+=hi-lo+1;
                        if(!primitive||base.at(b))continue;
                        G=base;G.extend(b);
                        interval(G,m,a,b,q*m-hi,q*m-lo,totals);
                    }
                }
            }
        }
        cout<<q<<" patterns "<<patterns<<" negative "<<candidates<<" mmax "<<mmax<<" tested "<<primitiveOrNot<<" valid "<<totals.n<<" min "<<totals.lowE<<endl;
    }
}
