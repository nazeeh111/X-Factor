/* The second possible order of residues. Reuse only the DP and endpoint test. */
#define main lower_driver
#include "fixed_offset.c"
#undef main
int main(int argc,char **argv){
    assert(argc==3);
    int lo=atoi(argv[1]),hi=atoi(argv[2]);
    assert(6<=lo && lo<=hi && hi<=24);
    control(200,306,307,310,800,19,20,-4);
    control(13,14,17,19,26,5,10,0);
    control(16,17,22,30,59,21,15,29);
    for(int k=lo;k<=hi;++k){
        clock_t start=clock();
        minimum=INT_MAX;
        int witness_a=0;
        visits=pairs=sections=events=mmax=0;
        for(int r=5;r<k;++r){
            int Q=2*r+2;
            for(int t=1;2*t<=r-3;++t){
                int d=t*k-r;
                for(int p=2;p<=r-2*t-1;++p){
                    for(int j=1;j<p;++j){
                        int base=Q*(j*k+d)+j;
                        for(int m=k+1;m<=base+j;++m){
                            if((p*m-d)%j) continue;
                            int a=(p*m-d)/j;
                            if(a<=m+1 || a>=2*m) continue;
                            int b=2*m+k;
                            int cMin=(p+2*t-1)*m+r+1;
                            if(cMin<=b) cMin=b+1;
                            int previous=minimum;
                            runpair(m,a-m,b,cMin,Q,m>base);
                            if(minimum<previous) witness_a=a;
                        }
                    }
                }
            }
        }
        assert(events && sections && minimum>=0);
        printf("upper k=%d pairs=%lld tail=%lld events=%lld maximum_m=%lld cells=%lld minimum_sample=(%d,%d,%d,%d,%d,%d,%d,%d) cpu=%.4f\n",k,pairs,sections,events,mmax,visits,mw[0],witness_a,mw[1],mw[2],mw[3],mw[4],mw[5],mw[6],(double)(clock()-start)/CLOCKS_PER_SEC);
        fflush(stdout);
    }
    free(G);
    return 0;
}
