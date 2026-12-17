// Catalogue for a 220-edge path. Retain the 28-face threshold 16
// from cube220. The 56 side may now have only 41 edges.
#include "small.hpp"
#include <fstream>
#include <map>

namespace collect {
void extend(){
    constexpr int edgeFloor=16;
    std::set<U> left[17];
    for(int v=14;v<=16;v++)for(auto a:five[v])left[v].insert(normal<U,5>(a.s));
    for(int k=4;k<=8;k++)for(auto l:four[k])for(auto r:four[12-k]){
        if((l.inner&r.s) || (l.s&r.inner))continue;
        U s=U(l.s)|(U(r.s)<<16),inside;
        if(forest(s,adj[5],inside))five[12].push_back({uint32_t(s),uint32_t(inside)});
    }
    int maximum=edgeFloor-1;
    for(int l=14;l<=16;l++)for(U a:left[l]){
        U inner;
        require(forest(a,adj[5],inner),"Q5 orientation");
        for(auto b:five[28-l]){
            if((inner&b.s)||(a&b.inner))continue;
            U s=a|(U(b.s)<<32),center;
            int e=0;
            for(int i=0;i<6;i++)e+=edges(s,i);
            if(e<edgeFloor || !forest(s,adj[6],center))continue;
            maximum=max(maximum,e);
            six[28].insert(normal<U,6>(s));
        }
    }
    max6[28]=maximum;
    cout<<"Q6 v=28 e>="<<edgeFloor<<" direct classes="<<six[28].size()<<" maxe="<<maximum
        <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
}
}

