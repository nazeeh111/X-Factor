// Find a subdivision certifying a strictly positive integral on every nonempty ideal,
// except where the ordinary degree argument applies.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include <cassert>
#include <iostream>
#include <ctime>
#include <random>
using namespace std;
struct Flow {
    struct Edge{int to,back,c;};
    vector<vector<Edge>> e;
    vector<int> d,i,q;
    Flow(int n):e(n),d(n),i(n),q(n){}
    void add(int a,int b,int cap){
        e[a].push_back({b,(int)e[b].size(),cap});
        e[b].push_back({a,(int)e[a].size()-1,0});
    }
    bool bfs(){
        fill(d.begin(),d.end(),-1);
        d[0]=0;q[0]=0;
        int h=0,t=1;
        while(h<t){
            int x=q[h++];
            for(auto &l:e[x]) if(l.c>0&&d[l.to]<0){
                q[t++]=l.to;d[l.to]=d[x]+1;
            }
        }
        return d[1]>=0;
    }
    int dfs(int x,int f){
        if(x==1)return f;
        while(i[x]<(int)e[x].size()){
            auto &l=e[x][i[x]];
            if(l.c&&d[l.to]==d[x]+1)if(int p=dfs(l.to,min(f,l.c))){
                l.c-=p;e[l.to][l.back].c+=p;
                return p;
            }
            i[x]++;
        }
        return 0;
    }
    int run(){
        int r=0;
        while(bfs()){fill(i.begin(),i.end(),0);while(int f=dfs(0,1<<27))r+=f;}
        return r;
    }
};

