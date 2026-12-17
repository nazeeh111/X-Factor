#include "direct.hpp"
#include <unordered_map>
// Construct all admissible triples from literal addition and pair sums.
// Re-evaluate each small diagram with both tie rules.
struct Truth{
    vector<unsigned char> in,pair;
    Truth(int m,int a,int b,int c):in(c+m),pair(c+m){
        in[0]=1;
        for(int i=0;i<c+m;++i)if(in[i])
            for(int g:{m,a,b})if(i+g<c+m)in[i+g]=1;
        vector<int> left;
        for(int i=1;i<c;++i)if(in[i])left.push_back(i);
        for(int x:left)for(int y:left){
            if(x+y>=c+m)break;
            pair[x+y]=1;
        }
    }
};
struct SmallStats{
    LL seen=0,reja=0,rejb=0,rejc=0,valid=0,gcd=0,offgrid=0,deep=0,L=0,D=0,E=0;
    int maxq=0;
    set<int> attained;
    void print(int d,int end)const{
        cout<<"small "<<d<<" "<<end<<" "<<seen<<" "<<reja<<" "<<rejb<<" "<<rejc<<" "<<valid<<" "<<gcd<<" "<<offgrid<<" "<<deep<<" "<<maxq<<" "<<L<<" "<<D<<" "<<E<<" "<<*attained.begin()<<" "<<attained.size()<<endl;
    }
};
LL misses[8],excess[8],p13err[8],full[8],p13late[8];
void diagram(int m,int d,int b,int c,int L,int D,int E,bool swapTie) {
    int a=m+d,q=(c+m-1)/m,r=q*m-c;
    map<int,tuple<int,int,int>> winners;
    for(int i=0;i*a<c+m;++i)for(int j=0;i*a+j*b<c+m;++j){
        int w=i*a+j*b;
        auto cand=make_tuple(w,swapTie?i:j,swapTie?j:i);
        if(!winners.count(w%m) || winners[w%m]>cand)winners[w%m]=cand;
    }
    int row[100]={},col[100]={};
    int left=0,carry=0;
    for(auto item:winners){
        auto [w,x,y]=item.second;
        if(!swapTie)swap(x,y);
        ++row[y];++col[x];left+=(c+m-1-w)/m;
        carry+=(w+r)%m<r;
    }
    assert(carry<=r && D==(int)winners.size() && L==left);
    if(!swapTie && winners.count((c-1)%m)){
        assert(get<0>(winners[(c-1)%m])==c+m-1);++p13err[d];full[d]+=D==m;
    }
    int comp=r-carry,comp3=comp,comp13=r,comp21=r,bad=0,comp7=r-carry;
    set<int> late,paid;
    set<pair<int,int>> crossed;
    map<pair<int,int>,int> gsize;
    int loss=0,earned=0;
    auto h=[=](int x,int y){return (x*a+y*b+r)/m;};
    for(int j=0;row[j]>0;++j)for(int i=0;i<row[j];++i){
        int R=row[j]-1,J=col[i]-1,k=J-j;
        int u=i*d%m,v=j*b%m,top=(i*a+J*b+r)%m;
        int F=q-h(R-i,j)-i*a/m;
        int V=q-h(i,k)-j*b/m;
        int H=u+v>=m;
        assert(F>=0 && V>=0);
        comp+=F+V-H;
        int K=h(R,j)-h(i,j)-(R-i);
        comp3+=2*q-h(R,j)-h(i,J)+K+(v>top)-(i*d+v)/m;
        comp7+=q-h(i,j)-i+((c+m-1-i*a-J*b)+j*b)/m-(i*d+j*b)/m;
        comp21+=2*q-h(i,j)-i-h(i,J);
        int z=r+d*i+top-(i*a+j*b+r)%m;
        comp21-=(z>=0?z/m:-1);
        if(H && V==0) {
            assert(h(i,J)==q && u>top-v);
            assert(crossed.emplace(j,k).second);
            ++bad;
            if(!swapTie)++misses[d];
        }
        int G=h(i,j)-i,T=h(i,k)-i;
        int cost=q+1-row[j]-G,unit=q-i-G-T;
        assert(cost>=0);
        earned+=cost;
        comp13+=cost+unit;
        for(int t=0;t<-unit;++t){
            int p=G-t,rhs=q+1-i-p;
            int s=p*m-j*b,s2=rhs*m-k*b;
            assert(s>0 && s2>0 && s+s2>r+d*i);
            if(s>d*i){
                assert(paid.insert(d*i+r-s).second);
            }else{
                int t1=(s+d-1)/d,w=(s2-r+d-1)/d;
                assert(s2>r && w<=i && i-t1>=0 && i-t1<w);
                assert(t1*d-s>0 && d*w+r-s2<=d-2);
                ++loss;
            }
        }
        if(i>0)for(int p=h(i-1,j)-i+2;p<=G;++p){
            int eta=r+d*i+j*b-p*m;
            assert(eta>=0 && eta<=d-2);
            assert(late.insert(eta).second);
        }
    }
    assert(comp==E && comp3==E && comp7==E && comp13==E && comp21==E);
    assert(bad<=d*(d-1) && loss<=(d-1)*(d-1) && E>=-(d-1)*(d-2));
    if(!swapTie){excess[d]+=loss;p13late[d]+=!late.empty();}
}
int main(){
    int ends[]={80,120,128,200,256};
    for(int d=1;d<=6;++d){
        SmallStats z[5];
        for(int m=2;m+d+2<=256;++m)for(int b=m+d+1;b<256;++b) {
            int a=m+d;
            Truth t(m,a,b,256);
            int left=0,top=0;
            for(int c=1;c<=256;++c){
                left+=t.in[c-1];
                if(c<=b)continue;
                int D=accumulate(t.pair.begin()+c,t.pair.begin()+c+m,0);
                int q=(c+m-1)/m,E=q*(m-D)+3*left-c;
                bool valid=!t.pair[a]&&!t.pair[b]&&!t.in[c-1];
                if(valid && c<=80){
                    diagram(m,d,b,c,left,D,E,false);
                    diagram(m,d,b,c,left,D,E,true);
                }
                for(int i=0;i<5;++i)if(c<=ends[i]) {
                    auto& w=z[i];++w.seen;
                    if(t.pair[a])++w.reja;
                    else if(t.pair[b])++w.rejb;
                    else if(t.in[c-1])++w.rejc;
                    else{
                        ++w.valid;w.attained.insert(c);w.deep+=q>=4;
                        w.gcd+=gcd(gcd(m,d),b)>1;w.offgrid+=c%m!=0;
                        w.maxq=max(w.maxq,q);w.L+=left;w.D+=D;w.E+=E;
                        assert(E>=0);
                    }
                }
            }
        }
        for(int i=0;i<5;++i)z[i].print(d,ends[i]);
        cout<<"diagnostics "<<d<<" reflected misses "<<misses[d]<<" excess "<<excess[d]
            <<" late exists "<<p13late[d]<<" top residue present "<<p13err[d]<<" D=m "<<full[d]<<endl;
    }
    for(auto v:vector<array<int,4>>{{4,5,6,8},{7,11,12,18},{13,19,21,51},{19,26,27,90},{51,56,58,412},
          {6,8,10,14},{14,16,20,66},{5,10,11,32},{5,6,11,15},{5,6,7,11},{4,5,7,7},
          {1200,1206,1600,4799},{100,106,138,502},{241,247,495,9411},{200,206,414,1798},
          {67,73,74,402},{58,63,66,406},{101,105,106,404},{91,97,136,454},{10000,10006,20013,90000}}){
        auto [m,a,b,c]=v;
        Truth t(m,a,b,c);
        cout<<"control "<<m<<" "<<a<<" "<<b<<" "<<c<<" ";
        if(c<=b || t.pair[a] || t.pair[b] || t.in[c-1]){cout<<"invalid"<<endl;continue;}
        int q=(c+m-1)/m,L=accumulate(t.in.begin(),t.in.begin()+c,0),D=accumulate(t.pair.begin()+c,t.pair.end(),0);
        int E=3*L+q*(m-D)-c;
        cout<<"L "<<L<<" D "<<D<<" q "<<q<<" E "<<E<<" contains top "<<int(t.pair.back())<<endl;
        diagram(m,a-m,b,c,L,D,E,false);diagram(m,a-m,b,c,L,D,E,true);
        if(a-m==7)assert(E==-1);
    }
}
