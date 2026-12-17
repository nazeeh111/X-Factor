// Cross-check the new classes using the older vertex-branching generator.
// Compare under the same width filters, with independent generation.
#define COMPARE_ONLY
#include "parity.cpp"
#include <ctime>

#include "more/cross.hpp"
#include "more/envelope219.hpp"
#include "basis.hpp"
namespace catalogue {
using namespace std;
int upper6[33],minE[65],topEdge;
set<H> checked;
void precompute(int a,int low,int hi){
    for(int n=28;n<=32;n++){
        ifstream file("dense-six-"+to_string(n)+".bin",ios::binary);
        M count;
        check(bool(file.read((char*)&count,8)),"six-header");
        for(M i=0;i<count;i++){
            M x;check(bool(file.read((char*)&x,8))&&q6.ok(x)&&card(x)==n,"six-record");
            p6.classes[n].insert(x);
        }
        check(p6.classes[n].size()==count,"duplicate");
    }
    for(int j=1;j<28;j++)upper6[j]=j-1;
    for(int j=28;j<=32;j++)for(M x:p6.classes[j])upper6[j]=max(upper6[j],q6.count(x));
    minE[a]=low;topEdge=hi;
}
struct Rebuild {

    M left;
    int a,right,el,axis[6],need,wide,width;
    M crossNodes=0,decideNodes=0,leaf=0,passed=0,forests=0;
    void output(M rem,int er){
        if(er<need)return;
        int e=el+width+er;
        if(e>=a || e<minE[a] || (right==card(left)&&er>el))return;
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
        H isolated=s^once;
        ++passed;
        if(!q7.ok(s))return;
        ++forests;
        check(card(s)==a&&card(left&rem)==width&&q7.count(s)==e,"bad stored layer");
        if(e>topEdge)return;
        H actual=H(left)|(H(rem)<<64);
        if(!basis::active(actual,a,e,false))return;
        checked.insert(q7.canonical(actual));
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
    // A retained R vertex that is adjacent to one crossing must consume
    // one slot there. Every other contact uses at least two. Bound them
    // with distinct sources. Grant each contact two R edges, permitting
    // any axes, then give all free edges to the compatible directions.
    bool possible(M j,M u) {
        M once=0,twice=0;
        for(M y=j;y;){
            M n=q6.adj[take(y)]&~left;
            twice|=n&once;once|=n;
        }
        M src=0;
        for(M k=once&~twice;k;)src|=q6.adj[take(k)]&j;
        int q=(card(j)+card(src))/2;
        if(card(j)+card(u)+q<right)return false;
        M active=0,rich=0;
        int cost=0;
        for(int i=0;i<6;i++){
            M v=u&q6.flip(u,i);
            rich|=v&active;active|=v;
            cost+=max(0,width-axis[i]-card(v)/2);
        }
        if(cost>2*q)return false;
        int cap=min(card(active&q6.even)+card(rich&q6.even),
                    card(active&~q6.even)+card(rich&~q6.even));
        return cap+2*q>=need;
    }
    void cross(M j,M options,M untouched) {
        ++crossNodes;
        int m=card(j);
        if(card(untouched)+m+wide<right)return;
        if(card(untouched)+2*m>=right&&el+m+upper6[right]>=minE[a]){
            width=m; need=max(minE[a]-el-m,6*m-el);
            if((right!=card(left)||need<=el)&&possible(j,untouched))decide(j|~left,j);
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
            int rightCap=right==k?min(el,upper6[right]):upper6[right];
            for(int t=0;t<=min((a-1)/7,(el+rightCap)/6);t++){
                int cost=0;
                for(int i=0;i<6;i++)cost+=max(0,t-axis[i]-q6.used(~m,i));
                if(cost<=t)wide=t;
            }
            if(el+wide+rightCap<minE[a])continue;
            M choices=0;
            for(M s=m;s;){
                int i=take(s);
                if(card(m&q6.adj[i])<2)choices|=one<M>(i);
            }
            cross(0,choices,~m);
        }
        cout<<"Q7 size="<<a<<" cross="<<crossNodes<<" decide="<<decideNodes
            <<" tested="<<leaf<<" passed="<<passed<<" forests="<<forests
            <<endl;
    }
};
void compare(int n,int low){
    M total=checked.size();
    for(int e=low;e<n;e++){
        string name="m"+to_string(n)+"-"+to_string(e)+".bin";
        ifstream file(name,ios::binary);
        M count;
        check(bool(file.read((char*)&count,8)),"seven-header");
        for(M i=0;i<count;i++){
            H a;
            check(bool(file.read((char*)&a,16))&&card(a)==n&&q7.ok(a)&&q7.count(a)==e,"seven-record");
            check(checked.erase(q7.canonical(a))==1,"duplicate or absent class");
        }
        check(file.peek()==char_traits<char>::eof(),"trailing catalogue");
    }
    check(checked.empty()&&total>0,"extra alternate class");
    cout<<"Alternative construction order="<<n<<" compared="<<total<<endl;
}
}
int main(int argc,char** argv){
    check(argc==2,"order");
    ind::setup();ind::initializeAxes();envelope::initialize();
    int n=stoi(argv[1]),lower=99-n;
    check(n==55||n==56,"scope");
    catalogue::precompute(n,lower,n-1);
    catalogue::Rebuild{}.run(n);
    catalogue::compare(n,lower);
}