namespace collect {
using extension::layers;
struct Layer {
    U L;
    int h,d,u,max_u,eL,eMin,otherCap,leastOuter;
    array<int,6> a;
    const U* nb=adj[6];
    int capFor(int e)const{
        if(d==8){
            if(e<=42)return 45;
            return min(51,max(e,min(e+3,48)));
        }
        if(e<=48)return e-4;
        if(e<=51)return e-1;
        return 55;
    }
    int firstSize()const{return 64-d;}
    int partnerSize()const{return 111-firstSize();}
    int partner(int E,int t)const{return min(capFor(E),partnerSize()-max(1,(t+1)/2));}
    int minWidth(int capE)const{
        return max(0,max(98-capE-capFor(capE),2*(98-capE-partnerSize())));
    }
    U emitted=0,retained=0,nodes=0,considered=0,prechecked=0,fails=0,joins=0;
    // At a partial layer E is an upper bound for the eventual
    // edge count. The partner cap never increases as E decreases.
    int cap(int m)const{
        int r=32-d+h;
        return min(otherCap,r-max(1,(m+1)/2));
    }
    void finish(U R){
        ++emitted;
        array<int,7> c;
        int e=u;
        for(int i=0;i<6;i++){
            c[i]=a[i]+edges(R,i);
            if(c[i]<u)return;
            e+=c[i];
        }
        if(e<eMin)return;
        if(d==8 && size(L)==28 && e-u-eL>eL)return;
        c[6]=u;
        int lo=minWidth(e);
        int hi=min(13,(e+capFor(e))/7);
        if(lo>hi)return;
        int debt=0;
        for(int x:c)debt+=max(0,lo-x);
        if(debt>partner(e,lo))return;
        auto sorted=c;
        std::sort(sorted.begin(),sorted.end());
        hi=split_cap(sorted,d,hi);
        if(hi<lo || e+hi+partner(e,hi)<98)return;
        W S=L|(W(R)<<64),inner;
        if(!forest(S,full_adj,inner))return;
        W once=0,other=0;
        for(int i=0;i<7;i++)once|=flip(S,i)&S;
        W end=once^inner;
        for(int i=0;i<7;i++)other|=flip(end,i);
        int small=size(S^once)+size(end&other)/2;
        lo=max(lo,small-2);
        if(lo>hi)return;
        W norm=first_layer::orient<W,7>(S,inner,end,c);
        hi=extension::profile(norm,hi);
        if(hi<lo || e+hi+partner(e,hi)<98)return;
        // At a minimum of 24 crossings we can avoid the two end
        // transitions at each end, so no component is small.
        if(small>hi && e+hi+partner(e,hi)==98)return;
        ++retained;
        layers.insert(norm);
    }
    // R still has k excess vertices. Count directional and parity
    // capacities before branching on a star or any free deletion.
    void thin(U R,U del,int k){
        ++nodes;
        if(size(del)<k)return;
        if(!k){finish(R);return;}
        int e=u+eL,debt=max(0,leastOuter-u);
        U seen=0,twice=0,high=0;
        for(int i=0;i<6;i++){
            auto m=low[i];
            U z=(R&(R>>(1<<i)))&m;
            int c=size(z);
            if(a[i]+c<u)return;
            debt+=max(0,leastOuter-a[i]-c);
            e+=c;
            z|=z<<(1<<i);
            high|=twice&z;twice|=seen&z;seen|=z;
        }
        if(e<eMin || debt>partnerSize()-max(1,(leastOuter+1)/2))return;
        // Every crossing uses one place. For a required e' incidences
        // in a colour, at least ceil(e'/2) vertices and at least
        // e'−(#two-place vertices) are necessary there.
        int demand=max(eMin-u-eL,6*u-eL);
        U two=twice&~L;
        if(size(seen&U(EVEN))+size(two&U(EVEN))<demand ||
           size(seen&~U(EVEN))+size(two&~U(EVEN))<demand)return;
        int half=(demand+1)/2;
        if(max(half,demand-size(two&U(EVEN)))+max(half,demand-size(two&~U(EVEN)))>size(R)-k)return;
        if(high){
            U bad=high&-high,ns=nb[first(high)]&R;
            for(int i=0;i<3;i++){bad|=ns&-ns;ns&=ns-1;}
            for(U z=bad&del;z;z&=z-1){
                U x=z&-z;
                del^=x;
                thin(R^x,del,k-1);
            }
            return;
        }
        while(size(del)>=k){
            U x=del&-del;
            del^=x;
            if(e-size(nb[first(x)]&R)>=eMin)thin(R^x,del,k-1);
        }
    }
    // At a crossing R can retain at most one internal neighbor.
    void contacts(U j,U pending,U holes,U keep) {
        if (size(holes)>d+u) return;
        if (!pending) {
            thin((~L^holes)|j,~(L|holes|keep),d+u-size(holes));
            return;
        }
        U rest=pending&(pending-1);
        U ns=nb[first(pending)] & ~(L|holes);
        if (ns&keep) {
            if (size(ns&keep)==1) contacts(j,rest,holes|(ns&~keep),keep);
            return;
        }
        contacts(j,rest,holes|ns,keep);
        for (U y=ns;y;y&=y-1) {
            U x=y&-y;
            contacts(j,rest,holes|(ns^x),keep|x);
        }
    }

