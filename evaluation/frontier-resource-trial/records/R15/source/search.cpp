#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Layout = vector<int>;
int side,n,stride;
vector<int> offsets[8];
vector<bool> allowed;
vector<int> legal;
mt19937 rng(73891);
vector<int> numbers(const char* path) {
    ifstream f(path); string s((istreambuf_iterator<char>(f)), {});
    vector<int> v;
    for(size_t i=0;i<s.size();) {
        if(isdigit(s[i])) {size_t j=i; while(j<s.size() && isdigit(s[j])) ++j; v.push_back(stoi(s.substr(i,j-i))); i=j;}
        else ++i;
    }
    return v;
}
int minspace(const Layout& p,const vector<int>& ds) {
    int score=999999;
    for(int i=0;i<n;i++) for(int j=0;j<i;j++) score=min(score,ds[p[i]-p[j]+stride*stride]);
    return score;
}
int main(int argc,char**argv) {
    if(argc>1) rng.seed(atoi(argv[1]));
    int iterations=argc>2?atoi(argv[2]):2000000000;
    auto v=numbers("instance.json");
    side=v[0]; n=v[1]; stride=2*side;
    vector<int> ds(2*stride*stride+1,999999);
    for(int y=1-side;y<side;y++) for(int x=1-side;x<side;x++) ds[y*stride+x+stride*stride]=x*x+y*y;
    allowed.resize(stride*side);
    for(int y=0;y<side;y++) for(int x=0;x<side;x++) {
        bool ok=true;
        for(size_t i=2;i<v.size();i+=3) {
            int dx=x-v[i],dy=y-v[i+1]; if(dx*dx+dy*dy<=v[i+2]*v[i+2]) ok=false;
        }
        if(ok) {allowed[y*stride+x]=true; legal.push_back(y*stride+x);}
    }
    for(int r=1;r<8;r++) for(int x=-r;x<=r;x++) for(int y=-r;y<=r;y++)
        if(x||y) offsets[r].push_back(y*stride+x);
    auto initial=numbers("answer.json");
    Layout best(n), p(n);
    for(int i=0;i<n;i++) best[i]=initial[2*i+1]+stride*initial[2*i+2];
    int record=minspace(best,ds),target=record+1;
    auto save=[&](int it) {
        FILE* out=fopen("candidate.tmp","w");
        fprintf(out,"{\"score\":%d,\"points\":[",record);
        for(int i=0;i<n;i++) fprintf(out,"%s[%d,%d]",i?",":"",best[i]%stride,best[i]/stride);
        fprintf(out,"]}\n");fclose(out);rename("candidate.tmp","answer.json");
        cerr<<"score "<<record<<" at move "<<it<<"\n";
        if(!getenv("REPLAY")) system("python3 clock.py seal");
    };
    Layout localBest=best;
    if(argc>6 && atoi(argv[6])){
        auto baseline=numbers("incumbent.json");
        for(int i=0;i<n;i++) localBest[i]=baseline[2*i+1]+stride*baseline[2*i+2];
        target=atoi(argv[6]);
    }
    p=localBest;
    vector<float> weights(ds.size()), per(n);
    int distinct=0, phase=0, successes=0;
    auto setweights=[&](){
        for(size_t i=0;i<ds.size();i++){
            float gap=sqrtf(target)-sqrtf(ds[i]);
            weights[i]=gap>0?gap*gap:0;
        }
    };
    auto recalc=[&](){
        fill(per.begin(),per.end(),0);
        for(int i=0;i<n;i++) for(int j=0;j<i;j++){
          float w=weights[p[i]-p[j]+stride*stride];per[i]+=w;per[j]+=w;
        }
    };
    setweights();recalc();
    const int base=argc>3?atoi(argv[3]):250000;
    const float heat=argc>4?atof(argv[4]):0.42;
    bool cluster=argc>5 && atoi(argv[5]);
    vector<int> membership(n), group;
    // All pair penalties internal to a rigid translation are unchanged.
    auto translated=[&](int chosen,float t) {
      int step=offsets[1][rng()%offsets[1].size()];
      int rad=14+rng()%20;
      fill(membership.begin(),membership.end(),0);
      group.clear();
      for(int k=0;k<n;k++) if(ds[p[k]-p[chosen]+stride*stride]<rad*rad) {
          int q=p[k]+step;
          if(q<0 || q>=(int)allowed.size() || !allowed[q]) return;
          membership[k]=1;
          group.push_back(k);
      }
      float delta=0;
      for(int k:group) for(int j=0;j<n;j++) if(!membership[j]) {
          int index=p[k]-p[j]+stride*stride;
          delta+=weights[index+step]-weights[index];
      }
      if(delta<=0 || generate_canonical<float,24>(rng)<expf(-delta/t)){
          for(int k:group) {
              for(int j=0;j<n;j++) if(!membership[j]){
                  int index=p[k]-p[j]+stride*stride;
                  float change=weights[index+step]-weights[index];
                  per[j]+=change;
                  per[k]+=change;
              }
              p[k]+=step;
          }
      }
    };
    for(int it=1;it<=iterations;it++){
        if(phase==0) {
            if(distinct%5==0) p=localBest;
            recalc();
        }
        int span=base*(1+distinct%5);
        float t=heat*powf(0.02f,float(phase)/span)*(1+0.25f*(distinct%4));
        int i=rng()%n;
        if((rng()&3)!=0){
            int a=rng()%n,b=rng()%n;
            if(per[a]>per[i])i=a;
            if(per[b]>per[i])i=b;
        }
        if(cluster && rng()%32==0) translated(i,t);
        int old=p[i],dest;
        if((rng()&127)==0)dest=legal[rng()%legal.size()];
        else{
            unsigned z=rng()%100;
            int r=z<49?1:z<82?2:z<94?3:z<98?5:7;
            auto& choices=offsets[r];
            dest=old+choices[rng()%choices.size()];
        }
        if(dest>=0 && dest<(int)allowed.size() && allowed[dest] && dest!=old){
            float oldE=0,newE=0;
            for(int j=0;j<n;j++) if(j!=i) {
                oldE+=weights[old-p[j]+stride*stride];
                newE+=weights[dest-p[j]+stride*stride];
            }
            float delta=newE-oldE;
            if(delta<=0 || generate_canonical<float,24>(rng)<expf(-delta/t)){
                p[i]=dest;
                per[i]=newE;
                for(int j=0;j<n;j++) if(j!=i){
                   per[j]+=weights[dest-p[j]+stride*stride]-weights[old-p[j]+stride*stride];
                }
                if((cluster || newE==0) && (++successes&127)==0){
                    int score=minspace(p,ds);
                    if(score>=target){
                        localBest=p;
                        if(score>record){best=p;record=score;save(it);}
                        target=score+1;setweights();recalc();phase=distinct=0;
                    }
                }
            }
        }
        if(++phase>=span){phase=0;distinct++;}
    }
}
