
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>
using V = std::array<double,5>;
double dot(const V &a,const V &b){double s=0;for(int k=0;k<5;++k)s+=a[k]*b[k];return s;}
void normalize(V &a){double n=std::sqrt(dot(a,a));for(double &t:a)t/=n;}
int main(int argc,char **argv){
 std::mt19937_64 gen(61357); std::normal_distribution<double> gauss;
 constexpr int n=41;
 std::array<V,n> x,m,v,grad;
 std::vector<V> seeds;
 FILE *input=std::fopen("run/work/seeds.txt","r"); V row;
 while(std::fscanf(input,"%lf %lf %lf %lf %lf",&row[0],&row[1],&row[2],&row[3],&row[4])==5){normalize(row); seeds.push_back(row);}
 std::fclose(input);
 double best=1.0; int trials=std::atoi(argv[1]);
 for(int it=0;it<trials;++it){
   m={}; v={};
   for(int i=0;i<n;++i){
     bool seed=it%2==0 && i<40;
     for(int k=0;k<5;++k)x[i][k]=seed?seeds[((it/2)%4)*40+i][k]+0.065*gauss(gen):gauss(gen);
     normalize(x[i]);
   }
   for(int step=1;step<=4500;++step){
     grad={}; double largest=-1.0;
     for(int i=0;i<n;++i)for(int j=0;j<i;++j){
       double d=dot(x[i],x[j]);largest=std::max(largest,d);
       double err=std::max(0.0,d-(step<3500?0.4999:0.495));
       if(err>0)for(int k=0;k<5;++k){grad[i][k]+=err*x[j][k];grad[j][k]+=err*x[i][k];}
     }
     if(largest<best){
       best=largest;
       if(step%100==0 || best <0.5) std::fprintf(stderr,"trial %d step %d best %.12f\n",it,step,best);
       if(best<0.5){ FILE *f=std::fopen("run/work/41.txt","w");for(const auto &a:x){for(double val:a)std::fprintf(f,"%.17g ",val);std::fputc('\n',f);}std::fclose(f); return 0;}
     }
     double rate=step<2500?0.019:step<3500?0.006:0.0015;
     for(int i=0;i<n;++i){
       double rad=dot(grad[i],x[i]);
       for(int k=0;k<5;++k){
         double g=grad[i][k]-rad*x[i][k];
         m[i][k]=0.88*m[i][k]+0.12*g;
         v[i][k]=0.99*v[i][k]+0.01*g*g;
         x[i][k]-=rate*m[i][k]/(std::sqrt(v[i][k])+1e-8);
       }
       normalize(x[i]);
     }
   }
   std::printf("%d %.12f\n",it,best);std::fflush(stdout);
 }
}
