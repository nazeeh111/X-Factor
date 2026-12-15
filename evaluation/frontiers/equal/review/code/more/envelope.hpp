// Local inequalities before selecting the crossing labels. Take the four
// largest direction counts as face axes, and keep the other three weak
// directions as a separate contribution to the opposite edge count.
namespace envelope {
using namespace ind;
struct Record {
    short value[4][6];
    int upper;
    bool ready;
} table[65536];
vector<int> four;
void initialize(){
    for(int i=0;i<65536;i++)if(q4.ok(i))four.push_back(i);
}
const Record& evaluate(int a){
    static int image[65536]={};
    if(!image[a])image[a]=int(q4.canonical(a))+1;
    a=image[a]-1;
    auto& row=table[a];
    if(row.ready)return row;
    for(auto& x:row.value)for(auto& y:x)y=1000;
    row.upper=0;
    for(int b:four){
        if(!q5.ok(M(a)|(M(b)<<16)))continue;
        int v=pop(b),e=q4.count(b),u=pop(a&b);
        row.upper=max(row.upper,v);
        for(int j=0;j<4;j++)for(int k=1;k<=6;k++)
            row.value[j][k-1]=std::min<int>(row.value[j][k-1],e+j*u+k*(8-v));
    }
    row.ready=true;
    return row;
}
int widths(Mask a,int e,int b,int top,int lo,int hi,const int* dir){
    int cost[4][6]={},maxv=0;
    for(int f=0;f<8;f++){
        int sub=0;
        for(int x=0;x<16;x++)sub|=int((a>>(8*x+f))&1)<<x;
        const auto& r=evaluate(sub);
        maxv+=r.upper;
        for(int j=0;j<4;j++)for(int k=0;k<6;k++)cost[j][k]+=r.value[j][k];
    }
    if(maxv<b)return 0;
    int floor[4]={};
    for(int j=0;j<4;j++)for(int k=1;k<=6;k++)
        floor[j]=max(floor[j],cost[j][k-1]-k*(64-b));
    int active=0;
    for(int t=lo;t<=hi;t++){
        int need=0;
        for(int j=0;j<4;j++)need=max(need,floor[j]-j*t);
        for(int j=0;j<3;j++)need+=max(0,t-dir[j]);
        need=max({need,99-e-t,7*t-e});
        if(need<=top && 2*need+t<=2*b)active|=1<<t;
    }
    return active;
}
Mask orderByDirection(Mask a){
    for(int j=0;j<6;j++){
        int pos=j;
        for(int i=j+1;i<7;i++)if(q7.used(a,i)<q7.used(a,pos))pos=i;
        if(pos!=j){
            Mask zone=q7.side[j]&~q7.side[pos];
            int r=(1<<pos)-(1<<j);
            Mask u=(a^(a>>r))&zone;
            a^=u^(u<<r);
        }
    }
    return a;
}
}
