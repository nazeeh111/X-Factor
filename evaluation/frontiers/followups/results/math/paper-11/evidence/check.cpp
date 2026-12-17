// Enumerate the two finite boxes of the proof. C++17, no external libraries.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

struct Stats {
    int64_t total=0, esum=0, shared=0, aligned=0;
    int minE=1000000000, m0=0, a0=0, b0=0, c0=0, L0=0, D0=0;
    int largest=0;
    vector<unsigned char> seen=vector<unsigned char>(230000,0);
    void accept(int m,int a,int b,int c,int L,int D,int E) {
        ++total;
        esum+=E;
        seen[c]=1;
        if(E<minE){
            minE=E; m0=m; a0=a; b0=b; c0=c; L0=L; D0=D;
        }
        if(E<0){
            cerr<<"negative "<<m<<' '<<a<<' '<<b<<' '<<c<<' '<<L<<' '<<D<<' '<<E<<endl;
            exit(1);
        }
    }
    void print(char box,int d){
        for(int c=0;c<int(seen.size());++c) if(seen[c]) largest=c;
        cout<<box<<' '<<d<<' '<<total<<' '<<esum<<' '<<shared<<' '<<aligned<<' '
            <<count(seen.begin(),seen.end(),1)<<' '<<largest<<' '
            <<(total?to_string(minE):"NA")<<' '<<m0<<' '<<a0<<' '<<b0<<' '<<c0<<' '<<L0<<' '<<D0<<endl;
    }
};

// a primitive by a % m != 0 in caller. Test b outside <m,a>.
bool primitive(int m,int a,int b) {
    for(int w=b;w>=0;w-=a) if(w%m==0) return false;
    return true;
}

void triple(Stats& z,int m,int a,int b,int lo,int hi){
    lo=max(lo,b/m+1);
    if(lo>hi || !primitive(m,a,b)) return;
    // level[r] is floor(w/m) for minimal representative w in this residue.
    // Higher levels than hi have identical effects for the entire scan.
    array<int,2600> level;
    fill_n(level.begin(),m,hi+1);
    int stop=(hi+1)*m;
    for(int y=0;y<stop;y+=b) for(int w=y;w<stop;w+=a){
        int r=w%m;
        level[r]=min(level[r],w/m);
    }
    int L=0,D=0;
    for(int r=0;r<m;++r){
        L+=max(0,lo-1-level[r]);
        D+=(level[r]<lo);
    }
    int64_t old=z.total;
    for(int q=lo;q<=hi;++q){
        int start=(q-1)*m+1;
        for(int r=0;r<m;++r){
            int h=level[r];
            L+=(h<q);
            D+=(h==q);
            int c=start+r;
            if(h>=q && c>b) z.accept(m,a,b,c,L,D,3*L-q*D+(m-1-r));
        }
        z.aligned+=(level[m-1]>=q); // q*m>b follows from lo
    }
    if(gcd(gcd(m,a),b)>1) z.shared+=z.total-old;
}

int main(int argc,char** argv){
    int first=1,last=6;
    if(argc==2) first=last=stoi(argv[1]);
    if(argc>2 || first<1 || last>6) return 2;
    cout<<"box d eligible sumE gcdGT1 aligned conductors maxC minE m a b c L D"<<endl;
    for(int d=first;d<=last;++d){
        Stats A,B;
        for(int m=2;m<=44*d;++m){
            int a=m+d;
            if(a%m==0) continue;
            for(int b=a+1;b<44*m;++b)
                triple(A,m,a,b,(m+d-1)/d,44);
        }
        A.print('A',d);
        for(int h=d+1;h<=d+23;++h) for(int m=2;m<87*h;++m){
            int a=m+d;
            if(a%m==0) continue;
            triple(B,m,a,m+h,m/h+1,min(87,(m-1)/d));
        }
        B.print('B',d);
    }
}
