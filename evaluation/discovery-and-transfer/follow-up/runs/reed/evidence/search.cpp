#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using Row=std::array<double,5>;
using Cloud=std::vector<Row>;
double dot(const Row&a,const Row&b){double s=0;for(int k=0;k<5;k++)s+=a[k]*b[k];return s;}
void normalize(Row&a){double s=std::sqrt(dot(a,a));for(double&v:a)v/=s;}
int main(int argc,char**argv){
 int n=argc>1?std::atoi(argv[1]):41;
 double seconds=argc>2?std::atof(argv[2]):18;
 std::mt19937_64 rng(245019);
 std::normal_distribution<double> normal;
 std::vector<Cloud> seeds;
 for(const char* name:{"d5","l5","q5","r5"}){
    std::ifstream input(std::string("run/work/")+name+".txt");
    Cloud seed(40);
    for(auto&row:seed) for(auto&v:row) input>>v;
    for(auto&row:seed) normalize(row);
    seeds.push_back(seed);
 }
 auto start=std::chrono::steady_clock::now();
 double best=1; int completed=0;
 for(int trial=0;;trial++){
  Cloud x(n),g(n),first(n),second(n);
  double noise=trial%6<4?0.018*(1+trial%4):0.0;
  for(int i=0;i<n;i++){
   for(int k=0;k<5;k++) x[i][k]=i<40&&noise>0?seeds[trial%4][i][k]+noise*normal(rng):normal(rng);
   normalize(x[i]);
  }
  for(int it=0;it<3500;it++){
   if(it%32==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>seconds){
     std::cout<<"completed trials: "<<completed<<", best max dot: "<<best<<"\n";
     return 0;
   }
   for(auto&row:g)row.fill(0);
   double highest=-1;
   for(int i=0;i<n;i++)for(int j=0;j<i;j++){
     double d=dot(x[i],x[j]);
     highest=std::max(highest,d);
     if(d<=.5)continue;
     for(int k=0;k<5;k++){
       g[i][k]+=(d-.5)*(x[j][k]-d*x[i][k]);
       g[j][k]+=(d-.5)*(x[i][k]-d*x[j][k]);
     }
   }
   if(highest<best){
     best=highest;
     std::ofstream out("run/work/best"+std::to_string(n)+".txt");
     out.precision(17);out<<best<<"\n";
     for(const auto&row:x){for(double v:row)out<<v<<" ";out<<"\n";}
   }
   if(highest<.5)return 0;
   double rate=.012/(1+.001*it);
   for(int i=0;i<n;i++){
    for(int k=0;k<5;k++){
      first[i][k]=.9*first[i][k]+.1*g[i][k];
      second[i][k]=.995*second[i][k]+.005*g[i][k]*g[i][k];
      x[i][k]-=rate*first[i][k]/(std::sqrt(second[i][k])+1e-10);
    }
    normalize(x[i]);
   }
  }
  completed++;
 }
}
