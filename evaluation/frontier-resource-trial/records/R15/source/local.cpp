#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <functional>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
int index(Mask m) {
    uint64_t low=uint64_t(m);
    return low ? __builtin_ctzll(low) : 64+__builtin_ctzll(uint64_t(m>>64));
}
int population(Mask m) {
    return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(m>>64));
}
using Point=array<int,2>;
using Domains=array<Mask,46>;
struct Arc{int from,to; array<Mask,128> support;};
vector<int> input(const char* file){
    ifstream f(file); string s((istreambuf_iterator<char>(f)), {});
    vector<int> a;
    for(size_t i=0;i<s.size();) {
        if(!isdigit(s[i])){i++;continue;}
        size_t j=i;while(j<s.size()&&isdigit(s[j]))j++;
        a.push_back(stoi(s.substr(i,j-i)));i=j;
    }
    return a;
}
int d2(Point a,Point b) {
    int x=a[0]-b[0],y=a[1]-b[1];return x*x+y*y;
}
int main(int argc,char** argv){
    int budget=argc>1?atoi(argv[1]):100000;
    auto fixture=input("instance.json");
    auto initial=input("answer.json");
    int score=initial[0];
    int start=argc>2?atoi(argv[2]):3;
    int stop=argc>3?atoi(argv[3]):5;
    for(int r=start;r<=stop;r++){
        int goal=score+1;
        vector<Point> loc[46];
        Domains dom;
        for(int i=0;i<46;i++){
            Point center={initial[2*i+1],initial[2*i+2]};
            for(int ring=0;ring<=r;ring++) for(int x=-ring;x<=ring;x++) for(int y=-ring;y<=ring;y++){
                if(abs(x)+abs(y)!=ring)continue;
                Point p={center[0]+x,center[1]+y};
                bool ok=p[0]>=0 && p[1]>=0 && p[0]<fixture[0] && p[1]<fixture[0];
                for(size_t k=2;k<fixture.size();k+=3)
                    ok &= d2(p,{fixture[k],fixture[k+1]})>fixture[k+2]*fixture[k+2];
                if(ok) loc[i].push_back(p);
            }
            dom[i]=(Mask(1)<<loc[i].size())-1;
        }
        vector<Arc> arcs;
        vector<int> incoming[46];
        for(int i=0;i<46;i++)for(int j=0;j<46;j++)if(i!=j){
            Arc a={i,j,{}};
            bool restrictive=false;
            for(size_t k=0;k<loc[i].size();k++){
                for(size_t l=0;l<loc[j].size();l++)
                    if(d2(loc[i][k],loc[j][l])>=goal) a.support[k]|=Mask(1)<<l;
                restrictive|=a.support[k]!=dom[j];
            }
            if(restrictive){incoming[j].push_back((int)arcs.size());arcs.push_back(a);}
        }
        auto propagate=[&](Domains& state, vector<int>& queue){
            for(size_t move=0;move<queue.size();move++){
                int target=queue[move];
                for(int k:incoming[target]){
                    const Arc& a=arcs[k];
                    Mask old=state[a.from], next=0;
                    for(Mask choices=old;choices;choices&=choices-1){
                        int c=index(choices);
                        if(a.support[c]&state[target])next|=Mask(1)<<c;
                    }
                    if(!next)return false;
                    if(next!=old){
                        state[a.from]=next;
                        queue.push_back(a.from);
                    }
                }
            }
            return true;
        };
        int nodes=0;
        function<bool(Domains&)> dfs=[&](Domains& state){
            if(++nodes>budget)return false;
            int i=-1,width=129;
            for(int j=0;j<46;j++){
                int count=population(state[j]);
                if(count>1 && (count<width || (count==width && incoming[j].size()>incoming[i].size()))){
                    width=count;i=j;
                }
            }
            if(i<0)return true;
            for(Mask choices=state[i];choices && nodes<=budget;choices&=choices-1){
                Domains child=state;
                child[i]=choices&(-choices);
                vector<int> queue={i};
                if(propagate(child,queue)&&dfs(child)){state=child;return true;}
            }
            return false;
        };
        vector<int> all;
        for(int i=0;i<46;i++)all.push_back(i);
        bool found=propagate(dom,all)&&dfs(dom);
        cerr<<"radius "<<r<<", visited "<<nodes<<", found "<<found<<"\n";
        if(found){
            vector<Point> result;
            int value=1000000;
            for(int i=0;i<46;i++)result.push_back(loc[i][index(dom[i])]);
            for(int i=0;i<46;i++)for(int j=0;j<i;j++)value=min(value,d2(result[i],result[j]));
            FILE* f=fopen("candidate.tmp","w");
            fprintf(f,"{\"score\":%d,\"points\":[",value);
            for(int i=0;i<46;i++)fprintf(f,"%s[%d,%d]",i?",":"",result[i][0],result[i][1]);
            fprintf(f,"]}\n");fclose(f);rename("candidate.tmp","answer.json");
            cerr<<"score "<<value<<"\n";
            if(!getenv("REPLAY"))system("python3 clock.py seal");
            initial[0]=score=value;
            for(int i=0;i<46;i++)for(int d=0;d<2;d++)initial[2*i+1+d]=result[i][d];
        }
    }
}
