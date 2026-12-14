// Audit the first order bound using explicit eight-bit labels and actual
// omitted tips. Check the row packing for both parities after changing axes.
#define TILE_LIBRARY
#include "more/blocks.cpp"
#undef TILE_LIBRARY

namespace raw {
using namespace tile;
struct Input {
    bool inside[256]={};
    int degree[256]={};
    int components=0,isolates=0;
    vector<int> tips;
    Mask part[2]={};
    int best=-1;
    int tried=0;
    void add(int x){
        ensure(0<=x&&x<256&&!inside[x],"bad input");
        inside[x]=true;
        part[x/128]|=Mask(1)<<(x%128);
    }
    void probe(int i,int j){
        bool active[256]={},live[256]={},single[256]={};
        int p=isolates+(i>=0)+(j>=0),k[2]={},available[2]={},contacts[2]={};
        for(int x=0;x<256;x++)if(inside[x]&&degree[x]<=1&&x!=i&&x!=j){
            active[x]=true;k[pop(x)%2]++;
        }
        for(int y=0;y<256;y++)if(!inside[y]){
            int count=0,labels[8];
            for(int d=0;d<8;d++){
                int v=y^(1<<d);
                if(active[v])labels[count++]=v;
            }
            if(!count)++available[pop(y)%2];
            if(count==1||count==2){
                ++contacts[pop(y)%2];
                for(int z=0;z<count;z++)live[labels[z]]=true;
                if(count==1)single[labels[0]]=true;
            }
        }
        for(int c=0;c<2;c++){
            int a=0,b=0;
            for(int x=0;x<256;x++)if(pop(x)%2!=c){a+=live[x];b+=single[x];}
            available[c]+=min(contacts[c],(a+b)/2);
        }
        int order=available[0]+available[1]+k[0]+k[1];
        for(int c=0;c<2;c++)order=min(order,2*available[c]+k[c]+components+1-p);
        best=max(best,order);++tried;
    }
    void test(int expected){
        int total=0;
        for(int x=0;x<256;x++)if(inside[x]){
            for(int d=0;d<8;d++)degree[x]+=inside[x^(1<<d)];
            ensure(degree[x]<=2,"input overload");
            if(degree[x]==0)isolates++;
            if(degree[x]==1)tips.push_back(x);
            total+=2-degree[x];
        }
        components=total/2;
        Graph g;
        ensure(g.inspect(part[0],part[1],7)&&g.vertices-g.edges==components&&g.small<=2,"input shape");
        probe(-1,-1);
        for(int i:tips)if(isolates<2){
            probe(i,-1);
            if(!isolates)for(int j:tips)if(i<j)probe(i,j);
        }
        ensure(best>=expected,"actual opposite size lost");

        // Fill the row fields directly from degrees, ignoring every table
        // used by the search to accumulate them at a partial assignment.
        Search::State state{};
        U a[8]={},twice[8]={},once[8]={};
        for(int x=0;x<256;x++)if(inside[x]){
            int f=x%8;U label=1u<<((x%128)/8);
            if(x<128){
                int d=degree[x]-inside[x+128];
                a[f]|=label;
                if(d>=1)once[f]|=label;
                if(d==2)twice[f]|=label;
            }else{
                state.mask[f]|=label;
                if(degree[x]>=1)state.once[f]|=label;
                if(degree[x]==2)state.full[f]|=label;
            }
        }
        filter::Profile row,index;
        row.fromRows(state,a,twice,once);
        index.labels(part[0],part[1]);
        ensure(row.groups==components&&row.isolated==isolates,"component count");
        for(int c=0;c<2;c++)
            ensure(row.h[c]==index.h[c]&&row.j[c]==index.j[c]&&row.iso[c]==index.iso[c],"row disagreement");
        for(int x=0;x<256;x++){
            int c=pop(x)%2;
            Mask id=Mask(1)<<(x/2);
            ensure(bool(row.h[c]&id)==!inside[x],"occupancy");
            ensure(bool(row.j[c]&id)==(inside[x]&&degree[x]<=1),"tips");
            ensure(bool(row.iso[c]&id)==(inside[x]&&degree[x]==0),"isolated");
        }
        ensure(row.bound(best)==best&&index.bound(best)==best,"omission bound");
        ensure(row.bound(109)>=best&&index.bound(109)>=best,"premature rejection");
        ext::Bound actual(ext::Set{{part[0],part[1]}});
        if(components<=14){
            auto answer=projected::Fast(actual).run();
            ensure(answer.maximum>=expected&&answer.maximum<=best,"second bound");
        }
    }
};
int mainTest(){
    init();
    int jobs=0,choices=0;
    auto exercise=[&](const vector<int>& labels,int expected){
        int original=-1;
        for(int k=0;k<8;k++){
            Input test;
            for(int x:labels){
                int image=((x<<k)|(x>>(8-k)))&255;
                test.add(image^((73*k)&255));
            }
            test.test(expected);
            if(!k)original=test.best;
            ensure(test.best==original,"not invariant under a cube automorphism");
            ++jobs;choices+=test.tried;
        }
    };
    const Word fixtures[3][4]={
        {10838359358483032470ULL,115902218922390ULL,7608384069219805590ULL,7608434193246819945ULL},
        {7608433999976240745ULL,42363729520170601ULL,10838218724073826688ULL,7523660198235761046ULL},
        {7393105642792587369ULL,1854422620989801ULL,11053638430916962454ULL,38669143572584086ULL}
    };
    int bounds[]={91,91,106};
    for(int i=0;i<3;i++){
        vector<int> labels;
        for(int x=0;x<256;x++)if(fixtures[i][x/64]&(Word(1)<<(x%64)))labels.push_back(x);
        exercise(labels,bounds[i]);
    }
    const string turns=
        "0120314506210650263143210350236210623607406326012632064830263153"
        "2631203623402362016236075063260126320652362013412013261021562102"
        "630210674601206320126048162013512013261021462102630210675601206";
    vector<int> path={0};
    for(char c:turns)path.push_back(path.back()^(1<<(c-'0')));
    ensure(path.size()==192,"construction length");
    for(int i=0;i<192;i++)for(int j=0;j<i;j++)
        ensure(pop(path[i]^path[j])>=(i-j==1?1:2),"construction chord");
    for(int d=0;d<9;d++)for(int side=0;side<2;side++){
        vector<int> labels;
        for(int x:path)if(((x>>d)&1)==side)
            labels.push_back((x&((1<<d)-1))|((x>>(d+1))<<d));
        exercise(labels,192-int(labels.size()));
    }
    ensure(jobs==168&&choices>jobs,"missing fixture");
    cout<<"Direct order checks="<<jobs<<" omission sets="<<choices<<endl;
    return 0;
}
}
int main(){return raw::mainTest();}
