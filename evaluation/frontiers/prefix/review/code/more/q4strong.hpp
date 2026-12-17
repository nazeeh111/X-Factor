// Bounds on the cardinality and number of edges away from the three
// weakest axes. Evaluate eight labelled faces with their exact local
// prescribed intersections. The caller has ordered the axes already.
namespace local {
struct Rule {
    uint64_t profile=0;
    unsigned short possible[3]{};
    unsigned short may[3]{},must[3]{},fresh[3]{};
};
struct Face {
    Rule entries[256];
    unsigned mask;
    static int compress(unsigned word,unsigned mask){
        int r=0,bit=1;
        for(unsigned v=mask;v;v&=v-1,bit*=2)if(v&-v&word)r|=bit;
        return r;
    }
};
struct Template {
    int maxV=0;
    int cost[5]={255,255,255,255,255};
    unsigned open[9]={},may[9]={},absent[9]={},fresh[9]={};
};
int q4degs[65536],q4edges[65536];
vector<int> localMasks;
vector<Face*> all;
void setup(){
    all.assign(65536,nullptr);
    for(int b=0;b<65536;b++){
        if(!q4.ok(b))continue;
        localMasks.push_back(b);q4edges[b]=q4.count(b);
        int seen=0,twice=0;
        for(int i=0;i<4;i++){int n=q4.flip(b,i);twice|=seen&n;seen|=n;}
        q4degs[b]=twice; // one-or-more computed from the four neighbours when needed
    }
}
Face* build(unsigned a){
    if(all[a])return all[a];
    auto* data=new Face();all[a]=data;data->mask=a;
    Template bounds[256];
    for(int b:localMasks){
        unsigned j=a&b;
        if((j&(q4degs[a]|q4degs[b]))||q4edges[j])continue;
        if(j && !q5.ok(M(a)|(M(b)<<16)))continue;
        int k=Face::compress(j,a);
        auto& row=bounds[k];
        int n=pop(b);row.maxV=max(row.maxV,n);
        for(int r=0;r<5;r++)row.cost[r]=min(row.cost[r],q4edges[b]+(r+1)*(8-n));
        unsigned contact=0;
        for(int i=0;i<4;i++)contact|=q4.flip(b,i);
        row.open[n]|=b&~(q4degs[b]|(j&contact));
        row.may[n]|=b;row.absent[n]|=(65535^b);row.fresh[n]|=b&~(j|contact);
    }
    for(unsigned v=0;v<(1u<<pop(a));v++){
        auto& row=bounds[v];
        auto& out=data->entries[v];
        out.profile=row.maxV;
        for(int r=0;r<5;r++)out.profile|=Word(min(63,row.cost[r]))<<(8+9*r);
        unsigned live=0,may=0,absent=0,fresh=0;
        for(int s=0;s<=2;s++){
            if(row.maxV>=s){
                int n=row.maxV-s;
                live|=row.open[n];may|=row.may[n];absent|=row.absent[n];fresh|=row.fresh[n];
            }
            out.may[s]=may;out.must[s]=may&~absent;out.fresh[s]=fresh;
            out.possible[s]=live;
        }
    }
    return data;
}
struct Local {
    Rule* rules[8];
    Word place[2][64]{};
    int widths[3];
    int spare,least;
    void prepare(Mask a,const int* dir){
        for(int f=0;f<8;f++){
            unsigned sub=0;
            for(int x=0;x<16;x++)sub|=unsigned((a>>(f+8*x))&1)<<x;
            ensure(pop(sub)<=8,"Q4 order");
            int slot=8*f;
            for(unsigned r=sub;r;r&=r-1){
                int label=f+8*__builtin_ctz(r);
                place[pop(label)&1][label/2]=bit(slot++);
            }
            rules[f]=build(sub)->entries;
        }
        for(int j=0;j<3;j++)widths[j]=dir[j];
    }
    Word pack(int c,Word j)const{
        Word x=0;
        for(;j;j&=j-1)x|=place[c][__builtin_ctzll(j)];
        return x;
    }
    bool allows(Word x,int t,int e,int b){
        Word data=0;
        for(int i=0;i<8;i++)data+=rules[i][(x>>(8*i))&255].profile;
        spare=int(data&255)-b;
        if(spare<0)return false;
        int required=0;
        for(int j=0;j<3;j++)required+=max(0,t-widths[j]);
        least=required;
        for(int r=0;r<5;r++)least=max(least,required+int((data>>(8+9*r))&511)-(64-b)*(r+1));
        if(least>e)return false;
        if(spare<=2){
            unsigned u[8];for(int i=0;i<8;i++)u[i]=rules[i][(x>>(8*i))&255].possible[spare];
            for(int j=0;j<3;j++){
                int v=widths[j];
                for(int i=0;i<8;i++)if(!(i&(1<<j)))v+=pop(u[i]&u[i^(1<<j)]);
                if(v<t)return false;
            }
        }
        return true;
    }
};
}
