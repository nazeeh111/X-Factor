// Independent finite verification. Deletion subsets without any symmetry.
// Dynamic propagated domains, saturate entire stars at once without reordering.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <utility>
using Word=std::uint64_t;
using Graph=std::array<Word,42>;
constexpr Word one(int i) { return Word(1)<<i; }
struct Members {
    Word w;
    struct Iter {
        Word x;
        int operator*() const {return __builtin_ctzll(x);}
        void operator++(){x&=x-1;}
        bool operator!=(Iter b) const {return x!=b.x;}
    };
    Iter begin() const {return {w};}
    Iter end() const {return {0};}
};
int num(Word w) {return __builtin_popcountll(w);}
Word grow(Graph const &a,Word w) {
    Word t=w;
    for(int v:Members{w}) t|=a[v];
    return t;
}
Word b2(Graph const &a,int v) {return grow(a,one(v)|a[v]);}
Word b3(Graph const &a,int v) {return grow(a,b2(a,v));}
void flip(Graph &a,int u,int v) {a[u]^=one(v);a[v]^=one(u);}
struct Loss {
    int a,b;
    Word ends;
    std::vector<Word> guards;
    std::vector<std::pair<int,int>> damage;
};
struct Test {
    Graph old{},cur{},goal{},oldtwo{};
    bool matched=false;
    int z=41;
    Word full=one(z+1)-1;
    std::vector<Loss> links;
    std::array<int,6> chosen;
    Word nsets=0,survive=0,calls=0,finals=0,valid=0;
    void prepare(){
        for(int u=0;u<z;u++){
            oldtwo[u]=b2(old,u);
            assert(num(old[u])==4&&b3(old,u)==one(z)-1);
            for(int v:Members{old[u]}) if(u<v){
                Loss l{u,v,one(u)|one(v),{}};
                Graph less=old;
                flip(less,u,v);
                // Two fixed vertices losing reach require an extra deficient
                // endpoint either on them or adjacent to them beyond this cut.
                for(int a=0;a<z;a++)if(!(l.ends&one(a))){
                    Word far=(one(a)-1)&~l.ends&~b3(less,a);
                    for(int b:Members{far})
                        l.guards.push_back((one(a)|old[a]|one(b)|old[b])&~l.ends);
                }
                for(int a=0;a<z;a++)
                    for(int b:Members{(one(a)-1)&~b3(less,a)})l.damage.emplace_back(a,b);
                links.push_back(l);
            }
        }
        std::stable_sort(links.begin(),links.end(),[](const Loss &a,const Loss &b){
            return a.guards.size()>b.guards.size();
        });
        cur=old;
    }
    void star(int u,int left,Word options,Word holes){
        if(!left){ assert(num(cur[u])==4); solve(holes^one(u)); return; }
        while(num(options)>=left){
            int v=__builtin_ctzll(options);
            options^=one(v);
            flip(cur,u,v);
            star(u,left-1,options,num(cur[v])==4 ? holes^one(v) : holes);
            flip(cur,u,v);
        }
    }
    void solve(Word holes){
        ++calls;
        if(!holes){
            ++finals;
            for(int i=z;i>=0;i--) if(b3(cur,i)!=full)return;
            if(cur==goal)matched=true;
            ++valid;
            return;
        }
        Graph dom{};
        for(int u:Members{holes}) dom[u]=holes&~(cur[u]|old[u]|one(u));
        Word fixed=full^holes;
        for(int x:Members{fixed}){
            Word radius=b2(cur,x), miss=full&~grow(cur,radius);
            Word nx=cur[x]&holes;
            if(!nx){
                if(miss&fixed) return;
                for(int y:Members{miss}){
                    Word room=radius&dom[y];
                    if(!room) return;
                    if(num(cur[y])==3) dom[y]=room;
                }
            } else {
                for(int y:Members{miss&fixed}){
                    Word ny=cur[y]&holes;
                    Word choices=0;
                    for(int p:Members{nx}) choices|=dom[p]&ny;
                    if(!choices)return;
                    if(num(nx)==1){
                        int p=__builtin_ctzll(nx);
                        if(num(cur[p])==3)dom[p]=choices;
                    }
                }
            }
        }
        int selected=-1,best=100;
        for(int u:Members{holes}){
            for(int v:Members{dom[u]}) if(!(dom[v]&one(u))) dom[u]^=one(v);
            int slack=num(dom[u])+num(cur[u])-4;
            if(slack<0)return;
            if(slack<best){selected=u;best=slack;}
        }
        star(selected,4-num(cur[selected]),dom[selected],holes);
    }
    void candidate(int k,Word ends){
        ++nsets;
        for(int i=0;i<k;i++) for(Word guard:links[chosen[i]].guards)
            if(!(guard&ends)) return;
        ++survive;
        if(num(ends)<4)return;
        Word single=ends,seen=0;
        for(int i=0;i<k;i++){Word w=links[chosen[i]].ends;single&=~(w&seen);seen|=w;}
        Word near=grow(old,ends), fresh=single;
        Graph room;
        auto impose=[&](Word from,Word to){
            if(!(single&from)||num(from)!=1)return true;
            int a=__builtin_ctzll(from);
            if(fresh&from){fresh^=from;room[a]=ends&~(old[a]|from);}
            room[a]&=to;
            return room[a]!=0;
        };
        for(int i=0;i<k;i++){
            for(auto [a,b]:links[chosen[i]].damage){
                if(!(one(a)&near)&&!impose(one(b),oldtwo[a]))return;
                if(!(one(b)&near)&&!impose(one(a),oldtwo[b]))return;
                if(!((one(a)|one(b))&ends)){
                    Word left=ends&old[a],right=ends&old[b];
                    if(!impose(left,right)||!impose(right,left))return;
                }
            }
        }
        if(num(ends)-num(single^fresh)<4)return;
        for(int i=0;i<k;i++){
            const Loss &d=links[chosen[i]];
            flip(cur,d.a,d.b);
        }
        solve(ends|one(z));
        cur=old;
    }
    void subsets(int first,int slot,int k,Word ends){
        for(int i=first;i<=int(links.size())-(k-slot);++i){
            chosen[slot]=i;
            Word next=ends|links[i].ends;
            if(slot+1<k)subsets(i+1,slot+1,k,next);
            else candidate(k,next);
        }
    }
};
int main(){
    int u,v;
    Graph old{};
    int n=0;
    while(std::cin>>u>>v){
        assert(0<=u&&u<v&&v<41&&!(old[u]&one(v)));
        flip(old,u,v);
        ++n;
    }
    assert(n==82);
    for(int k=2;k<=6;k++){
        Test t;
        t.old=old;t.prepare();
        assert(t.links.size()==82);
        t.subsets(0,0,k,0);
        std::cout<<k<<" "<<t.nsets<<" "<<t.survive<<" "<<t.calls<<" "<<t.finals<<" "<<t.valid<<std::endl;
        if(t.valid) return 3;
    }
    // Positive checks. Derive a graph on forty and plant reindexed
    // copies of the input on forty-one. Keep the target star fixed only
    // for identifying the planted loss set. Actual solver is unconstrained.
    int counts[7]={};
    Graph base=old;
    for(int w:Members{base[26]}) flip(base,26,w);
    flip(base,0,21);flip(base,10,31);
    auto pack=[](int a){return a<26?a:a==26?40:a-1;};
    for(int a=0;a<41;a++) for(int b=a;b<41;b++){
        if(a==b&&a!=0)continue;
        Test t;t.z=40;t.full=one(41)-1;
        Graph target{};
        for(int i=0;i<=40;i++){
            auto perm=[&](int j){int v=pack(j);return v==a?b:v==b?a:v;};
            for(int j:Members{base[i]})if(i<j)flip(t.old,pack(i),pack(j));
            for(int j:Members{old[i]})if(i<j)flip(target,perm(i),perm(j));
        }
        int k=0;
        for(int i=0;i<40;i++)k+=num(t.old[i]&~target[i]);
        k/=2;
        if(k<2||k>6)continue;
        t.prepare();
        int j=0;
        Word ends=0;
        for(int i=0;i<80;i++){
            auto &d=t.links[i];
            if(!(target[d.a]&one(d.b))){ t.chosen[j++]=i; ends|=d.ends; }
        }
        assert(j==k);
        t.goal=target;
        t.candidate(k,ends);
        if(!t.matched)return 4;
        ++counts[k];
    }
    std::cout<<"controls";
    for(int k=2;k<=6;k++)std::cout<<" "<<counts[k];
    std::cout<<std::endl;
}
