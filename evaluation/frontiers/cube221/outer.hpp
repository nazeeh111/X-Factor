#pragma once
#include "small.hpp"
// Necessary conditions for extending a Q8 layer of a path into Q9.
// In fixed label parity the high bit is determined by the low seven.
namespace outside {
inline W neighbours(W s){
    W r=s;
    for(int i=0;i<7;i++)r|=flip(s,i);
    return r;
}
inline void degrees(W other,W& once,W& twice){
    once=other;twice=0;
    for(int i=0;i<7;i++){
        W near=flip(other,i);
        twice|=once&near;once|=near;
    }
}
struct Side {
    W j,banned,free,single;
    int cost,cap,extra,obligatory;
};
struct Test {
    W layer[2],holes[2],iso[2],ends[2],active[2],rich[2];
    int v,e,components,base,length,minExternal,maxWidth;
    std::vector<Side> choices[2][3];
    U profiles=0,joins=0,freeTests=0,accepted=0;
    W answer[2]{};
    bool fixed=false;
    W expected[2]{};
    // For a specified side of the crossing set, all its neighbours
    // have the opposite label parity. A crossing unsupported by any
    // usable neighbour is necessarily an endpoint in the other layer.
    void record(int c,W j,int p){
        if(fixed && j!=expected[c])return;
        ++profiles;
        int z=1-c,m=size(j);
        W n=0,once=0,twice=0,triple=0;
        for(W y=j;y;y&=y-1){
            W near=full_adj[first(y)]|(y&-y);
            n|=near;
            near&=holes[z];
            triple|=twice&near;twice|=once&near;once|=near;
        }
        int cover=size(once);
        if(cover-m>base)return;
        W single=once&~twice;
        int privateSources=size(j&neighbours(single));
        int cap=(m+privateSources)/2;
        int cost=cover-cap;
        if(cost>base)return;
        W u=holes[z]^once;
        int isolated=size(u&~active[z]);
        if(cost+isolated>base)return;
        int one=size(u&active[z]&~rich[z]);
        if(cost+isolated+one>base+2-p)return;
        int extra=size(j&neighbours(single&active[z]));
        int unsupported=size(j&~neighbours(once&~triple));
        if(unsupported>2-p)return;
        choices[c][p].push_back({j,n,u,single,cost,cap,extra,unsupported});
    }
    void omit(int c,W j,W may,int p,int limit){
        record(c,j,p);
        if(p==limit)return;
        while(may){
            W x=may&-may;may^=x;
            omit(c,j^x,may,p+1,limit);
        }
    }
    // A contact seeing two crossings can have no further neighbours.
    // For degrees in the retained complement, the only possible labels
    // are untouched vertices and singly touched contacts. Each untouched
    // label must have positive degree there if kept. Degree one consumes
    // a global endpoint.
    bool residual(const Side& left,const Side& right,int roomLeft,int roomRight,int k,int endpoints){
        ++freeTests;
        const Side* pair[2]={&left,&right};
        int spare[2]={roomLeft,roomRight};
        int need=length-e-2*k;
        int freeBound=256,extra=0;
        for(int c=0;c<2;c++){
            auto& s=*pair[c];
            auto& t=*pair[1-c];
            W once,twice;
            degrees(t.free|t.single,once,twice);
            int isolated=size(s.free&~once);
            if(isolated>spare[c])return false;
            int weak=size(s.free&once&~twice);
            endpoints-=max(0,isolated+weak-spare[c]);
            if(endpoints<0)return false;
            int useful=size(s.j&neighbours(s.single&once));
            if(size(s.free&once)+size(s.free&twice)+useful<need)return false;
            extra+=useful;
            degrees(t.free,once,twice);
            freeBound=min(freeBound,size(s.free&once)+size(s.free&twice));
        }
        int beyond=min(2*(left.cap+right.cap),k+extra);
        if(freeBound+beyond<length-e-k)return false;
        ++accepted;
        answer[0]=left.j;answer[1]=right.j;
        return true;
    }
    bool possible(W a,W b,int internal,int minimumLength,int widthLimit){
        v=size(a)+size(b);e=internal;components=v-e;
        length=minimumLength;maxWidth=widthLimit;
        minExternal=(length+1)/2;
        base=128-minExternal+components;
        layer[0]=(a&EVEN)|(b&~EVEN);
        layer[1]=(a&~EVEN)|(b&EVEN);
        holes[0]=~layer[0];holes[1]=~layer[1];
        for(int c=0;c<2;c++){
            W once,twice;
            degrees(layer[1-c],once,twice);
            iso[c]=layer[c]&~once;
            ends[c]=layer[c]&once&~twice;
            degrees(holes[1-c],active[c],rich[c]);
            for(auto& x:choices[c])x.clear();
        }
        if(size(iso[0])+size(iso[1])>2)return false;
        for(int c=0;c<2;c++){
            omit(c,iso[c]|ends[c],ends[c],size(iso[c]),2-size(iso[1-c]));
            if(choices[c][0].empty()&&choices[c][1].empty()&&choices[c][2].empty())return false;
        }
        for(int p=0;p<=2;p++)for(int q=0;p+q<=2;q++){
            int k=2*components-p-q;
            if(k<0||k>maxWidth)continue;
            for(auto& x:choices[0][p])for(auto& y:choices[1][q]){
                ++joins;
                if(x.j&y.banned)continue;
                int spare=2-p-q-x.obligatory-y.obligatory;
                if(spare<0)continue;
                // At most spare private contacts with no complement
                // neighbour can be kept since each is an endpoint.
                int rx=base-q-x.cost-max(0,x.cap-(size(x.j)+x.extra+spare)/2);
                int ry=base-p-y.cost-max(0,y.cap-(size(y.j)+y.extra+spare)/2);
                if(rx<0||ry<0)continue;
                if(residual(x,y,rx,ry,k,spare))return true;
            }
        }
        return false;
    }
};
}

