#include "direct.hpp"
// Check the explicitly stated finite ranges. Iterating q in reverse finds first K independently.
int main() {
    for(int d=1;d<=6;++d) {
        Totals a,big,small,large,shorts;
        for(int m=2;m<=44*d;++m)for(int b=m+d+1;b<44*m;++b)
            a.run(m,d,b,1+(m-1)/d,44,-1,true);
        a.report("11,23-A",d);
        for(int m=2;m<87*(d+23);++m)for(int b=m+d+1;b<=m+d+23;++b)
            big.run(m,d,b,1+m/(b-m),min(87,(m-1)/d),-1,true);
        big.report("11,23-B",d);
        if(d<2)continue;
        for(int m=2;m<=42*d;++m)for(int b=m+d+1;b<42*m;++b)
            small.run(m,d,b,1+(m-1)/d,42);
        small.report("09-small",d);
        if(d>=3) {
            // Enumerate b by a collision of bands (K-1)d < la-jb <= Kd.
            // Group possible l by (j,b,m) implicitly in this direct b search.
            for(int m=2;m<42*42*d-d;++m){
                int last=min(42,(m-1)/d);
                int a=m+d;
                for(int b=a+1;b<=min(42*42*d,42*m-1);++b) {
                    U first=0,many=0;
                    for(int w=b;w<(last-1)*m;w+=b) {
                        int dlt=a*(1+w/m)-w;
                        int k=(dlt+d-1)/d;
                        if(k<=last) {
                            U key=U(1)<<k;
                            many|=(first&key);first|=key;
                        }
                    }
                    if(many)large.run(m,d,b,__builtin_ctzll(many),last);
                }
            }
            large.report("09-large",d);
        }
        for(int q=4;q<100;++q)for(int m=2;m<=d*q;++m){
            int cap=0;
            for(int width=2;width<=m && width<=q+1;++width){
                int rowdebt=width*max(0,q-1-((width-1)*(m+d)-1)/m);
                int remain=d*(d-1)-1-rowdebt;
                if(remain<0)continue;
                int p=max(1,width-remain);
                if(p*(p+1)<=2*m)
                    cap=max(cap,p==1?q*m-1:min(q*m-1,(q*m+m-1)/(p-1)));
            }
            for(int b=m+d+1;b<=cap;++b)shorts.run(m,d,b,q,q);
        }
        shorts.report("08,10-small",d);
    }
}
