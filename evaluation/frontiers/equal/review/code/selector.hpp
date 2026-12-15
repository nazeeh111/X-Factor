namespace criterion {
using namespace ind;
// Choose a first side that has a 56-label mate only when the latter
// has strictly fewer than 'split' edges. If the first side has order
// 56 itself, orient by its order, with no ordering on edge counts.
int scalar(int a,int e,int cap){
    int b=111-a,bits=0;
    for(int t=0;t<=13;t++){
        int f=max({0,99-e-t,7*t-e});
        if(f>cap||2*f+t>2*b||2*e+t>2*a)continue;
        bits|=1<<t;
    }
    return bits;
}
int active(Mask x,int a,int e,int split,bool sorted){
    int cap=a==55?min(e,split)-1:54;
    int widths=scalar(a,e,cap);
    if(!widths)return 0;
    int lo=__builtin_ctz(widths),hi=31-__builtin_clz(widths);
    Mask noniso=0,busy=0;
    int d[7];
    for(int j=0;j<7;j++){
        Mask meet=x&q7.flip(x,j);
        busy|=meet&noniso;noniso|=meet;
        d[j]=size128(meet)/2;
    }
    lo=max(lo,size128(x^noniso)+q7.count(noniso^busy)-1);
    if(lo>hi)return 0;
    hi=projectionLimit(x,7,hi,lo,d);
    if(lo>hi)return 0;
    auto mask=sorted?x:envelope::orderByDirection(x);
    if(!sorted)for(int j=0;j<7;j++)d[j]=q7.used(mask,j);
    return widths & envelope::widths(mask,e,111-a,cap,lo,hi,d);
}
}