// Aggregate necessary neighbourhood test before enumerating endpoint omissions.
// A failed test excludes every full choice for the given Hamming layer.
namespace accelerated {
struct Filter : outside::Test {
    U attempted=0,basic=0,refined=0;
    bool possible(W a,W b,int edges,int threshold,int widthLimit){
        ++attempted;
        W s[2]={(a&EVEN)|(b&~EVEN),(a&~EVEN)|(b&EVEN)};
        W ordinary[2],richPrivate[2];
        int g=size(a)+size(b)-edges;
        int pre=128-(threshold+1)/2+g;
        int isoCount[2],raw[2],loss[2][3]={{0,7,14},{0,7,14}};
        for(int i=0;i<2;i++){
            int z=1-i;
            W once,twice;
            outside::degrees(s[z],once,twice);
            W full=s[i]&~twice;
            ordinary[i]=s[i]&once&~twice;
            isoCount[i]=size(s[i]&~once);
            outside::degrees(~s[i],once,twice);
            W rich=twice&~s[z];
            outside::degrees(full,once,twice);
            raw[i]=size((once|~rich)&~s[z])-size(full);
            richPrivate[i]=once&~twice&rich;
        }
        auto possibleNumbers=[&](){
            for(int p=isoCount[0];p<=2 && p<=isoCount[0]+size(ordinary[0]);p++)
            for(int q=isoCount[1];p+q<=2 && q<=isoCount[1]+size(ordinary[1]);q++){
                if(2*g-p-q>widthLimit)continue;
                int budget=pre+2-2*(p+q);
                if(raw[0]-loss[0][p-isoCount[0]]<=budget+isoCount[0] &&
                   raw[1]-loss[1][q-isoCount[1]]<=budget+isoCount[1])return true;
            }
            return false;
        };
        if(!possibleNumbers())return false;
        ++basic;
        for(int c=0;c<2;c++){
            int highest=0,next=0;
            for(W z=ordinary[c];z;z&=z-1){
                int k=size((full_adj[first(z)]|(z&-z))&richPrivate[c]);
                if(k>highest){next=highest;highest=k;}
                else next=max(next,k);
            }
            loss[c][1]=highest;loss[c][2]=min(14,highest+next+2);
        }
        if(!possibleNumbers())return false;
        ++refined;
        return outside::Test::possible(a,b,edges,threshold,widthLimit);
    }
};
}
