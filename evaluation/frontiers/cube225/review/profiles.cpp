// Diagnostic to predict the submitted counts, using independent Q7 classes.
// No part of independent.cpp imports this code.
#define main independent_exclusion
#include "independent.cpp"
#undef main

namespace diagnostic {
int best[65536], label[128][128];
void setup() {
    int legal[65536];
    for(int s=0;s<65536;s++) {
        int e,iso,t;
        legal[s]=rerun::genuine(s&255,s>>8,3,e,iso,t)?e:-1;
        // Each submask is no larger than the carrier in numeric order.
        for(int m=s;m;m=(m-1)&s) best[s]=max(best[s],legal[m]);
    }
    for(int s=0;s<128;s++) if(card(s)==4) for(int x=0;x<128;x++) {
        int pos=0;
        for(int side=1;side>=0;side--) for(int i=0;i<7;i++) if(((s>>i)&1)==side)
            label[s][x]|=((x>>i)&1)<<(pos++);
    }
}

// For each edge-sorted permutation test all translations as explicit xor.
// The first four axes of a minimum image determine its profile result.
int canonicalFour(H x,const int *c,const int *order) {
    int p[7]={0,1,2,3,4,5,6};
    H bestImage=~H(0);
    int result=-1;
    do {
        bool ok=true;
        for(int i=0;i<7;i++) if(c[p[i]]!=order[i]) { ok=false; break; }
        if(!ok) continue;
        int s=0,v[128],n=0;
        for(int i=0;i<4;i++) s|=1<<p[i];
        for(H y=x;y;) {
            int a=take(y),b=0;
            for(int i=0;i<7;i++) b|=((a>>p[i])&1)<<i;
            v[n++]=b;
        }
        for(int shift=0;shift<128;shift++) {
            H test=0;
            for(int i=0;i<n;i++) test|=one<H>(v[i]^shift);
            if(test<bestImage) { bestImage=test; result=s; }
        }
    } while(next_permutation(p,p+7));
    check(result>=0,"no sorted permutation");
    return result;
}

void report(int a,const set<H>& classes) {
    int old=0,all=0,scalar=0,lower=0,upper=0,selected=0;
    for(H x:classes) {
        check(card(x)==a,"class size");
        int d=64-a,b=114-a,e=0,iso=0,c[7],order[7];
        for(int i=0;i<7;i++) {
            c[i]=order[i]=q7.used(x,i);
            e+=c[i];
        }
        sort(order,order+7);
        int s3=order[0]+order[1]+order[2],s4=s3+order[3];
        for(H y=x;y;) iso+=!(q7.adj[take(y)]&x);
        int widths=0,matched=0,low=1000,high=-1,profile[128]={},chosen=-1;
        for(int t=0;t<=15;t++) {
            int cap=b-max(1,(t+1)/2);
            if(a==b) cap=min(cap,e);
            int pay=0;
            for(int v:c) pay+=max(0,t-2*v-d);
            if(e+cap<7*t || e+cap+t<101 || pay>t) continue;
            ++widths;
            if(2*t>3*s3+2*d || 3*t>3*s4+2*d) continue;
            ++matched;
            if(iso>t+2) continue;
            ++scalar;
            if(high<0) {
                for(int s=0;s<128;s++) if(card(s)==4) {
                    int r=0;
                    for(int i=0;i<7;i++) if(s&(1<<i)) r+=c[i];
                    if(r!=s4) continue;
                    int face[8]={};
                    for(H y=~x;y;) {
                        int v=label[s][take(y)];
                        face[v>>4]|=1<<(v&15);
                    }
                    for(int m:face) r+=best[m];
                    profile[s]=r;
                    low=min(low,r); high=max(high,r);
                }
            }
            lower+=3*t<=low; upper+=3*t<=high;
            if(3*t<=low) ++selected;
            if(low<3*t && 3*t<=high) {
                if(chosen<0) chosen=canonicalFour(x,c,order);
                check(profile[chosen]>0,"unrecognized axis set");
                selected+=3*t<=profile[chosen];
            }
        }
        check(widths>0,"no width in class");
        old+=matched!=0;
        all+=widths;
    }
    cout<<"v="<<a<<" classes="<<classes.size()<<" scalarClasses="<<old
        <<" widths="<<all<<" afterScalarIsolates="<<scalar
        <<" profileRange=["<<lower<<","<<upper<<"] ties="<<upper-lower
        <<" selected="<<selected<<endl;
}
}
int main() {
    small();
    rerun::floors();
    diagnostic::setup();
    for(int a=64;a>=57;--a) {
        challenge::Layer{}.run(a);
        diagnostic::report(a,challenge::sample[a]);
    }
    return 0;
}
