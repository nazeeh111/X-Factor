// Literal checks on labelled six-cube forests, plus an unpruned
// enumeration of legal opposite masks on selected dense faces.
#include "fasttiles.hpp"
namespace local_detail {
using namespace ind;
int tested=0,positive=0,low=0,permitted[3]={},sensitive[3]={};
Word compared=0,exactPairs=0;
void point(Word s){
    int a=s&65535,b=(s>>16)&65535,c=(s>>32)&65535,d=(s>>48)&65535;
    int h=0,x=0,y=0,v=0;
    int use[16]={};
    for(int p=0;p<64;p++)if(s>>p&1){
        v+=p>=32;
        for(int q=p+1;q<64;q++)if((s>>q&1)&&pop(p^q)==1){
            if((p^q)==32)x++;
            else if((p^q)==16)y++;
            else h++;
            if(p<16&&q<32)use[p]++;
            if(q<16)use[q]++;
        }
    }
    ensure(x==pop(a&c)+pop(b&d)&&y==pop(a&b)+pop(c&d)&&v==pop(c)+pop(d),"counts");
    int selected=a&c,eligible=0;
    for(int i=0;i<16;i++)if((a>>i&1)&&!(c>>i&1)&&use[i]<=1)eligible|=1<<i;
    tested++;positive+=x>0;low+=v<=11;
    for(int omit=0;omit<=min(2,pop(eligible));omit++){
        int pool=selected,available=eligible;
        for(int i=0;i<omit;i++){
            pool|=available&-available;available&=available-1;
        }
        int base[joint::K],single[joint::K],two[joint::K];
        joint::bound(a,b,a^pool,0,base,single,two);
        bool strict=false;
        for(int i=0;i<joint::K;i++){
            int raw=h+joint::lam[i]*(14-v)+joint::mu[i]*x+joint::nu[i]*y;
            int result=base[i]-(omit==2?two[i]:omit==1?single[i]:0);
            ensure(result<=raw,"local inequality");
            strict|=base[i]>raw;
        }
        permitted[omit]++;sensitive[omit]+=strict;
        if(tested%13!=0||pop(a)<7||pop(b)<7)continue;
        // Exhaustive pair check without an early stop on D or a
        // canonical transformation of the local labels.
        vector<int> aa,bb;
        for(int w=0;w<65536;w++)if(pop(w)>=4&&pop(w)<=8){
            if(((w&a)&~pool)==0&&pop((w&a)^pool)<=2&&q5.ok(Word(a)|(Word(w)<<16)))aa.push_back(w);
            if(q5.ok(Word(b)|(Word(w)<<16)))bb.push_back(w);
        }
        int alt[3][joint::K];
        int slots=0;
        for(int i=0;i<16;i++)if(b>>i&1)slots+=pop(q4.adj[i]&b)+((a>>i)&1)<=1;
        for(auto& band:alt)for(int i=0;i<joint::K;i++)
            band[i]=q4.count(a)+q4.count(b)+3*joint::lam[i]
                +min(0,joint::mu[i])*min(11,pop(pool)+slots)
                +min(0,joint::nu[i])*(pop(a&b)+5);
        for(int r:aa)for(int z:bb){
            if(pop(r)+pop(z)<12)continue;
            exactPairs++;
            if(!q6.ok(Word(a)|(Word(b)<<16)|(Word(r)<<32)|(Word(z)<<48)))continue;
            int missing=pop((a&r)^pool);
            int size=pop(r)+pop(z);
            int edges=q4.count(a)+q4.count(b)+q4.count(r)+q4.count(z);
            for(int k=missing;k<=2;k++)for(int i=0;i<joint::K;i++){
                int raw=edges+joint::lam[i]*(14-size)+joint::mu[i]*(pop(a&r)+pop(b&z))
                       +joint::nu[i]*(pop(a&b)+pop(r&z));
                alt[k][i]=min(alt[k][i],raw);
            }
        }
        for(int i=0;i<joint::K;i++)
            ensure(alt[0][i]==base[i]&&alt[1][i]==base[i]-single[i]&&alt[2][i]==base[i]-two[i],"unpruned prices");
        compared++;
    }
}
void run(){
    tile::init();
    for(int n=28;n<=32;n++){
        ifstream file("dense-six-"+to_string(n)+".bin",ios::binary);
        Word count;
        ensure(bool(file.read((char*)&count,8)),"input");
        for(Word i=0;i<count;i++){
            Word s;
            ensure(bool(file.read((char*)&s,8))&&pop(s)==n&&q6.ok(s),"mask");
            if(i%37&&q6.count(s)<25)continue;
            point(s);
            point(s&~(Word(255)<<41));
        }
    }
    cout<<"Six-faces="<<tested<<" width positive="<<positive<<" small T="<<low<<" exact="<<compared<<" pairs="<<exactPairs<<endl;
    for(int n=0;n<=2;n++)cout<<"Omissions="<<n<<" tested="<<permitted[n]<<" requiring credit="<<sensitive[n]<<endl;
    ensure(tested&&positive&&low&&compared&&exactPairs&&sensitive[1]&&sensitive[2],"insufficient challenge");
}
}
int main(){local_detail::run();}
