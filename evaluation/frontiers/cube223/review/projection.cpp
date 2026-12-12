#include "fast_partner.cpp"
namespace ind {
void checkFaces(){
    for(int n:{3,4}){
        int N=1<<(1<<n),strict=0;
        vector<int> oracle(N,-1);
        for(int s=0;s<N;s++){
            Graph g;
            if(g.inspect(s,0,n))oracle[s]=g.edges;
        }
        long long submasks=0;
        for(int s=0;s<N;s++){
            int best=0;
            for(int subset=s;;subset=(subset-1)&s){
                best=max(best,oracle[subset]);
                submasks++;
                if(!subset)break;
            }
            int cap=n==3?upper3[s]:upper4[s];
            ensure(best<=cap,"bad component projection");
            strict+=best<cap;
        }
        cout<<"Q"<<n<<" masks="<<N<<" submask scans="<<submasks
            <<" component cap exceeds actual maximum on "<<strict<<" masks"<<endl;
    }
}
void permutations(){
    unsigned long long state=53457;
    auto next=[&](){state^=state<<13;state^=state>>7;state^=state<<17;return state;};
    long long comparisons=0;
    for(int dim=3;dim<=7;dim++)for(auto& p:projections){
        if(p.subset>=(1<<dim))continue;
        for(int trial=0;trial<70;trial++){
            Mask h=Mask(next())|(Mask(next())<<64);
            if(dim<7)h&=(Mask(1)<<(1<<dim))-1;
            int buckets[16]={};
            for(int v=0;v<(1<<dim);v++)if(h&(Mask(1)<<v)){
                int face=0,index=0;
                for(int d=0;d<dim;d++){
                    if((1<<d)&p.subset)index=2*index+((v>>d)&1);
                    else face=2*face+((v>>d)&1);
                }
                buckets[face]|=1<<index;
            }
            int expected=0;
            for(int b:buckets)expected+=p.r==3?upper3[b]:upper4[b];
            ensure(expected==p.bound(h,dim),"bad mask permutation");
            comparisons++;
        }
    }
    cout<<"Face extraction agrees for "<<comparisons<<" masks and axis choices"<<endl;
    Mask example=Mask(10838310072977746069ULL)|(Mask(1614938036881687906ULL)<<64);
    int d[7]={};
    Pair A=decompose(example);
    for(int i=0;i<7;i++)d[i]=pop(A[0]&along(A[1],i));
    cout<<"Earlier four-face example permits width at most "<<projectionLimit(example,7,14,0,d)<<" by the component cap"<<endl;
}
// Start with the earlier 191-edge construction from cube/controls.py.
// Check every induced 8-layer and each possible split. The recovery
// checks use the direct search only where the lower split is minimum.
void path(){
    const string word=
    "0120314506210650263143210350236210623607406326012632064830263153"
    "2631203623402362016236075063260126320652362013412013261021562102"
    "630210674601206320126048162013512013261021462102630210675601206";
    vector<int> path{0};
    for(char c:word){
        int x=path.back()^(1<<(c-'0'));
        for(int i=0;i+1<int(path.size());i++)ensure(pop(x^path[i])>=2,"chord or repeat");
        path.push_back(x);
    }
    ensure(path.size()==192,"path length");
    int layers=0,splits=0,least=0,examined=0;
    for(int fixed=0;fixed<9;fixed++)for(int value=0;value<2;value++){
        int width=100,frequency[8]={};
        for(int cut=0;cut<9;cut++)if(cut!=fixed){
            Mask m[2]={};
            for(int x:path)if((x>>fixed&1)==value){
                int k=0;
                for(int i=0;i<9;i++)if(i!=cut&&i!=fixed)k=2*k+((x>>i)&1);
                m[(x>>cut)&1]|=Mask(1)<<k;
            }
            Graph g;
            ensure(g.inspect(m[0],m[1],7)&&g.small<=2,"invalid small-component conclusion");
            if(width==100){
                width=*min_element(g.uses,g.uses+8);
                copy(g.uses,g.uses+8,frequency);
            }
            ensure(*min_element(g.uses,g.uses+8)==width,"path layers disagree");
            splits++;
            if(width!=g.uses[7])continue;
            least++;
            if(size128(m[0])<size128(m[1]))swap(m[0],m[1]);
            int d[7]={};
            Pair u=decompose(m[0]);
            for(int i=0;i<7;i++)d[i]=pop(u[0]&along(u[1],i));
            ensure(projectionLimit(m[0],7,14,0,d)>=width,"excluded genuine path layer");
            if(width==2&&g.vertices>=97&&size128(m[0])>=50&&g.edges>=93){
                Partner p;p.exact=true;p.witness=m[1];
                ensure(p.run(m[0],g.vertices,g.edges,g.small,1<<width)&&p.answer==m[1],"path recovery failed");
                examined++;
            }
        }
        cout<<"Q8 side bit="<<fixed<<" value="<<value<<" minimum="<<width<<" counts";
        for(int n:frequency)cout<<" "<<n;
        cout<<endl;
        layers++;
    }
    cout<<"Checked 191 edges, layers="<<layers<<" directional splits="<<splits<<" least="<<least
        <<" exact recoveries="<<examined<<endl;
}
}
int main(){ind::setup();ind::initializeAxes();ind::checkFaces();ind::permutations();ind::path();}
