// Standalone necessary bound for adjoining a second layer to an existing
// induced union of paths. This uses graph labels directly, not folded masks.
// Include after partner.cpp or its accelerated equivalent, for Mask and ensure.
namespace ext {
using namespace std;
using ind::Mask;
using ind::Word;
using ind::ensure;
using ind::pop;
struct Set {
    Mask bits[2]={};
    bool has(int x)const{return (bits[x/128]>>(x%128))&1;}
    void add(int x){bits[x/128]|=Mask(1)<<(x%128);}
    int count()const{return ind::size128(bits[0])+ind::size128(bits[1]);}
};
struct Result {
    int maximum=-1;
    int rawMin[3]={999,999,999},byP[3]={-1,-1,-1};
    int considered=0,independent=0,consistent=0;
};
struct Bound {
    Set layer;
    int dim,N;
    int component[256]={},mass[257]={},degree[256]={};
    int number=0,v=0,edges=0,isolated=0;
    vector<int> tips;
    explicit Bound(Set s,int n=8):layer(s),dim(n),N(1<<n) {
        for(int x=0;x<N;x++)if(s.has(x)){
            ++v;
            for(int i=0;i<dim;i++)degree[x]+=s.has(x^(1<<i));
            ensure(degree[x]<=2,"not a path forest");
            if(!degree[x])isolated++;
            if(degree[x]==1)tips.push_back(x);
            edges+=degree[x];
        }
        edges/=2;
        for(int x=0;x<N;x++)if(s.has(x)&&!component[x]){
            ++number;
            int stack[256],k=0;
            stack[k++]=x;component[x]=number;
            while(k){
                int y=stack[--k];mass[number]++;
                for(int i=0;i<dim;i++){
                    int z=y^(1<<i);
                    if(s.has(z)&&!component[z]){component[z]=number;stack[k++]=z;}
                }
            }
        }
        ensure(v-edges==number,"cycle in first layer");
        ensure(number<=32,"review scope limits crossing slots to 64");
    }
    // Any isolate in this layer of a longer path uses one crossing and
    // one global endpoint. Each degree-one vertex must cross unless it is
    // itself a global endpoint. Omit zero, one or two distinct ordinary
    // tips. No complete layer component may have both tips omitted.
    Result analyze(const Set* actualOther=nullptr)const{
        Result result;
        if(!v||isolated>2)return result;
        auto choose=[&](int omit1,int omit2){
            int p=isolated+(omit1>=0)+(omit2>=0);
            if(p>2)return;
            if(omit2>=0 && component[omit1]==component[omit2])return;
            int j[256]={},count=0;
            for(int x=0;x<N;x++)if(layer.has(x)){
                bool chosen=degree[x]<=1 && x!=omit1 && x!=omit2;
                if(actualOther && chosen!=actualOther->has(x))return;
                if(chosen)j[x]=++count;
            }
            if(!count)return;
            ensure(count==2*number-p,"crossing count");
            ++result.considered;
            for(int x=0;x<N;x++)if(j[x])for(int i=0;i<dim;i++)if(j[x^(1<<i)])return;
            ++result.independent;
            // For vertices outside S, classify the number of neighbours
            // in J. Doubles using one path component would make a cycle.
            int hits[256]={},src1[256]={},src2[256]={};
            int colorCross[2]={},touched=0;
            Word inc[256]={},validSource[2]={};
            bool reachable[256]={};
            int queue[256],head=0,tail=0;
            for(int x=0;x<N;x++){
                int c=pop(x)&1;
                if(j[x])colorCross[c]++;
                if(layer.has(x))continue;
                for(int i=0;i<dim;i++){
                    int y=x^(1<<i);
                    if(!j[y])continue;
                    inc[x]|=Word(1)<<(j[y]-1);
                    if(!hits[x])src1[x]=y;else src2[x]=y;
                    hits[x]++;
                }
                if(hits[x])touched++;
                if(hits[x]==2 && component[src1[x]]==component[src2[x]])hits[x]=3;
                if(hits[x]==1){queue[tail++]=x;reachable[x]=true;}
                if(hits[x]==1||hits[x]==2)validSource[1-c]|=inc[x];
            }
            result.rawMin[p]=min(result.rawMin[p],touched-count);
            // A free vertex must connect to S along the path. Its first
            // encounter with a neighbour of J must be singly touched,
            // since a double has both available slots filled already.
            while(head<tail){
                int x=queue[head++];
                for(int d=0;d<dim;d++){
                    int y=x^(1<<d);
                    if(!layer.has(y)&&hits[y]<=1&&!reachable[y]){
                        queue[tail++]=y;reachable[y]=true;
                    }
                }
            }
            int strong[2]={},weak[2]={},contacts[2]={};
            Word sources[2]={},productive[2]={};
            for(int x=0;x<N;x++)if(!layer.has(x)){
                int c=pop(x)&1;
                if(hits[x]==2){contacts[c]++;continue;}
                if(!reachable[x])continue;
                int degreeH=0;
                for(int i=0;i<dim;i++)degreeH+=reachable[x^(1<<i)];
                if(!hits[x]){
                    if(degreeH>=2)strong[c]++;
                    if(degreeH==1)weak[c]++;
                }else{
                    contacts[c]++;
                    sources[c]|=inc[x];
                    if(degreeH>0)productive[c]|=inc[x];
                }
            }
            int zero[2],crossSlots=0,support=10000;
            for(int c=0;c<2;c++){
                zero[c]=colorCross[c]-pop(validSource[c]);
                crossSlots+=pop(validSource[c]);
                support=min(support,2*strong[c]+weak[c]+pop(productive[c]));
            }
            // Let h be the number of edges in the unknown layer. If it has
            // r_c global endpoints and k_c crossings on colour c, its size
            // on that colour is exactly (h + k_c + r_c)/2. Compute an upper
            // bound on h for each of the at most three endpoint assignments.
            int otherEnds=2-p;
            for(int split=0;split<=otherEnds;split++){
                int r[2]={split,otherEnds-split};
                if(r[0]<zero[0]||r[1]<zero[1])continue;
                int h=support+crossSlots;
                for(int c=0;c<2;c++){
                    int allowance=r[c]-zero[c],possible=0;
                    // An unproductive retained single consumes an endpoint.
                    // Deduct it before bounding the number of weak free
                    // vertices. Any other retained single uses a distinct
                    // productive source. A double costs two crossing slots.
                    for(int spent=0;spent<=allowance;spent++){
                        int single=min(pop(sources[c]),pop(productive[c])+spent);
                        int contactLimit=min(contacts[c],(pop(validSource[1-c])+single)/2);
                        int freeLimit=strong[c]+min(weak[c],allowance-spent);
                        possible=max(possible,colorCross[c]+contactLimit+freeLimit);
                    }
                    h=min(h,2*possible-colorCross[c]-r[c]);
                }
                if(h<0)continue;
                h-=(h+colorCross[0]+r[0])&1;
                if(h<0)continue;
                int sizeUpper=h+number+1-p;
                result.maximum=max(result.maximum,sizeUpper);
                result.byP[p]=max(result.byP[p],sizeUpper);
                result.consistent++;
            }
        };
        choose(-1,-1);
        if(isolated<2)for(int x:tips){
            choose(x,-1);
            if(!isolated)for(int y:tips)if(y>x)choose(x,y);
        }
        return result;
    }
};
}
