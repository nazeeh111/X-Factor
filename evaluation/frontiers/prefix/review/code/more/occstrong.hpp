// Projection of an incomplete B onto the eight high-axis four-faces.
// J is already fixed. A crossing label has at most one degree remaining.
namespace occupancy {
struct Cell {
    unsigned short needed=0,allowed=0;
    int maximum=0;
};
struct Bank {
    Cell cells[65536];
    explicit Bank(unsigned j){
        for(unsigned m=0;m<65536;m++)if((m&j)==j){
            auto& v=cells[m];
            if(q4.ok(m)&&!(j&local::q4degs[m])){
                v.needed=v.allowed=m;v.maximum=pop(m);
                continue;
            }
            v.needed=65535;
            for(unsigned s=m^j;s;s&=s-1){
                const auto& u=cells[m^(s&-s)];
                if(u.maximum>v.maximum)v=u;
                else if(u.maximum==v.maximum){
                    v.allowed|=u.allowed;v.needed&=u.needed;
                }
            }
        }
    }
};
static Bank* bank[65536]={};
Word scatter[65536]={};
inline unsigned compact(Word x){
    x&=0x1111111111111111ULL;
    x=(x|x>>3)&0x0303030303030303ULL;
    x=(x|x>>6)&0x000f000f000f000fULL;
    x=(x|x>>12)&0x000000ff000000ffULL;
    return unsigned((x|x>>24)&65535);
}
// Interleave the two parities. For odd bin index i the entries
// 2i and 2i+1 swap places, both when reading and when writing.
inline void split(Pair v,unsigned a[8]){
    unsigned even=q4.even;
    for(int i=0;i<4;i++){
        unsigned x=compact(v[0]>>i),y=compact(v[1]>>i);
        a[2*i]=(x&even)|(y&~even);a[2*i+1]=(x&~even)|(y&even);
    }
}
inline Pair pack(const unsigned v[8]){
    Pair z{};unsigned even=q4.even;
    for(int i=0;i<4;i++){
        z[0]|=scatter[(v[2*i]&even)|(v[2*i+1]&~even)]<<i;
        z[1]|=scatter[(v[2*i]&~even)|(v[2*i+1]&even)]<<i;
    }
    return z;
}
void init(){
    for(unsigned x=1;x<65536;x++)scatter[x]=scatter[x&(x-1)]|bit(4*__builtin_ctz(x));
    for(int x=0;x<128;x++){
        auto z=decompose(Mask(1)<<x);
        unsigned rows[8]={};
        split(z,rows);
        ensure(rows[(x%8)^(pop((x%8)/2)&1)]==(1u<<(x/8)),"packing");
        ensure(encode(pack(rows))==(Mask(1)<<x),"inverse");
    }
}
struct Projection{
    const Cell* table[8];
    Pair beyond{};
    void prepare(Pair j,Pair available){
        beyond=combine(j,available);
        unsigned masks[8];split(j,masks);
        for(int i=0;i<8;i++){
            auto z=masks[i];
            if(pop(z)>2)z=0; // enlarge local domain in rare larger intersections
            if(!bank[z])bank[z]=new Bank(z);
            table[i]=bank[z]->cells;
        }
    }
    bool restrict(Pair& g,Pair& fixed,int b)const{
        unsigned m[8];
        split(combine(g,beyond),m);
        int count=0;
        const Cell* use[8];
        for(int i=0;i<8;i++){
            use[i]=table[i]+m[i];
            count+=use[i]->maximum;
        }
        if(count<b)return false;
        if(count==b){
            unsigned required[8],allowed[8];
            for(int i=0;i<8;i++){
                required[i]=use[i]->needed;allowed[i]=use[i]->allowed;
            }
            auto live=pack(allowed),must=pack(required);
            for(int c=0;c<2;c++){
                if(fixed[c]&~live[c])return false;
                g[c]&=live[c];
                fixed[c]|=must[c]&g[c];
            }
        }
        return true;
    }
};
}
