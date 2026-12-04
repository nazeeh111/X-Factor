#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>

constexpr int n = 41;
constexpr int d = 5;
using Array = std::array<double,n*d>;

double dot(const Array& x, const Array& y) {
    double s = 0;
    for (int i=0;i<n*d;i++) s += x[i]*y[i];
    return s;
}

void normalize(Array& x) {
    for (int i=0;i<n*d;i+=d) {
        double s = 0;
        for (int k=0;k<d;k++) s+=x[i+k]*x[i+k];
        s = 1/std::sqrt(s);
        for (int k=0;k<d;k++) x[i+k]*=s;
    }
}

double objective(const Array& x, Array& g, double threshold) {
    double f = 0;
    g.fill(0);
    for (int i=0;i<n*d;i+=d) for (int j=0;j<i;j+=d) {
        double s = 0;
        for (int k=0;k<d;k++) s+=x[i+k]*x[j+k];
        const double v = s-threshold;
        if (v<=0) continue;
        f += v*v/2;
        for (int k=0;k<d;k++) {
            g[i+k] += v*(x[j+k]-s*x[i+k]);
            g[j+k] += v*(x[i+k]-s*x[j+k]);
        }
    }
    return f;
}

double peak(const Array& x) {
    double maxdot = -1;
    for (int i=0;i<n*d;i+=d) for (int j=0;j<i;j+=d) {
        double s = 0;
        for (int k=0;k<d;k++) s+=x[i+k]*x[j+k];
        maxdot=std::max(maxdot,s);
    }
    return maxdot;
}

void minimize(Array& x, int iterations, double threshold) {
    Array g,h,p,y;
    double f=objective(x,g,threshold), alpha=0.6;
    for(int i=0;i<n*d;i++) p[i]=-g[i];
    for(int it=0;it<iterations;it++) {
        const double normg = dot(g,g);
        if (normg<1e-23 || f<1e-25) break;
        double slope=dot(g,p);
        if (slope>=-normg*0.01) {
            for(int i=0;i<n*d;i++) p[i]=-g[i];
            slope=-normg;
        }
        double next;
        alpha=std::min(2.0,alpha*1.4);
        while (true) {
            for(int i=0;i<n*d;i++) y[i]=x[i]+alpha*p[i];
            normalize(y);
            next=objective(y,h,threshold);
            if (next<=f+0.0001*alpha*slope || alpha<1e-9) break;
            alpha*=0.5;
        }
        if (next>=f) break;
        double beta=std::max(0.0,(dot(h,h)-dot(h,g))/normg);
        beta=std::min(beta,1.5);
        for(int i=0;i<n*d;i++) p[i]=beta*p[i]-h[i];
        f=next; g=h; x=y;
    }
}

int main(int argc, char** argv) {
    using Clock = std::chrono::steady_clock;
    const auto started=Clock::now();
    double duration = argc > 1 ? std::stod(argv[1]) : 30;
    std::mt19937_64 rng(20261204);
    std::normal_distribution<double> normal;
    double best=1;
    int restarts=0;
    Array incumbent{};
    while (std::chrono::duration<double>(Clock::now()-started).count()<duration) {
        Array x{};
        if (restarts==0) {
            int i=0;
            for(int a=0;a<d;a++) for(int b=0;b<a;b++)
                for(int s:{-1,1}) for(int t:{-1,1}) {
                    x[i*d+a]=s; x[i*d+b]=t; i++;
                }
            for(int k=0;k<d;k++) x[i*d+k]=normal(rng);
        } else if (restarts%2==0) {
            x=incumbent;
            double sigma=0.025*(1+(restarts%15));
            for(auto& a:x) a+=sigma*normal(rng);
        } else {
            for(auto& a:x) a=normal(rng);
        }
        normalize(x);
        minimize(x,900,0.5);
        double m=peak(x);
        if(m<best+0.005) {
            for(int s=0;s<8;s++) {
                minimize(x,450,m-std::max(0.00001,(m-0.50)*0.25));
                m=peak(x);
                if(m<=0.5) break;
            }
        }
        if(m<best) {
            incumbent=x;
            best=m;
            std::cout<<restarts<<" "<<std::setprecision(16)<<best<<std::endl;
            std::ofstream out("evidence/best_float.json");
            out<<std::setprecision(17)<<"{\"coordinates\":[";
            for(int i=0;i<n;i++) {
                if(i) out << ",";
                out<<"[";
                for(int k=0;k<d;k++) {
                    if(k) out << ",";
                    out<<x[i*d+k];
                }
                out<<"]";
            }
            out<<"]}\n";
        }
        restarts++;
        if (best<0.5-1e-12) break;
    }
    std::cout<<"restarts "<<restarts<<", best "<<std::setprecision(16)<<best<<std::endl;
}
