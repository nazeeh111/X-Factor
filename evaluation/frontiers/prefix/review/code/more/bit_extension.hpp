// Second implementation of the opposite-side capacity calculation.
// The parity of an 8-cube vertex and its seven high bits identify it.
// Omissions of up to two endpoints are factored into separate parity lists.
namespace projected {
using namespace ext;
using ind::size128;
inline Mask unit(int x){return Mask(1)<<x;}
Mask low[7]={};
inline Mask across(Mask s,int i){
    const int h=1<<i;
    return ((s&low[i])<<h)|((s&~low[i])>>h);
}
inline Mask adjacent(Mask s){
    Mask y=s;
    for(int i=0;i<7;i++)y|=across(s,i);
    return y;
}
void setup(){
    for(int x=0;x<128;x++)for(int i=0;i<7;i++)if(!(x&(1<<i)))low[i]|=unit(x);
    for(int x=0;x<256;x++){
        Mask expected=0;
        for(int d=0;d<8;d++)expected|=unit((x^(1<<d))/2);
        ensure(expected==adjacent(unit(x/2)),"bit projection");
    }
}
struct Count {
    Mask once,twice,over;
    explicit Count(Mask x):once(x),twice(0),over(0){
        for(int i=0;i<7;i++){
            Mask n=across(x,i);
            over|=twice&n;twice|=once&n;once|=n;
        }
    }
};
struct Part {
    Mask j,prohibited,free,single;
    int k,m,contacts,sources,omitted,touched;
};
struct Mates {
    Mask pair[14],common[14];
    int count=0;
};
struct Fast {
    const Bound& shape;
    Mask h[2]={~Mask(0),~Mask(0)},stubs[2]={};
    int tips[2][28],n[2]={};
    Mates mates[2];
    vector<Part> records[2][3];
    Result result;
    explicit Fast(const Bound& s):shape(s){
        ensure(s.dim==8&&s.number<=14,"fast scope");
        int first[257];
        fill(first,first+257,-1);
        for(int x=0;x<256;x++)if(s.layer.has(x)){
            int c=pop(x)&1;
            Mask label=unit(x/2);
            h[c]&=~label;
            if(s.degree[x]<=1)stubs[c]|=label;
            if(s.degree[x]!=1)continue;
            tips[c][n[c]++]=x;
            int& y=first[s.component[x]];
            if(y==-1)y=x;
            else if((pop(y)&1)==c){
                int k=mates[c].count++;
                mates[c].pair[k]=label|unit(y/2);
                mates[c].common[k]=adjacent(label)&adjacent(unit(y/2));
            }
        }
    }
    void build(int c,int a=-1,int b=-1){
        int z=c^1;
        if(b>=0&&shape.component[a]==shape.component[b])return;
        Mask j=stubs[c];
        if(a>=0)j^=unit(a/2);
        if(b>=0)j^=unit(b/2);
        Count r(j);
        Mask single=h[z]&r.once&~r.twice;
        Mask two=h[z]&r.twice&~r.over;
        for(int i=0;i<mates[c].count;i++){
            Mask pair=mates[c].pair[i];
            if((pair&j)==pair)two&=~mates[c].common[i];
        }
        int k=size128(j),m=size128(j&adjacent(single|two)),d=size128(j&adjacent(single));
        int omit=(a>=0)+(b>=0);
        records[c][omit].push_back({j,r.once,h[z]&~r.once,single,k,m,size128(single|two),d,
            omit==1?shape.component[a]:0,size128(h[z]&r.once)});
    }
    void combine(const Part& x,const Part& y,int p){
        if((x.omitted&&x.omitted==y.omitted)||x.k+y.k==0)return;
        ++result.considered;
        if(x.prohibited&y.j)return;
        ++result.independent;
        result.rawMin[p]=min(result.rawMin[p],x.touched+y.touched-x.k-y.k);
        const Part* source[2]={&x,&y};
        int z[2]={x.k-x.m,y.k-y.m};
        if(z[0]+z[1]>2-p)return;
        Mask live[2]={y.single,x.single};
        // Every path from a free label to the crossing set first meets
        // a single. Alternate expansions between the two colour classes.
        while(true){
            Mask a=live[0]|(y.free&adjacent(live[1]));
            Mask b=live[1]|(x.free&adjacent(a));
            if(a==live[0]&&b==live[1])break;
            live[0]=a;live[1]=b;
        }
        int supply=10000,limits[2][3]={};
        for(int c=0;c<2;c++){
            const Part& own=*source[c];const Part& opp=*source[1-c];
            Count labels(live[1-c]);
            int strong=size128(opp.free&labels.twice&live[c]);
            int weak=size128(opp.free&labels.once&~labels.twice&live[c]);
            int productive=size128(opp.j&adjacent(opp.single&labels.once));
            supply=min(supply,2*strong+weak+productive);
            for(int r=z[c];r<=2-p;r++){
                int cap=0;
                int unspent=r-z[c];
                for(int singles=0;singles<=unspent;singles++){
                    int possible=min(opp.sources,productive+singles);
                    int q=min(opp.contacts,(opp.m+possible)/2);
                    cap=max(cap,own.k+strong+min(weak,unspent-singles)+q);
                }
                limits[c][r]=2*cap-own.k-r;
            }
        }
        for(int r=z[0];r<=2-p-z[1];r++){
            int second=2-p-r;
            int f=min({x.m+y.m+supply,limits[0][r],limits[1][second]});
            if(f<0)continue;
            if((f+x.k+r)&1)--f;
            if(f<0)continue;
            int limit=f+shape.number+1-p;
            result.maximum=max(result.maximum,limit);
            result.byP[p]=max(result.byP[p],limit);
            result.consistent++;
        }
    }
    Result run(){
        int budget=2-shape.isolated;
        if(budget<0)return result;
        for(int c=0;c<2;c++){
            build(c);
            if(budget>=1)for(int i=0;i<n[c];i++){
                build(c,tips[c][i]);
                if(budget==2)for(int j=0;j<i;j++)build(c,tips[c][j],tips[c][i]);
            }
        }
        for(int a=0;a<=budget;a++)for(int b=0;b<=budget-a;b++)
            for(const auto& x:records[0][a])for(const auto& y:records[1][b])
                combine(x,y,shape.isolated+a+b);
        return result;
    }
};
void agree(const Result& x,const Result& y){
    ensure(x.maximum==y.maximum&&x.consistent==y.consistent&&x.independent==y.independent&&x.considered==y.considered,"extension results");
    for(int i=0;i<3;i++)ensure(x.rawMin[i]==y.rawMin[i]&&x.byP[i]==y.byP[i],"extension endpoint bins");
}
}
