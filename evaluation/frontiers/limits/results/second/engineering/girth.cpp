// Independent edge-branching audit of paper-18. W=0..23, labels=24..41,
// branches=42..47. Roots cannot affect radius 3 into F or radius 4 into W.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
#include <utility>
#include <cstdint>
using Mask=std::uint64_t;
constexpr Mask point(int i){return Mask(1)<<i;}
constexpr Mask wbits=point(24)-1,labels=wbits<<24, branches=labels&~(point(42)-1);
int count(Mask s){return __builtin_popcountll(s);}
int low(Mask s){assert(s);return __builtin_ctzll(s);}
int pull(Mask& s){int i=low(s);s-=point(i);return i;}
Mask adj[48],miss[24],within2[24],can[24],inside[24];
int cap[24];
long long graphs,eligible,calls,hits;
void join(int i,int j){adj[i]|=point(j);adj[j]|=point(i);}
Mask step(Mask s){
    Mask a=s;
    while(s)a|=adj[pull(s)];
    return a;
}
// Test a saturated vertex. New links joining W cannot occur after leaving W.
// Its second neighbors may still be undecided, so bound their reach optimistically.
bool covers(int u,Mask active){
    if(cap[u])return true;
    Mask gap=miss[u];
    int open=-1;
    for(Mask r=inside[u];r;){
        int v=pull(r);gap&=~within2[v];
        for(Mask s=inside[v];s;)gap&=~adj[pull(s)];
        if(cap[v]){
            if(open==-1)open=v;else open=-2;
        }
    }
    if(!gap)return true;
    if((gap&branches)||open==-1)return false;
    if(open==-2)return true;
    for(Mask s=can[open]&active&~inside[open];s;)
        if(!(gap&~adj[pull(s)]))return true;
    return false;
}
// Add a W edge, trying every eligible partner of any vertex still below degree.
// Recheck every closed vertex whose window of radius two could have changed.
void solve(Mask active,Mask ends){
    calls++;
    if(!active){hits++;return;}
    int i=low(ends?ends:active);
    for(Mask choices=can[i]&active&~inside[i];choices;){
        int j=pull(choices);
        Mask a=active,b=ends;
        inside[i]|=point(j);inside[j]|=point(i);
        for(int v:{i,j}){
            if(--cap[v]==0){a^=point(v);b&=~point(v);}
            else b|=point(v);
        }
        Mask affected=(inside[i]|inside[j])&~a;
        bool ok=true;
        while(affected&&ok)ok=covers(pull(affected),a);
        if(ok)solve(a,b);
        cap[i]++; cap[j]++;
        inside[i]^=point(j);inside[j]^=point(i);
    }
}
using Edge=std::pair<int,int>;
using List=std::vector<Edge>;
using Mark=std::vector<Mask>;
void audit(const List& entries,const Mark& fixed,int a,int b,int c){
    graphs++;
    std::fill(adj,adj+48,0);
    for(int j=0;j<18;j++)join(24+j,42+j/3);
    int w=0;
    for(Mask u:fixed){
        while(u)join(w,pull(u)+24);
        w++;
    }
    for(int i=0;i<int(entries.size());i++){
        auto [x,y]=entries[i];x+=24;y+=33;
        if(i==a||i==b||i==c)join(x,y);
        else{join(w,x);join(w,y);w++;}
    }
    assert(w==24);
    Mask active=wbits,ends=0;
    for(int i=0;i<24;i++){
        cap[i]=4-count(adj[i]);
        if(cap[i]==1)ends|=point(i);
        if(!cap[i])active^=point(i);
    }
    for(int i=0;i<24;i++){
        Mask b2=step(adj[i]|point(i)),b3=step(b2);
        within2[i]=b2&labels;miss[i]=labels&~b3;
        if(!cap[i]&&miss[i])return;
        can[i]=active&~step(b3);
        if(count(can[i])<cap[i])return;
    }
    eligible++;
    solve(active,ends);
}
long long marked;
void crosses(const List& pairs,const Mark& fixed){
    marked++;
    int n=int(pairs.size());
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
        if(!fixed.empty())audit(pairs,fixed,i,j,-1);
        else for(int k=j+1;k<n;k++)audit(pairs,fixed,i,j,k);
}
void markings(int kind,List pairs){
    if(!kind){crosses(pairs,{});return;}
    if(kind==2){
        List normal;
        for(auto [x,y]:pairs)if((x!=0&&x!=3)||(y!=0&&y!=3))normal.emplace_back(x,y);
        assert(normal.size()==25);
        crosses(normal,{point(0)|point(3)|point(9)|point(12)});return;
    }
    for(auto [x,y]:pairs)if(!y)
    for(auto [i,j]:pairs)if(!j&&x/3<i/3)
    for(auto [a,b]:pairs)if(!a)
    for(auto [p,q]:pairs)if(!p&&b/3<q/3){
        List normal;
        for(auto [s,t]:pairs){
            if(!t&&(s==x||s==i))continue;
            if(!s&&(t==b||t==q))continue;
            normal.emplace_back(s,t);
        }
        if(normal.size()==24)crosses(normal,{point(x)|point(i)|point(9),point(0)|point(9+b)|point(9+q)});
    }
}
using Matrix=std::array<int,9>;
std::array<std::array<int,3>,6> perms;
std::set<Matrix> seen;
void build(int kind,Matrix types){
    if(kind!=2){
        if(seen.count(types))return;
        for(int h=0;h<8;h++){
            Matrix img{};
            for(int i=0;i<3;i++)for(int j=0;j<3;j++){
                int r=i&&(h&1)?3-i:i,c=j&&(h&2)?3-j:j;
                int block=types[3*i+j];
                if(h&4){
                    std::swap(r,c);
                    if(block<6){
                        auto inverse=perms[0];
                        for(int k=0;k<3;k++)inverse[perms[block][k]]=k;
                        block=std::find(perms.begin(),perms.end(),inverse)-perms.begin();
                    }
                }
                img[3*r+c]=block;
            }
            seen.insert(img);
        }
    }
    List pairs;
    for(int i=0;i<9;i++)for(int j=0;j<9;j++){
        int t=types[3*(i/3)+j/3],a=i%3,b=j%3;
        bool yes=t<6?perms[t][a]==b:t==6?((!a)!=(!b)):(a+b<=1||(a==2&&b==2));
        if(yes)pairs.emplace_back(i,j);
    }
    markings(kind,pairs);
}
int main(){
    std::array<int,3> p={0,1,2};int g=0;
    do{perms[g++]=p;}while(std::next_permutation(p.begin(),p.end()));
    for(int kind=0;kind<=2;kind++){
        seen.clear();marked=graphs=eligible=calls=hits=0;
        for(int a=0;a<6;a++)for(int b=0;b<6;b++)for(int c=0;c<6;c++){
            if(kind==2){
                for(int r:{0,1})for(int s:{0,1})build(kind,{7,r,0,s,7,a,0,b,c});
            }else for(int d=0;d<6;d++){
                for(int t=0;t<=kind;t++)build(kind,{kind?6+t:0,0,0,0,a,b,0,c,d});
            }
        }
        std::cout<<kind<<" "<<seen.size()<<" "<<marked<<" "<<graphs<<" "<<eligible<<" "<<calls<<" "<<hits<<std::endl;
        if(hits)return 3;
    }
}

