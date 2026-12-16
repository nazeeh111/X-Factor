// Independent check for the normalized incidences in paper-18.
// All 24 unknown stars are constrained at once. No cyclic ordering is used.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using U=std::uint64_t;
constexpr U b(int i){return U(1)<<i;}
constexpr U W=b(24)-1, targets=b(50)-b(26), branches=b(32)-b(26);
constexpr int absent=24;
int take(U& a){int v=__builtin_ctzll(a);a&=a-1;return v;}
int size(U a){return __builtin_popcountll(a);}
using Net=std::array<U,50>;
using Entry=std::pair<int,int>;
using Pattern=std::vector<Entry>;
void edge(Net& g,int a,int c){g[a]|=b(c); g[c]|=b(a);}
U spread(const Net& g,U a){
    U ans=a;
    while(a)ans|=g[take(a)];
    return ans;
}
struct Counts{U matrices=0,marked=0,skeletons=0,start=0,local=0,unresolved=0;};
struct CSP {
    // w 0..23, roots 24,25, branches 26..31, labels 32..49
    U one[25],two[25],need[24],legal[24],active;
    std::uint32_t domain[24][25];
    bool initial(const Net& g){
        active=W;
        one[absent]=two[absent]=0;
        if(size(g[0])==4)active^=b(0);
        for(int i=0;i<24;i++){
            one[i]=g[i];
            U twice=spread(g,one[i]),thrice=spread(g,twice);
            two[i]=targets&twice;
            need[i]=targets&~thrice;
            legal[i]=active&~spread(g,thrice);
            if(!(active&b(i))){if(need[i])return false;}
            else if(size(legal[i])<4-size(g[i]))return false;
        }
        return true;
    }
    bool build(){
        for(U a=active;a;){
            int i=take(a);
            std::fill(domain[i],domain[i]+25,0U);
            bool any=false;
            U options=legal[i];
            while(options){
                int p=take(options);
                U choices=size(one[i])==3 ? b(absent):options;
                U missing=need[i]&branches&~two[p];
                while(choices){
                    int q=take(choices);
                    if(missing&~two[q])continue;
                    domain[i][p]|=b(q);
                    domain[i][q]|=b(p);
                    any=true;
                }
            }
            if(!any)return false;
        }
        return true;
    }
    bool supported(int i,int p,int q){
        U left=domain[p][i];
        U right=q==absent?b(absent):domain[q][i];
        if(!left||!right)return false;
        U rest=need[i]&~(two[p]|two[q]);
        if(!rest)return true;
        while(left){
            int s=take(left);
            U tail=rest&~one[s];
            if(!tail)return true;
            for(U w=right;w;)if(!(tail&~one[take(w)]))return true;
        }
        return false;
    }
    bool consistent(){
        bool changed=true;
        while(changed){
            changed=false;
            for(U a=active;a;){
                int i=take(a);
                bool any=false;
                for(U ps=legal[i];ps;){
                    int p=take(ps);
                    U qs=domain[i][p]&~(b(p+1)-1);
                    while(qs){
                        int q=take(qs);
                        if(supported(i,p,q)){any=true;continue;}
                        domain[i][p]^=b(q);
                        domain[i][q]^=b(p);
                        changed=true;
                    }
                }
                if(!any)return false;
            }
        }
        return true;
    }
};
struct Trial {
    int kind;
    Counts totals;
    void identify(const Pattern& entries,std::vector<U> special){
        ++totals.marked;
        int n=entries.size(),h=kind?2:3;
        assert(n==24+h-int(special.size()));
        Net base{};
        edge(base,24,25);
        for(int i=0;i<6;i++){
            edge(base,24+i/3,26+i);
            for(int j=0;j<3;j++)edge(base,26+i,32+3*i+j);
        }
        int w=0;
        for(U labels:special){
            while(labels)edge(base,w,take(labels));
            ++w;
        }
        for(int a=0;a<n;a++)for(int c=a+1;c<n;c++)
        for(int d=h==3?c+1:n;d<=(h==3?n-1:n);d++){
            ++totals.skeletons;
            Net g=base;
            int s=w;
            for(int j=0;j<n;j++){
                auto [u,v]=entries[j];
                if(j==a||j==c||j==d)edge(g,u,v);
                else{edge(g,u,s);edge(g,v,s++);}
            }
            assert(s==24);
            CSP test;
            if(!test.initial(g))continue;
            ++totals.start;
            if(!test.build())continue;
            ++totals.local;
            if(test.consistent())++totals.unresolved;
        }
    }
    void handle(Pattern p){
        ++totals.matrices;
        if(kind==0){identify(p,{});return;}
        if(kind==2){
            U spec=b(32)|b(35)|b(41)|b(44);
            Pattern rest;
            for(auto [l,r]:p)if(!(spec&b(l))||!(spec&b(r)))rest.emplace_back(l,r);
            identify(rest,{spec});
            return;
        }
        std::vector<int> left,right;
        for(auto [l,r]:p){
            if(l==32)right.push_back(r);
            if(r==41)left.push_back(l);
        }
        for(int i:left)for(int j:left)if((i-32)/3<(j-32)/3)
        for(int m:right)for(int n:right)if((m-41)/3<(n-41)/3){
            U a=b(i)|b(j)|b(41),c=b(32)|b(m)|b(n);
            if(size(a&c)>1)continue;
            Pattern rest;
            for(auto [l,r]:p)if(!((a&b(l))&&(a&b(r)))&&!((c&b(l))&&(c&b(r))))rest.emplace_back(l,r);
            identify(rest,{a,c});
        }
    }
    bool canonical(const std::array<int,4>& code){
        int inverse[]={0,1,2,4,3,5};
        for(int r:{0,1})for(int s:{0,1})for(int t:{0,1}){
            std::array<int,4> alt;
            for(int j=0;j<4;j++){
                int a=j/2^r,c=j%2^s;
                alt[t ? 2*c+a : 2*a+c]=t?inverse[code[j]]:code[j];
            }
            if(alt<code)return false;
        }
        return true;
    }
    void run(){
        std::vector<std::array<int,3>> perm;
        std::array<int,3> digits={0,1,2};
        do{perm.push_back(digits);}while(std::next_permutation(digits.begin(),digits.end()));
        int count=kind==0 ? 1296:kind==1 ? 2592:864;
        for(int i=0;i<count;i++){
            int q=i;
            int block[3][3]={};
            if(kind<2){
                std::array<int,4> code;
                for(int j=0;j<4;j++){
                    block[1+j/2][1+j%2]=code[j]=q%6;
                    q/=6;
                }
                if(!canonical(code))continue;
                block[0][0]=kind?6+q:0;
            }else{
                block[0][0]=block[1][1]=7;
                block[0][1]=q%2;block[1][0]=q/2%2;
                block[1][2]=q/4%6;block[2][1]=q/24%6;block[2][2]=q/144;
            }
            Pattern p;
            for(int x=0;x<3;x++)for(int y=0;y<3;y++){
                int a=32+3*x,c=41+3*y,id=block[x][y];
                if(id<6){
                    for(int j=0;j<3;j++)p.emplace_back(a+j,c+perm[id][j]);
                }else{
                    p.emplace_back(a,c+1);p.emplace_back(a+1,c);
                    p.emplace_back(a,c+(id==6?2:0));
                    p.emplace_back(a+2,c+(id==6?0:2));
                }
            }
            handle(p);
        }
        Counts &t=totals;
        std::cout<<kind<<" "<<t.matrices<<" "<<t.marked<<" "<<t.skeletons<<" "<<t.start<<" "<<t.local<<" "<<t.unresolved<<std::endl;
    }
};
int main(){
    bool ok=true;
    for(int kind:{0,1,2}){
        Trial test{kind,{}};
        test.run();
        if(test.totals.unresolved)ok=false;
    }
    return ok?0:5;
}
