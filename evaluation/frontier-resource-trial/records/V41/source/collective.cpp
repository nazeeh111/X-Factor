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
    const int length=180000;
    vector<vector<Point>> archive{best};
    for(int r=0;r<rounds;++r){
        vector<Point> p=r%4==0?best:archive[rand32()%archive.size()];
        if(r%53==52){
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
        if(r%8==1) target-=2+rand32()%9;
        if(r%8==3) target-=2+rand32()%6;
        array<int,32768> costs{};
        for(int d=0;d<target;++d)costs[d]= (r%3==1 ? 10+int(pow(target-d,1.30)) : (target-d)*(target-d)+10);
        vector<int> stress(n,0);
        auto refresh=[&](){
            fill(stress.begin(),stress.end(),0);int e=0;
            for(int i=0;i<n;++i)for(int j=0;j<i;++j){int c=costs[dist(p[i],p[j])];stress[i]+=c;stress[j]+=c;e+=c;}
            return e;
        };
        int energy=refresh(),record=energy;
        double start=(r%6==0?33:r%6==1?65:r%6==2?120:r%6==3?200:r%6==4?450:800);
        if(r%3==1)start=pow(start,.68);
        const double end=mode==1?0.9:0.35;
        double T=start,mult=exp(log(end/start)/length);
        for(int z=0;z<length;++z,T*=mult){
            int i=rand32()%n;unsigned roll=rand32()%100;
            if(z%155==0){
                auto trial=p;
                int dx=int(rand32()%5)-2,dy=int(rand32()%5)-2;
                int radius=12+rand32()%32;
                int shape=rand32()%4;
                for(int j=0;j<n;++j){
                    int ax=abs(p[i].x-p[j].x),ay=abs(p[i].y-p[j].y);
                    if((shape==0?ax*ax+ay*ay:shape==1?ax*ax:shape==2?ay*ay:max(ax,ay)*max(ax,ay))>radius*radius)continue;
                    Point q={clamp(p[j].x+dx,0,side-1),clamp(p[j].y+dy,0,side-1)};
                    if(valid[q.x][q.y])trial[j]=q;
                }
                int trialEnergy=0;
                for(int j=0;j<n;++j)for(int k=0;k<j;++k)trialEnergy+=costs[dist(trial[j],trial[k])];
                int delta=trialEnergy-energy;
                if(trialEnergy==0){
                    int score=quality(trial);
                    if(score>=qb-8){
                        if(archive.size()<100)archive.push_back(trial);
                        else archive[rand32()%archive.size()]=trial;
                    }
                    if(score>qb){qb=score;best=trial;save(best,qb);}
                    break;
                }
                if((delta<=0 || (delta<24*T && (double(rand32())+.5)/4294967296.0<exp(-delta/T)))){
                    p.swap(trial);
                    energy=refresh();
                    record=min(record,energy);
                }
            }
            if(energy>0 && roll<58 && stress[i]==0){i=rand32()%n;if(stress[i]==0)continue;}
            Point q;
            if(roll>97)q=allowed[rand32()%allowed.size()];
            else {
                int radius=roll<38?1:roll<73?2:roll<89?4:roll<95?8:14;
                q={clamp(p[i].x+int(rand32()%(2*radius+1))-radius,0,side-1),clamp(p[i].y+int(rand32()%(2*radius+1))-radius,0,side-1)};
                if(!valid[q.x][q.y]||(q.x==p[i].x&&q.y==p[i].y))continue;
            }
            int sum=0,changes[64];
            for(int j=0;j<n;++j){int c=costs[dist(q,p[j])];changes[j]=c;sum+=c;}
            sum-=changes[i];
            int delta=sum-stress[i];
            if(delta>0 && (delta>24*T || (double(rand32())+.5)/4294967296.0>exp(-delta/T)))continue;
            for(int j=0;j<n;++j)if(i!=j)stress[j]+=changes[j]-costs[dist(p[i],p[j])];
            stress[i]=sum;p[i]=q;energy+=delta;
            record=min(record,energy);
            if(energy==0){
                int score=quality(p);
                if(score>=qb-8){
                    if(archive.size()<100)archive.push_back(p);
                    else archive[rand32()%archive.size()]=p;
                }
                if(score>qb){qb=score;best=p;save(best,qb);}
                break;
            }
        }
        if(r%500==499)cerr<<r+1<<" target "<<target<<" minE "<<record<<endl;
    }
}
