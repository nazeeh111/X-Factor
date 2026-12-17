#include <fstream>
#include "header.hpp"
}
int main(){
    phase1();
    std::ofstream out("build/catalog.txt");
    for(int d=0;d<=7;d++){
        int hist[65]={},wid[32]={};
        for(auto s:candidates[d]){
            out<<d<<" "<<U(s)<<" "<<U(s>>64)<<"\n";
            int e=0; array<int,7> c;
            W iso=0;
            for(W z=s;z;z&=z-1) if(!(full_adj[first(z)]&s)) iso|=z&-z;
            for(int i=0;i<7;i++)e+=c[i]=edges(s,i);
            hist[e]++;
            for(int t=max(0,size(iso)-2);t<=upper_width(c,e,d);++t) if(potential(d,e,t)) wid[t]++;
        }
        cout<<"v="<<64-d<<" hist ";
        for(int e=0;e<=64;e++)if(hist[e])cout<<e<<":"<<hist[e]<<" ";
        cout<<"widths ";
        for(int t=0;t<32;t++)if(wid[t])cout<<t<<":"<<wid[t]<<" ";
        cout<<std::endl;
    }
}
