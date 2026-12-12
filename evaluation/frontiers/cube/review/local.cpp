// Differential controls. Independently union all induced edges,
// enumerate low-dimensional splits, and compare the relaxed binary
// feasibility solver to every submask on a Q3 face.
#define COMPARE_ONLY
#include "parity.cpp"
bool independent(M s,int n,bool allow_cycles=false) {
    int p[16],d[16]={};
    iota(p,p+16,0);
    auto find=[&](int x){while(x!=p[x]) x=p[x];return x;};
    for(int x=0;x<(1<<n);++x) if(s&one<M>(x))
        for(int y=0;y<x;++y) if((s&one<M>(y)) && card(x^y)==1) {
            if(++d[x]>2||++d[y]>2) return false;
            int a=find(x),b=find(y);
            if(!allow_cycles&&a==b) return false;
            p[a]=b;
        }
    return true;
}
void binary() {
    int probes=0,ok=0;
    challenge::Trial t;
    for(M u=0;u<=255;u++) {
        int mx[9]; fill(mx,mx+9,-1);
        for(M r=u;;r=(r-1)&u) {
            if(independent(r,3,true)) {
                int e=q3.count(r);
                for(int v=0;v<=card(r);v++) mx[v]=max(mx[v],e);
            }
            if(!r) break;
        }
        for(int v=0;v<=8;v++) for(int b=0;b<=12;b++) {
            bool got=t.arbitrary(u,0,v,b);
            check(got==(mx[v]>=b),"binary residual disagreement");
            ++probes; ok+=got;
        }
    }
    cout<<"Q3 binary residual pairs="<<probes<<" accepted="<<ok<<" disagreements=0"<<endl;
}
void splits() {
    M splits=0,partials=0,tested=0;
    for(M x=0;x<=65535;++x) {
        bool ok=independent(x,4);
        check(ok==q4.ok(x),"component traversal disagreement");
        if(!ok) continue;
        int iso=0;
        for(M y=x;y;) iso+=(q4.adj[take(y)]&x)==0;
        for(int d=0;d<4;d++) for(int sign=0;sign<2;sign++) {
            ++splits;
            M A=0,B=0;
            for(M z=x;z;) {
                int j=take(z);
                int flat=(j&((1<<d)-1))|((j>>(d+1))<<d);
                if(((j>>d)&1)==sign) A|=one<M>(flat);
                else B|=one<M>(flat);
            }
            M C=q3.all^A, J=A&B, usable=0;
            int t=card(J), missed=0;
            for(M z=A&~J;z;) missed+=(q3.adj[take(z)]&A)==0;
            check(missed<=iso,"isolate restriction");
            for(M z=C;z;) {
                int i=take(z);
                if(q3.adj[i]&C) usable|=one<M>(i);
            }
            check(q3.count(J)==0&&q4.used(x,d)==t,"crossing geometry");
            bool least=true;
            int owe=0;
            for(int i=0;i<3;i++) {
                int a=q3.used(A,i);
                least&=t<=a+q3.used(B,i);
                owe+=max(0,t-a-q3.used(C,i));
            }
            if(least) {
                check(owe<=t,"whole-complement deficit");
                check(2*t<=3*q3.count(A)+8-2*card(A),"three-face cap");
            }
            for(M S=J;;S=(S-1)&J) {
                ++partials;
                M N=0,single=0;
                for(M z=C;z;) {
                    int i=take(z),k=card(q3.adj[i]&S);
                    if(k) N|=one<M>(i);
                    if(k==1) single|=one<M>(i);
                }
                int m=card(S);
                M U=C^N;
                check(card(N&B)<=min(m,(m+card(single))/2),"partial contact count");
                int extra=t+min(m,card(single&usable));
                check(q3.count(B)-q3.count(U&B)<=extra,"partial edge bound");
                if(least) {
                    int deficit=0;
                    for(int i=0;i<3;i++) deficit+=max(0,t-q3.used(A,i)-q3.used(U,i));
                    check(deficit<=extra,"partial direction deficit");
                }
                if(!S) break;
            }
            // Restrict the actual Q7-framed solver to this Q3 face.
            // Ignore absent coordinates by making their deficits zero.
            if(least && iso<=2) {
                ++tested;
                challenge::Trial tr;
                tr.prepare(A); tr.outside=C; tr.usable=usable;
                for(int i=3;i<7;i++) tr.terms[i]=t;
                check(tr.run(t,q4.count(x),card(x)),"lost true split");
                check(tr.dfs(J,0,0,0,max(0,card(tr.isolated)-2)),"lost actual crossings");
            }
        }
    }
    cout<<"Q4 oriented splits="<<splits<<" partial crossing subsets="<<partials
        <<" true least-direction tests="<<tested<<" violations=0"<<endl;
}
int main() { binary(); splits(); }