#include <set>
#include <numeric>
#include <tuple>
#include <fstream>
struct V {
    int x,y,z,d;
    int dot(int j,int k,int r) const {return j*x+k*y+r*z;}
    bool operator<(const V& b) const {return tie(x,y,z,d)<tie(b.x,b.y,b.z,b.d);}
};
struct Half {
    int i,j,k,h; // i*x+j*y+k*z >= h
    int f(V v)const{return v.dot(i,j,k)-h*v.d;}
    Half flip()const{return {-i,-j,-k,-h};}
};
int det(int a,int b,int c,int d,int e,int f,int g,int h,int i){return a*(e*i-f*h)+b*(f*g-d*i)+c*(d*h-e*g);}
V cross(Half a,Half b,Half c){
    int den=det(a.i,a.j,a.k,b.i,b.j,b.k,c.i,c.j,c.k);
    if(!den)return {0,0,0,0};
    int x=det(a.h,a.j,a.k,b.h,b.j,b.k,c.h,c.j,c.k);
    int y=det(a.i,a.h,a.k,b.i,b.h,b.k,c.i,c.h,c.k);
    int z=det(a.i,a.j,a.h,b.i,b.j,b.h,c.i,c.j,c.h);
    int g=gcd(gcd(den,x),gcd(y,z));
    if(den<0)g=-g;
    return {x/g,y/g,z/g,den/g};
}
struct Cell{
    vector<Half> faces;
    vector<V> corners;
    Cell(){}
    Cell(vector<Half> hs):faces(hs){
        set<V> points;
        for(size_t i=0;i<faces.size();i++)for(size_t j=0;j<i;j++)for(size_t k=0;k<j;k++){
            V v=cross(faces[i],faces[j],faces[k]);
            if(v.d && contains(v)) points.insert(v);
        }
        corners.assign(points.begin(),points.end());
    }
    bool contains(const V& v)const{
        for(auto h:faces)if(h.f(v)<0)return false;
        return true;
    }
    pair<Cell,Cell> split(Half h)const{
        Cell l,r;
        set<V> mids;
        vector<bool> left(faces.size(),false),right(left);
        for(auto v:corners){
            int t=h.f(v);
            if(!t)mids.insert(v);
            else {
                (t<0?l:r).corners.push_back(v);
                for(size_t i=0;i<faces.size();i++)if(!faces[i].f(v))(t<0?left:right)[i]=true;
            }
        }
        if(l.corners.empty()||r.corners.empty())throw runtime_error("Not a split");
        for(size_t i=0;i<faces.size();i++){
            if(left[i])l.faces.push_back(faces[i]);
            if(right[i])r.faces.push_back(faces[i]);
            if(!left[i]||!right[i])continue;
            for(size_t j=0;j<i;j++){
                if(!left[j]||!right[j])continue;
                V v=cross(faces[i],faces[j],h);
                if(v.d && contains(v))mids.insert(v);
            }
        }
        if(mids.size()<3)throw runtime_error("Empty face");
        l.faces.push_back(h.flip());r.faces.push_back(h);
        for(auto v:mids){l.corners.push_back(v);r.corners.push_back(v);}
        return {l,r};
    }
};
struct Column{
    int j,k,base,lo,hi,g0,g1;
};
long long nodes,leaves;
int depth;
ofstream cert;
long long cap;
void run(const Cell& box,int q,int level){
    depth=max(depth,level);
    if(++nodes>cap)throw runtime_error("Stopped");
    if(nodes%10000==0)cerr<<nodes<<" at "<<double(clock())/CLOCKS_PER_SEC<<endl;
    int u=q+1,n=2;
    vector<int> id(u*u,-1);
    vector<Column> col;
    for(int j=0;j<=q;j++)for(int k=0;j+k<=q;k++){
        int g0=10000,g1=-1,f0=10000,f1=-1;
        for(auto v:box.corners){
            int g=v.dot(j,k,0),f=g+v.z;
            f0=min(f0,f/v.d);
            f1=max(f1,(f-1)/v.d);
            g0=min(g0,g/v.d);
            g1=max(g1,(g-1)/v.d);
        }
        if(f0>q)continue;
        id[j*u+k]=n;
        col.push_back({j,k,n,f0,f1,g0,g1});
        n+=u-f0;
    }
    // Relax to all lower ideals. If a vertex is present, F and G are at most q-i.
    // A negative sum on the whole diagram is already a witness for subdivision.
    int total=-1;
    bool ordinary=true;
    for(auto [j,k,b,lo,hi,g0,g1]:col)for(int i=0;i+lo<=q;i++) {
        int w=3*q-4*i-3*min(hi,q-i)-min(g1,q-i);
        ordinary &= (w==3*q-4*(i+j+k));
        total+=w;
    }
    if(ordinary){++leaves;cert<<".\n";return;}
    Flow net(total<0 ? 0 : n);
    if(total>=0) {
    int need=0;
    for(auto [j,k,b,lo,hi,g0,g1]:col)for(int i=0;i+lo<=q;i++){
        int w=3*q-4*i-3*min(hi,q-i)-min(g1,q-i);
        if(b+i==2)--w;  // Every nonempty ideal contains the origin.
        if(w<0){need-=w;net.add(0,b+i,-w);}else if(w>0)net.add(b+i,1,w);
        constexpr int big=1<<27;
        if(i)net.add(b+i,b+i-1,big);
        if(j)net.add(b+i,id[(j-1)*u+k]+i,big);
        if(k)net.add(b+i,id[j*u+k-1]+i,big);
    }
    int loss=net.run()-need;
    if(!loss){++leaves;cert<<".\n";return;}
    }
    int best=0;
    Half h{};
    for(auto [j,k,b,lo,hi,g0,g1]:col){
        int qty=0,fcost=0,gcost=0;
        for(int i=0;i+lo<=q && (total<0 || net.d[b+i]>=0);i++){
            ++qty;fcost+=3*(min(hi,q-i)-lo);gcost+=min(g1,q-i)-g0;
        }
        if(!qty)continue;
        // The witness may disappear on the upper side even if every admitted point has fixed cost.
        if(lo<hi){
            int score=fcost+q*max(0,qty-(u-hi));
            if(score>best){best=score;h={j,k,1,(lo+hi+1)/2};}
        }
        if(gcost>best){best=gcost;h={j,k,0,(g0+g1+1)/2};}
    }
    if(!best){
        cerr<<"Obstruction q="<<q<<" total="<<total<<endl;
        for(auto v:box.corners)cerr<<v.x<<"/"<<v.d<<" "<<v.y<<"/"<<v.d<<" "<<v.z<<"/"<<v.d<<endl;
        for(auto [j,k,b,lo,hi,g0,g1]:col){
            int t=0;while(t+lo<=q&&(total<0 || net.d[b+t]>=0))t++;
            if(t)cerr<<j<<","<<k<<":"<<t<<" ";
        }
        cerr<<endl;
        throw runtime_error("No split");
    }
    cert<<h.i<<" "<<h.j<<" "<<h.k<<" "<<h.h<<"\n";
    auto [l,r]=box.split(h);
    run(l,q,level+1);
    run(r,q,level+1);
}
int main(int argc,char **argv) {
    if(argc!=4)return 1;
    int low=stoi(argv[1]),high=stoi(argv[2]);cap=stoll(argv[3]);
    if(low<1||high<low||high>35)return 1;
    // 1<=a<=2, a<=b<=3, 0<=rho<=1. Only cell interiors are needed.
    Cell start({{1,0,0,1},{-1,0,0,-2},{-1,1,0,0},{0,-1,0,-3},{0,0,1,0},{0,0,-1,-1}});
    if(start.corners.size()!=8)return 2;
    for(int q=low;q<=high;q++){
        nodes=0;leaves=0;depth=0;
        auto tick=clock();
        cert.open(to_string(q)+".proof");
        try{run(start,q,0);}
        catch(exception& ex){cerr<<"ERROR "<<ex.what()<<endl;return 3;}
        cert.close();
        if(!cert.good() || 2*leaves!=nodes+1)return 4;
        cout<<"q "<<q<<" nodes "<<nodes<<" depth "<<depth<<" CPU "<<double(clock()-tick)/CLOCKS_PER_SEC<<endl;
    }
}
