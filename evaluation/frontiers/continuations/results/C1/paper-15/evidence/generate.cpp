// Build with the supplied reference enumerator. The modifications below
// concern only the screening floor and what to save.
#include <ctime>
#include <fstream>
#include <string>
#define main reference_not_called
#include "../support/frontiers/cube/verify.cpp"
#undef main
namespace {
constexpr int goal=101;
int fmax(int d,int t,int e) {
    int b=50+d;
    int f=min(b-1,b-(t+1)/2);
    if (d==7) f=min(f,e);
    return f;
}
bool feasible(int d,int t,int e) {
    int f=fmax(d,t,e);
    return e+f>=max(goal-t,7*t) && 2*e+t<=2*(64-d);
}
int widths(std::array<int,7> c,int d,int e){
    std::sort(c.begin(),c.end());
    int top=split_cap(c,d,14), mask=0;
    for(int t=0;t<=top;++t) if(feasible(d,t,e)) mask|=1<<t;
    return mask;
}
int floorE(int d){
    for(int e=0;e<=48;++e) for(int t=0;t<=14;++t)
        if(feasible(d,t,e)) return e;
    return 49;
}
struct ExactSeven {
    U L;
    int h, d, u, max_u, eL, eMin;
    array<int,6> a;
    U const* nb=adj[6];

    void finish(U R) {
        array<int,7> counts;
        int e=u;
        for (int i=0;i<6;++i) {
            counts[i]=a[i]+edges(R,i);
            if (counts[i]<u) return;
            e+=counts[i];
        }
        if (e<eMin) return;
        counts[6]=u; if (!widths(counts,d,e)) return;
        W S=L|(W(R)<<64), inner;
        if (!forest(S,full_adj,inner)) return;
        require(e<=48,"Q7 dense edge cap");
        ++masks[d];
        candidates[d].insert(normal<W,7>(S));
    }

    // R is still too large by k. Only elements of del can be removed.
    void thin(U R,U del,int k) {
        if (size(del)<k) return;
        if (!k) { finish(R); return; }
        int e=u+eL;
        for (int i=0;i<6;++i) {
            int c=edges(R,i);
            if (a[i]+c<u) return;
            e+=c;
        }
        if (e<eMin) return;
        for (U z=R;z;z&=z-1) {
            U ns=nb[first(z)] & R;
            if (size(ns)<3) continue;
            U bad=z&-z;
            for (int i=0;i<3;++i) { bad|=ns&-ns; ns&=ns-1; }
            // A three-leaf star has to lose a vertex. Branch on the first loss.
            for (U y=bad&del;y;y&=y-1) {
                U x=y&-y;
                del^=x;
                thin(R^x,del,k-1);
            }
            return;
        }
        // No branch is forced. Enumerate all remaining deletions in order.
        while (size(del)>=k) {
            U x=del&-del;
            del^=x;
            if (e-size(nb[first(x)]&R)>=eMin) thin(R^x,del,k-1);
        }
    }

    // At a crossing R can retain at most one internal neighbor.
    void contacts(U j,U pending,U holes,U keep) {
        if (size(holes)>d+u) return;
        if (!pending) {
            thin((~L^holes)|j,~(L|holes|keep),d+u-size(holes));
            return;
        }
        U rest=pending&(pending-1);
        U ns=nb[first(pending)] & ~(L|holes);
        if (ns&keep) {
            if (size(ns&keep)==1) contacts(j,rest,holes|(ns&~keep),keep);
            return;
        }
        contacts(j,rest,holes|ns,keep);
        for (U y=ns;y;y&=y-1) {
            U x=y&-y;
            contacts(j,rest,holes|(ns^x),keep|x);
        }
    }

    void choose(U j,U pool,U neighbors) {
        int m=size(j);
        if (size(neighbors)>d+max_u+m) return;
        if (eL+m+max6[32-d+h]>=eMin && size(neighbors)<=d+2*m) {
            u=m;
            contacts(j,j,0,0);
        }
        if (m>=max_u) return;
        while (pool) {
            U x=pool&-pool, ns=nb[first(x)];
            pool^=x;
            choose(j|x,pool&~ns,neighbors|(ns&~L));
        }
    }

    void run(U s,int deficit) {
        L=s;
        h=32-size(L);
        d=deficit;
        eL=0;
        for (int i=0;i<6;++i) { a[i]=edges(L,i); eL+=a[i]; }
        require(std::is_sorted(a.begin(),a.end()),"coordinate order");
        max_u=split_cap(a,h,(eL+max6[32-d+h])/6);
        eMin=floorE(d);
        U inner;
        require(forest(L,nb,inner),"Q6 representative");
        if (eL+max_u+max6[32-d+h]>=eMin) choose(0,L^inner,0);
    }
};
}
int main(int argc,char** argv) {
    if(argc!=4) return 1;
    int start=std::stoi(argv[1]),end=std::stoi(argv[2]),cap=std::stoi(argv[3]);
    require(57<=end && end<=start && start<=64,"range");
    init();
    catalog();
    ExactSeven gen;
    for(int a=start;a>=end;--a) {
        int d=64-a;
        for(int v=32;2*(32-v)<=d;--v) {
            int n=0;
            for(U L:six[v]) {
                gen.run(L,d);
                if(clock()>cap*double(CLOCKS_PER_SEC)){
                    cout<<"STOP "<<a<<" v="<<v<<" Lindex="<<n<<" orbits="<<candidates[d].size()<<std::endl;
                    return 2;
                }
                ++n;
            }
        }
        std::ofstream file("build/size"+std::to_string(a)+".txt");
        U pairs=0;
        for (W A:candidates[d]) {
            int e=0; array<int,7> c;
            for(int i=0;i<7;++i) {c[i]=edges(A,i);e+=c[i];}
            int w=widths(c,d,e); require(w!=0,"orbit");
            pairs+=size(U(w));
            file<<U(A)<<" "<<U(A>>64)<<" "<<w<<"\n";
        }
        file.close();
        require(bool(file),"output");
        cout<<"a="<<a<<" floor="<<floorE(d)<<" hits="<<masks[d]<<" orbits="<<candidates[d].size()<<" widths="<<pairs<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
    }
}
