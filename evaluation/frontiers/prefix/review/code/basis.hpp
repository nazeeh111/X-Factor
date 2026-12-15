// Inputs to the 111+110 search, a 220-edge prefix.
// A is the oriented first Q7 half of a 111-vertex Q8 forest.
namespace basis {
using namespace ind;
inline int cap(int a,int e){
    if(a==55)return e>=49 ? e-1 : 42;
    if(a==56)return max(48,e);
    return 110-a;
}
int active(Mask x,int a,int e,bool sorted=false){
    int b=111-a, top=cap(a,e);
    int lo=max(0,98-e-top),hi=min({13,(e+top)/7,2*(a-e)});
    if(lo>hi)return 0;
    Mask noniso=0,busy=0;
    int d[7];
    for(int j=0;j<7;j++){
        Mask meet=x&q7.flip(x,j);
        busy|=meet&noniso;noniso|=meet;
        d[j]=size128(meet)/2;
    }
    lo=max(lo,size128(x^noniso)+q7.count(noniso^busy)-2);
    if(lo>hi)return 0;
    hi=projectionLimit(x,7,hi,lo,d);
    if(lo>hi)return 0;
    auto mask=sorted?x:envelope::orderByDirection(x);
    if(!sorted)for(int j=0;j<7;j++)d[j]=q7.used(mask,j);
    return envelope::widths(mask,e,b,top,lo,hi,d);
}
}
