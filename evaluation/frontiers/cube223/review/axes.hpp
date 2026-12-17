// Supplemental independent projection bound. This header is included
// inside namespace ind by the accelerated variant of the opposite search.
// Entries count an upper bound on edges in an induced linear forest on a
// subset of the mask. They never search over subsets, nor consult A.
unsigned char upper3[256],upper4[65536];
int componentBound(int mask,int dim) {
    int remaining=mask,total=0;
    while(remaining){
        int pending=remaining&-remaining;
        remaining^=pending;
        int nodes=0,twice=0,inc[2]={};
        bool high=false;
        while(pending){
            int x=__builtin_ctz(pending);pending&=pending-1;
            int near=0;
            for(int i=0;i<dim;i++)near|=1<<(x^(1<<i));
            int d=__builtin_popcount(near&mask);
            int parity=__builtin_popcount(x)%2;
            inc[parity]+=min(2,d);
            high|=d>2;
            twice+=d;nodes++;
            pending|=remaining&near;
            remaining&=~near;
        }
        // A connected non-path needs at least one deletion. The surviving
        // forest has at most its vertex count minus one edge if nonempty.
        int loss=int(high||twice>2*(nodes-1));
        total+=min({nodes-1-loss,inc[0],inc[1]});
    }
    return total;
}
struct Projection {
    int subset=0,r=0,count=0;
    Mask zone[4]={};
    int shift[4]={};
    int bound(Mask h,int dim) const {
        for(int j=0;j<count;j++){
            Mask d=(h^(h>>shift[j]))&zone[j];
            h^=d^(d<<shift[j]);
        }
        int m=0;
        if(r==3){
            for(int i=0;i<(1<<dim);i+=8)m+=upper3[int((h>>i)&255)];
        }else{
            for(int i=0;i<(1<<dim);i+=16)m+=upper4[int((h>>i)&65535)];
        }
        return m;
    }
};
vector<Projection> projections;
void initializeAxes(){
    Mask side[7]={};
    for(int x=0;x<128;x++)for(int i=0;i<7;i++)if(x&(1<<i))side[i]|=Mask(1)<<x;
    for(int s=0;s<256;s++)upper3[s]=componentBound(s,3);
    for(int s=0;s<65536;s++)upper4[s]=componentBound(s,4);
    for(int axes=1;axes<128;axes++){
        int r=__builtin_popcount(axes);
        if(r!=3&&r!=4)continue;
        Projection p;p.subset=axes;p.r=r;
        int small=(1<<r)-1,drop=small&~axes,add=axes&~small;
        while(drop){
            int i=__builtin_ctz(drop),j=__builtin_ctz(add);
            drop&=drop-1;add&=add-1;
            p.zone[p.count]=side[i]&~side[j];
            p.shift[p.count]=(1<<j)-(1<<i);
            p.count++;
        }
        ensure(!add,"projection axes");
        projections.push_back(p);
    }
    ensure(projections.size()==70,"projection count");
}
// Use all 3- and 4-axis sets. Each gives (r-1)t <= s + sum_F D(F)
// where s is the edge count of A in those axes and D(F) is the component
// bound applied to H restricted to F. H is supplied in original label order.
int projectionLimit(Mask source,int dim,int hi,int lo,const int counts[7]){
    int sum[128]={};
    for(int k=1;k<(1<<dim);k++)sum[k]=sum[k&(k-1)]+counts[__builtin_ctz(k)];
    for(const auto& p:projections){
        if(p.subset>=(1<<dim))break;
        if((p.r-1)*hi<=sum[p.subset])continue;
        int x=p.bound(~source,dim);
        hi=min(hi,(x+sum[p.subset])/(p.r-1));
        if(hi<lo)return -1;
    }
    return hi;
}
