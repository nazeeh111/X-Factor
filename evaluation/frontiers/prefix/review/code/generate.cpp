// Regenerate larger Q7 layers from the prior independent Q6 enumeration.
// See evaluation/frontiers/cube/review/parity.cpp for the Q6 source.
// The earlier Q7 Layer traversal motivates the pivot rule used here.
#define COMPARE_ONLY
#include "parity.cpp"
#include <ctime>

namespace catalogue {
using namespace std;
int upper6[33], viable[65][65], minE[65];
void precompute() {
    corners(q4);
    p6.run();
    for(int j=1;j<29;j++)upper6[j]=j-1;
    for(int j=29;j<=32;j++)for(M x:p6.classes[j])upper6[j]=max(upper6[j],q6.count(x));
    for(int a=57;a<=64;a++) {
        int b=113-a;
        minE[a]=1000;
        for(int e=0;e<a;e++) for(int f=0;f<b;f++) for(int t=0;t<=14;t++){
            if(e+f+t<100 || e+f+t>112 || e+f<7*t)continue;
            if(2*e+t>2*a || 2*f+t>2*b)continue;
            viable[a][e]|=1<<t;
            minE[a]=min(minE[a],e);
        }
        cout<<"Q7 floor size "<<a<<" floor "<<minE[a]<<endl;
    }
}
// This is deliberately only a partial symmetry reduction. Each axis is
// oriented by size, edge count, and then by number of isolated vertices.
// Sort by this signature and by the total number of edges in the axis.
H normalize(H s, H isolated, const int dir[7]) {
    pair<array<int,4>,int> sig[7];
    for(int i=0;i<7;i++){
        H b=s&q7.side[i],a=s^b;
        int da=card(a),db=card(b);
        int ea=q7.count(a),eb=q7.count(b);
        int ia=card(a&isolated),ib=card(b&isolated);
        if(array<int,3>{da,ea,ia}<array<int,3>{db,eb,ib}){
            s=q7.flip(s,i);
            isolated=q7.flip(isolated,i);
            swap(da,db);swap(ea,eb);swap(ia,ib);
        }
        sig[i]={{dir[i],da,ea,ia},i};
    }
    sort(sig,sig+7);
    // Swap the positions of each original axis into the requested order.
    int slot[]={0,1,2,3,4,5,6};
    for(int i=0;i<7;i++){
        int j=i;
        while(slot[j]!=sig[i].second)++j;
        if(i==j)continue;
        H zone=q7.side[i]&~q7.side[j];
        int distance=(1<<j)-(1<<i);
        H differing=(s^(s>>distance))&zone;
        s^=differing^(differing<<distance);
        swap(slot[i],slot[j]);
    }
    return s;
}
// Any axis collection must supply width times number of its axes. All
// edges of B outside H contribute at most the width. Bound C in H by
// saturating each parity's incidence capacity independently. On the
// generator we only need to run the test for the lowest 3 to 6 axes.
int testWidths(H s, int widths, const int dir[7], int small) {
    int next=0;
    for(int t=0;t<=14;t++) if((widths>>t)&1) {
        if(t+2<small)continue;
        int deficit=0;
        for(int i=0;i<7;i++)deficit+=max(0,t-dir[i]-q7.used(~s,i));
        if(deficit<=t)next|=1<<t;
    }
    if(!next)return 0;
    pair<int,int> axes[7];
    for(int i=0;i<7;i++)axes[i]={dir[i],i};
    sort(axes,axes+7);
    H once=0, twice=0;
    int sum=0;
    for(int k=0;k<7;k++) {
        H neigh=q7.flip(~s,axes[k].second)&~s;
        sum+=axes[k].first;
        twice|=once&neigh;once|=neigh;
        if(k>=2) {
            int cap=min(card(once&q7.even)+card(twice&q7.even),
                        card(once&~q7.even)+card(twice&~q7.even));
            for(int t=0;t<=14;t++)if(k*t>sum+cap)next&=~(1<<t);
        }
    }
    return next;
}
struct Rebuild {
    vector<H> keep;
    M left;
    int a,right,el,axis[6],need,wide,width;
    M crossNodes=0,decideNodes=0,leaf=0,passed=0,forests=0;
    void output(M rem,int er){
        if(er<need)return;
        int e=el+width+er;
        if(e>=a || !viable[a][e])return;
        int d[7];
        for(int i=0;i<6;i++) {
            d[i]=axis[i]+q6.used(rem,i);
            if(d[i]<width)return;
        }
        d[6]=width;
        ++leaf;
        H s=H(rem)|(H(left)<<64);
        H once=0,twice=0;
        for(int i=0;i<7;i++) {
            H n=s&q7.flip(s,i);
            if(n&twice)return;
            twice|=n&once;once|=n;
        }
        H isolated=s^once,ends=once^twice;
        int small=card(isolated)+q7.count(ends);
        int live=testWidths(s,viable[a][e],d,small);
        if(!live)return;
        ++passed;
        if(!q7.ok(s))return;
        ++forests;
        check(card(s)==a&&card(left&rem)==width&&q7.count(s)==e,"bad stored layer");
        H w=normalize(s,isolated,d);
        check(card(w)==a&&q7.count(w)==e,"normalization error");
        keep.push_back(w);
    }
    // When there are no remaining overloads, trimming deletes an
    // unrestricted set of non-fixed vertices. Degrees are updated exactly.
    void trim(M s,M options,int holes,int e){
        if(e<need||card(options)<holes)return;
        if(!holes){output(s,e);return;}
        while(card(options)>=holes) {
            int p=take(options);
            trim(s^one<M>(p),options,holes-1,e-card(q6.adj[p]&s));
        }
    }
    // For any overloaded vertex, decide that vertex and, if kept, the
    // complete set of its surviving neighbours. Fixed vertices have priority.
    void decide(M s,M fixed) {
        ++decideNodes;
        if(card(s)<right || card(fixed)>right)return;
        if(card(fixed)==right){output(fixed,q6.count(fixed));return;}
        int e=0;
        M once=0,twice=0,high=0;
        for(int i=0;i<6;i++) {
            M n=s&q6.flip(s,i);
            int w=card(n)/2;
            if(w+axis[i]<width)return;
            e+=w;high|=twice&n;twice|=once&n;once|=n;
        }
        if(e<need)return;
        high|=twice&left;
        if(!high){trim(s,s^fixed,card(s)-right,e);return;}
        if(card(s)==right)return;
        M focus=high&fixed;
        if(!focus)focus=high;
        int p=take(focus); M x=one<M>(p);
        if(!(x&fixed))decide(s^x,fixed);
        M near=q6.adj[p]&s,open=near&~fixed;
        int room=2-int(bool(x&left))-card(near&fixed);
        if(room<0||card(s)-card(open)+room<right)return;
        for(M choose=open;;choose=(choose-1)&open){
            if(card(choose)<=room)decide((s^open)|choose,fixed|x|choose);
            if(!choose)break;
        }
    }
    void cross(M j,M options,M untouched) {
        ++crossNodes;
        int m=card(j);
        if(card(untouched)+m+wide<right)return;
        if(card(untouched)+2*m>=right&&el+m+upper6[right]>=minE[a]){
            width=m; need=max(minE[a]-el-m,6*m-el);
            decide(j|~left,j);
        }
        if(m==wide)return;
        while(options) {
            int i=take(options);
            cross(j|one<M>(i),options&~q6.adj[i],untouched&~q6.adj[i]);
        }
    }
    void run(int v) {
        a=v;
        for(int k=(a+1)/2;k<=32;k++)for(M m:p6.classes[k]){
            left=m;right=a-k;el=q6.count(m);
            for(int i=0;i<6;i++)axis[i]=q6.used(m,i);
            wide=-1;
            for(int t=0;t<=(el+upper6[right])/6;t++){
                int cost=0;
                for(int i=0;i<6;i++)cost+=max(0,t-axis[i]-q6.used(~m,i));
                if(cost<=t)wide=t;
            }
            if(el+wide+upper6[right]<minE[a])continue;
            M choices=0;
            for(M s=m;s;){
                int i=take(s);
                if(card(m&q6.adj[i])<2)choices|=one<M>(i);
            }
            cross(0,choices,~m);
        }
        cout<<"Q7 size="<<a<<" cross="<<crossNodes<<" decide="<<decideNodes
            <<" tested="<<leaf<<" passed="<<passed<<" forests="<<forests
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
        sort(keep.begin(),keep.end());
        keep.erase(unique(keep.begin(),keep.end()),keep.end());
        ofstream out("q7-"+to_string(a)+".bin",ios::binary);
        check(bool(out),"open output");
        M count=keep.size();
        out.write((const char*)&count,sizeof count);
        for(H x: keep){
            check(q7.ok(x)&&card(x)==a,"export failed");
            out.write((const char*)&x,sizeof x);
        }
        out.close();check(bool(out),"flush output");
        cout<<"Q7 size="<<a<<" representatives="<<count<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
};
}
int main(){
    catalogue::precompute();
    for(int a=64;a>=57;a--)catalogue::Rebuild{}.run(a);
}
