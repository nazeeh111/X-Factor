/* Fixed-offset reduction. C99. One process, no threads. */
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>

static unsigned char *G;
static size_t space;
static long long visits, pairs, sections, events, mmax;
static int minimum, mw[7];

static void generate(int m,int u,int a,int b,int limit){
    if ((size_t)limit > space) {
        space = limit + 1024;
        G = realloc(G,space);
        assert(G != NULL);
    }
    G[0]=1;
    memset(G+1,0,m-1);
    for(int x=m;x<limit;++x) {
        G[x]=G[x-m] || (x>=u && G[x-u]) || (x>=a && G[x-a]) || (x>=b && G[x-b]);
    }
}
static void control(int m,int u,int a,int b,int c,int expectL,int expectD,int expectE){
    generate(m,u,a,b,c+m);
    int L=0,D=0,q=(c+m-1)/m;
    assert(!G[c-1]);
    for(int x=0;x<c;++x) L+=G[x];
    for(int x=c;x<c+m;++x) D+=G[x];
    int E=4*L-q*D+q*m-c;
    assert(L==expectL && D==expectD && E==expectE);
    printf("control m=%d u=%d a=%d b=%d c=%d L=%d D=%d E=%d\n",m,u,a,b,c,L,D,E);
}
static void runpair(int m,int k,int b,int cMin,int Q,int tail){
    int u=m+1,a=m+k;
    int end=Q*m;
    if(cMin>end) return;
    int size=end+m;
    generate(m,u,a,b,size);
    /* b must be primitive. The other three are strictly below 2m. */
    if(G[b-m] || G[b-u] || G[b-a]) return;
    ++pairs;
    if(tail) ++sections;
    if(m>mmax) mmax=m;
    visits+=size;
    int L=0,R=1; /* G[0,m) contains only zero */
    for(int c=1;c<=end;++c){
        L+=G[c-1];
        R+=G[c+m-1];
        if(c<cMin || G[c-1] || !G[c]) continue;
        int q=(c+m-1)/m,D=R-L;
        int E=4*L-q*D+q*m-c;
        ++events;
        if(E<minimum){
            minimum=E;
            int row[7]={m,b,c,q,L,D,E};
            memcpy(mw,row,sizeof row);
        }
        if(E<0){
            fprintf(stderr,"negative m=%d k=%d b=%d c=%d q=%d L=%d D=%d E=%d\n",m,k,b,c,q,L,D,E);
            exit(2);
        }
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    int lo=atoi(argv[1]),hi=atoi(argv[2]);
    assert(5<=lo && lo<=hi && hi<=24);
    control(200,306,307,310,800,19,20,-4);
    control(13,14,17,19,26,5,10,0);
    control(16,17,22,30,59,21,15,29);
    for(int k=lo;k<=hi;++k){
        clock_t start=clock();
        minimum=INT_MAX;
        visits=pairs=sections=events=mmax=0;
        for(int r=4;r<k;++r){
            int Q=2*r+2;
            for(int t=1;t<=r-3;++t){
                int d=t*k-r;
                for(int p=2;p<=r-t-1;++p){
                    for(int j=1;j<p;++j){
                        int base=Q*(j*k+d)+j;
                        /* One full period of m above base for each family. */
                        for(int m=k+1;m<=base+j;++m){
                            if((p*m-d)%j) continue;
                            int b=(p*m-d)/j;
                            if(b<=m+k || b>=3*m) continue;
                            int cMin=(p+t-1)*m+r+1;
                            if(cMin<=b) cMin=b+1;
                            runpair(m,k,b,cMin,Q,m>base);
                        }
                    }
                }
            }
        }
        assert(events && sections && minimum>=0);
        printf("k=%d pairs=%lld tail=%lld events=%lld maximum_m=%lld cells=%lld minimum_sample=(%d,%d,%d,%d,%d,%d,%d) cpu=%.4f\n",k,pairs,sections,events,mmax,visits,mw[0],mw[1],mw[2],mw[3],mw[4],mw[5],mw[6],(double)(clock()-start)/CLOCKS_PER_SEC);
        fflush(stdout);
    }
    free(G);
    return 0;
}
