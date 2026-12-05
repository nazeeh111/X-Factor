#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
using namespace std;
struct Point{int x,y;};
int dist(Point a,Point b){int x=a.x-b.x,y=a.y-b.y;return x*x+y*y;}
vector<int> nums(const char* path){
    ifstream f(path); string s((istreambuf_iterator<char>(f)),{});vector<int> v;
    for(size_t i=0;i<s.size();) if(isdigit(s[i])){size_t j=i+1;while(j<s.size()&&isdigit(s[j]))++j;v.push_back(stoi(s.substr(i,j-i)));i=j;}else ++i;
    return v;
}
uint64_t rng=6730814043;
unsigned rand32(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return unsigned(rng);}
int quality(const vector<Point>& p){
    int q=1000000;
    for(int i=0;i<(int)p.size();++i)for(int j=0;j<i;++j)q=min(q,dist(p[i],p[j]));
    return q;
}
void save(const vector<Point>& p,int q){
    FILE* f=fopen("candidate.tmp","w");
    fprintf(f,"{\042score\042:%d,\042points\042:[",q);
    for(int i=0;i<(int)p.size();++i)fprintf(f,"%s[%d,%d]",i?",":"",p[i].x,p[i].y);
    fputs("]}\n",f);fclose(f);rename("candidate.tmp","candidate.json");cerr<<"score "<<q<<endl;
}
int main(int argc,char**argv){
    int rounds=argc>1?atoi(argv[1]):1000;
    if(argc>2)rng=strtoull(argv[2],nullptr,10);
    int mode=argc>3?atoi(argv[3]):0;
    auto in=nums("instance.json"),init=nums(argc>4?argv[4]:"incumbent.json");
    int side=in[0],n=in[1];
    vector<Point> allowed; bool valid[128][128]={};
    for(int x=0;x<side;++x)for(int y=0;y<side;++y){
        bool ok=true;
        for(int i=2;i<(int)in.size();i+=3) if(dist({x,y},{in[i],in[i+1]})<=in[i+2]*in[i+2])ok=false;
        if(ok){valid[x][y]=true;allowed.push_back({x,y});}
    }
    vector<Point> best;
    for(int i=1;i<(int)init.size();i+=2)best.push_back({init[i],init[i+1]});
    int qb=quality(best);save(best,qb);
    const int length=60000;
    vector<Point> elite=best; int eliteEnergy=100000000;
    for(int r=0;r<rounds;++r){
        vector<Point> p=(r%12 ? elite : best);
        if(r%51==50){
            p.clear(); vector<int> d(allowed.size(),1000000);
            for(int j=0;j<n;++j){
                int k=rand32()%allowed.size(),v=d[k];
                for(int z=0;z<1000;++z){int l=rand32()%allowed.size();if(d[l]>v){v=d[l];k=l;}}
                p.push_back(allowed[k]);
                for(int l=0;l<(int)d.size();++l)d[l]=min(d[l],dist(allowed[l],allowed[k]));
            }
        }
        int target=qb+1;
        while(true){bool possible=false;for(int a=0;a*a<=target;++a){int b=sqrt(target-a*a);if(a*a+b*b==target){possible=true;break;}}if(possible)break;++target;}

        array<int,32768> costs{};
        for(int d=0;d<target;++d)costs[d]= 3+int(pow(target-d,1.1));
        vector<int> stress(n,0);
        int weights[64][64];
        for(int i=0;i<n;++i)for(int j=0;j<=i;++j)weights[i][j]=weights[j][i]=1+rand32()%4;
        auto refresh=[&](){
            fill(stress.begin(),stress.end(),0);int e=0;
            for(int i=0;i<n;++i)for(int j=0;j<i;++j){int c=costs[dist(p[i],p[j])]*weights[i][j];stress[i]+=c;stress[j]+=c;e+=c;}
            return e;
        };
        int energy=refresh(),record=energy;
        double start=(r%6==0?11:r%6==1?30:r%6==2?18:r%6==3?46:r%6==4?72:5);

        const double end=0.8;
        double T=start,mult=exp(log(end/start)/length);
        for(int z=0;z<length;++z,T*=mult){
            int i=rand32()%n;unsigned roll=rand32()%100;
            if(energy>0 && roll<58 && stress[i]==0){i=rand32()%n;if(stress[i]==0)continue;}
            Point q;
            if(roll>97)q=allowed[rand32()%allowed.size()];
            else {
                int radius=roll<38?1:roll<73?2:roll<89?4:roll<95?8:14;
                q={clamp(p[i].x+int(rand32()%(2*radius+1))-radius,0,side-1),clamp(p[i].y+int(rand32()%(2*radius+1))-radius,0,side-1)};
                if(!valid[q.x][q.y]||(q.x==p[i].x&&q.y==p[i].y))continue;
            }
            int sum=0,changes[64];
            for(int j=0;j<n;++j){int c=costs[dist(q,p[j])]*weights[i][j];changes[j]=c;sum+=c;}
            sum-=changes[i];
            int delta=sum-stress[i];
            if(delta>0 && (delta>24*T || (double(rand32())+.5)/4294967296.0>exp(-delta/T)))continue;
            for(int j=0;j<n;++j)if(i!=j)stress[j]+=changes[j]-costs[dist(p[i],p[j])]*weights[i][j];
            stress[i]=sum;p[i]=q;energy+=delta;
            if(energy<record || z%128==0){
                record=min(record,energy);
                int canonical=0;
                for(int a=0;a<n;++a)for(int b=0;b<a;++b)canonical+=costs[dist(p[a],p[b])];
                if(canonical<=eliteEnergy && (canonical<eliteEnergy || rand32()%32==0)){
                    elite=p;
                    eliteEnergy=canonical;
                }
            }
            if(energy==0){
                int score=quality(p);
                if(score>qb){qb=score;best=p;elite=p;eliteEnergy=100000000;save(best,qb);}
                break;
            }
        }
        if(r%100==99)cerr<<r+1<<" target "<<target<<" eliteE "<<eliteEnergy<<endl;
    }
}