    // Among at most three further deletions there must be a degree-two
    // subset of the free complement. We only test a relaxation.
    bool freePossible(U s,int spare,int limit){
        ++prechecked;
        U once=0,twice=0,high=0;
        int paid=0;
        for(int i=0;i<6;i++){
            U z=s&(s>>(1<<i))&low[i];
            paid+=max(0,u-a[i]-size(z));
            z|=z<<(1<<i);
            high|=twice&z;twice|=once&z;once|=z;
        }
        if(paid>limit)return false;
        int floor=max(eMin-u,6*u)-eL-limit;
        if(size(once&U(EVEN))+size(twice&U(EVEN))<floor ||
           size(once&~U(EVEN))+size(twice&~U(EVEN))<floor)return false;
        if(!high)return true;
        if(!spare)return false;
        U star=high&-high, near=nb[first(high)]&s;
        for(int k=0;k<3;k++){star|=near&-near;near&=near-1;}
        for(U z=star;z;z&=z-1)if(freePossible(s^(z&-z),spare-1,limit))return true;
        return false;
    }
    void choose(U j,U pool,U near,U single){
        ++considered;
        int m=size(j),cost=size(near);
        if(cost>d+max_u+m)return;
        // Only crossings having a singly touched outside neighbour
        // can retain one such vertex. Every other contact costs >=2.
        int sources=0;
        for(U z=j;z;z&=z-1)sources+=bool(nb[first(z)]&single);
        int contactsCap=(m+sources)/2;
        if(cost>d+max_u+contactsCap)return;
        int spare=d+m+contactsCap-cost;
        if(eL+m+cap(m)>=eMin && spare>=0){
            u=m;
            leastOuter=minWidth(eL+m+cap(m));
            if(spare>3 || freePossible(~(L|near),spare,2*contactsCap)){
                ++joins;
                contacts(j,j,0,0);
            }else ++fails;
        }
        if(m>=max_u)return;
        while(pool){
            U x=pool&-pool,all=nb[first(x)],added=all&~L;
            pool^=x;
            choose(j|x,pool&~all,near|added,(single&~added)|(added&~near));
        }
    }
    void run(U s,int deficit,int minimum){
        L=s; h=32-size(L); d=deficit; eL=0; eMin=minimum;
        for(int i=0;i<6;i++){a[i]=edges(L,i);eL+=a[i];}
        require(std::is_sorted(a.begin(),a.end()),"Q6 order");
        otherCap=max6[32-d+h];
        require((d==8 || d==9) && size(L)>=28,"55 or 56");
        if(d==8 && size(L)==28)otherCap=min(otherCap,eL);
        max_u=split_cap(a,h,(eL+otherCap)/6);
        while(6*max_u>eL+cap(max_u))--max_u;
        if(eL+max_u+cap(max_u)<eMin)return;
        U inner;
        require(forest(L,nb,inner),"bad Q6 forest");
        choose(0,L^inner,0,0);
    }
};
}

int main(int argc,char**argv){
    require(argc==2,"choose a fresh output filename");
    init();face_table();catalog();
    collect::extend();
    for(auto& list:five)std::vector<Small>().swap(list);
    std::ofstream out(argv[1]);
    require(out.good(),"open Q7 output");
    for(int d=8;d<=9;d++){
        int a=64-d;
        int floor=d==8?41:46;
        collect::Layer gen;
        for(int n=32;n>=28;n--){
            int i=0;
            for(U L:six[n]){
                gen.run(L,d,floor);
                if(++i%2000==0)cout<<"a="<<a<<" L="<<n<<" visited="<<i<<" collected="<<extension::layers.size()
                    <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
            }
            cout<<"a="<<a<<" L="<<n<<" scanned="<<i<<" masks="<<extension::layers.size()
                <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
        }
        std::map<int,std::vector<W>> bins;
        for(W mask:extension::layers){
            int e=0;
            for(int i=0;i<7;i++)e+=edges(mask,i);
            require(e>=floor && size(mask)==a,"catalogue size or edge count");
            bins[e].push_back(mask);
        }
        extension::layers.clear();
        U total=0;
        for(auto &bucket:bins){
            int e=bucket.first;
            auto &list=bucket.second;
            if((a==56 && e>=44) || (a==55 && e>=48)){
                for(auto &mask:list)mask=normal<W,7>(mask);
                std::sort(list.begin(),list.end());
                list.erase(std::unique(list.begin(),list.end()),list.end());
            }
            cout<<"Q7 a="<<a<<" e="<<e<<" masks="<<list.size()<<std::endl;
            for(W mask:list)out<<a<<" "<<e<<" "<<U(mask)<<" "<<U(mask>>64)<<"\n";
            total+=list.size();
        }
        cout<<"Completed size="<<a<<" final="<<total<<" before orientation="<<gen.retained
            <<" cpu="<<double(clock())/CLOCKS_PER_SEC<<std::endl;
    }
    out.close();
    require(out.good(),"write Q7 catalogue");
}
