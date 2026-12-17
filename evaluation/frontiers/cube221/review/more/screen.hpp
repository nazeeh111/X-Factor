// A direct upper bound by the distribution of the missing tips. All
// variables count actual labels. No restriction on the surrounding path's
// width is needed for the upper bound.
namespace filter {
using namespace ind;
using projected::Count;
using projected::unit;
using projected::adjacent;
Word expand[65536],alternate;
Mask touch[128];
void init(){
    for(int x=1;x<65536;x++)expand[x]=expand[x&(x-1)]|bit(4*__builtin_ctz(x));
    for(int x=0;x<16;x++)if(pop(x)&1)alternate|=bit(x);
    for(int x=0;x<128;x++)touch[x]=adjacent(unit(x));
}
struct Profile{
    Mask h[2]={~Mask(0),~Mask(0)},j[2]={},iso[2]={};
    int k[2],isolated,groups;
    void assign(Mask* row,unsigned a,unsigned b,int i){
        Mask x=expand[a&~alternate]|(Mask(expand[b&alternate])<<64);
        Mask y=expand[a&alternate]|(Mask(expand[b&~alternate])<<64);
        int c=pop(i)&1;row[c]|=x<<(i/2);row[1-c]|=y<<(i/2);
    }
    template<class State>
    void fromRows(const State& state,const unsigned A[8],const unsigned forced[8],const unsigned once[8]){
        Mask s[2]={};
        for(int i=0;i<8;i++){
            unsigned a=A[i],b=state.mask[i];
            assign(s,a,b,i);
            assign(j,a&~(forced[i]|(once[i]&b)),b&~state.full[i],i);
            assign(iso,a&~(once[i]|b),b&~state.once[i],i);
        }
        for(int c=0;c<2;c++)h[c]=~s[c];
        initialize();
    }
    void initialize(){
        k[0]=size128(j[0]);k[1]=size128(j[1]);
        isolated=size128(iso[0])+size128(iso[1]);
        groups=(k[0]+k[1]+isolated)/2;
    }
    void labels(Mask a,Mask b){
        for(int i=0;i<2;i++){
            Mask s=i?b:a;
            while(s){
                int x=take(s)+128*i;
                h[pop(x)&1]^=unit(x/2);
            }
        }
        for(int c=0;c<2;c++){
            Count degree(~h[1-c]);
            j[c]=~(h[c]|degree.twice);iso[c]=~(h[c]|degree.once);
        }
        initialize();
    }
    int combined(const int caps[2][3])const{
        int best=-1;
        for(int a=0;a+isolated<=2;a++)for(int b=0;b+a+isolated<=2;b++){
            int p=isolated+a+b;
            int k0=k[0]-a,k1=k[1]-b;
            int h0=k0+2*caps[1][b],h1=k1+2*caps[0][a];
            int per=min(k0+k1+caps[0][a]+caps[1][b],min(h0,h1)+groups+1-p);
            best=max(best,per);
        }
        return best;
    }
    // Removing a tip releases all private neighbours of that tip.
    // With two omissions, at most two new common neighbours are released.
    int bound(int goal)const {
        if(isolated>2)return -1;
        int caps[2][3];
        Mask singles[2],tips[2];
        int free[2];
        for(int c=0;c<2;c++){
            Count hit(j[c]);
            Mask candidates=h[1-c]&hit.once&~hit.over;
            singles[c]=h[1-c]&hit.once&~hit.twice;tips[c]=j[c]^iso[c];
            int live=size128(j[c]&adjacent(candidates));
            int one=size128(j[c]&adjacent(singles[c]));
            int q=min(size128(candidates),(live+one)/2);
            free[c]=size128(h[1-c]&~hit.once);
            caps[c][0]=free[c]+q;
            caps[c][1]=free[c]+k[c]+6;
            caps[c][2]=free[c]+k[c]+12;
        }
        int top=combined(caps);if(top<goal)return top;
        for(int c=0;c<2;c++){
            int most=0,second=0;
            for(Mask s=tips[c];s;s&=s-1){
                int id=Word(s)?__builtin_ctzll(Word(s)):64+__builtin_ctzll(Word(s>>64));
                int r=size128(touch[id]&singles[c]);
                if(r>most){second=most;most=r;}else if(r>second)second=r;
            }
            caps[c][1]=free[c]+k[c]-1+most;
            caps[c][2]=free[c]+k[c]-2+min(14,most+second+2);
        }
        top=combined(caps);if(top<goal)return top;
        for(int c=0;c<2;c++){
            int z=1-c;
            auto refine=[&](Mask sources,int omitted){
                Count hit(sources);
                Mask pool=h[z]&hit.once&~hit.over;
                Mask one=pool&~hit.twice;
                int usable=size128(sources&adjacent(pool));
                int distinct=size128(sources&adjacent(one));
                int q=min(size128(pool),(usable+distinct)/2);
                caps[c][omitted]=max(caps[c][omitted],size128(h[z]&~hit.once)+q);
            };
            caps[c][1]=caps[c][2]=-999;
            if(isolated<2)for(Mask t=tips[c];t;t&=t-1){
                Mask partial=j[c]^(t&-t);
                refine(partial,1);
                if(!isolated)for(Mask y=t&(t-1);y;y&=y-1)refine(partial^(y&-y),2);
            }
        }
        return combined(caps);
    }
};
}
