// Exact label checks for the adjusted threshold and chosen orientation.
// Tested at the input order. These are local forests, not long Q9 paths.
#define EXPERIMENT_AS_LIBRARY
#include SOLVER_FILE
#include "examples.hpp"
#include "extra.hpp"
#include <map>
namespace examples219 {
using namespace ind;
long totals[2]={},kept[2]={},specific[2]={},plus2[2]={},wid[2]={};
long cases=0,changed=0,smalltwo=0,negative=0,comparisons=0,second=0;
map<string,set<Mask>> required;
struct Raw {
    bool has[256]={},seen[256]={};
    int degree[256]={},frequency[8]={},vertices=0,edges=0,tiny=0;
    bool check(Mask a,Mask b){
        for(int i=0;i<256;i++)has[i]=bool((i<128?a:b)>>(i&127)&1);
        for(int i=0;i<256;i++)if(has[i]){
            ++vertices;
            for(int j=0;j<8;j++){
                int k=i^(1<<j);
                if(!has[k])continue;
                if(++degree[i]>2)return false;
                if(i<k){edges++;frequency[j]++;}
            }
        }
        for(int i=0;i<256;i++)if(has[i]&&!seen[i]){
            int stack[256]={i},k=1,size=0,twice=0;
            seen[i]=true;
            while(k){
                int p=stack[--k];size++;twice+=degree[p];
                for(int j=0;j<8;j++){
                    int z=p^(1<<j);
                    if(has[z]&&!seen[z]){
                        seen[z]=true;stack[k++]=z;
                    }
                }
            }
            if(twice!=2*size-2)return false;
            tiny+=size<=2;
        }
        return true;
    }
};
void verify(Mask a,Mask b,int mode){
    Raw raw;
    if(!raw.check(a,b)||raw.tiny>2||raw.edges<98)return;
    ensure(raw.vertices==111&&raw.frequency[7]==*min_element(raw.frequency,raw.frequency+8),"placement width");
    if(mode&&raw.edges!=98)return;
    Mask l=card(a)==55?a:b,h=card(a)==56?a:b;
    ensure(card(l)==55&&card(h)==56,"balanced control");
    int e=q7.count(l),f=q7.count(h);
    if(f<=42||(e>48&&e>f)){a=l;b=h;}
    else {a=h;b=l;}
    int n=card(a),t=raw.frequency[7];
    ensure(q7.count(b)<=basis::cap(n,q7.count(a)),"order cap");
    int z=n-55;
    ++totals[z];
    auto canonical=envelope::orderByDirection(q7.canonical(a));
    string file="m"+to_string(n)+"-"+to_string(q7.count(a))+".bin";
    required[file].insert(canonical);
    ensure(basis::active(a,n,q7.count(a))&(1<<t),"necessary initial profile");
    Partner trial;
    trial.exact=true;trial.witness=b;
    bool yes=trial.run(a,111,raw.edges,2,1<<t);
    if(!yes)return;
    ensure(trial.answer==b,"wrong exact mask");
    ++kept[z];specific[z]+=raw.edges==98;plus2[z]+=raw.tiny==2;
    wid[z]+=t>0;
    ensure(!trial.run(a,111,raw.edges+1,2,1<<t),"invented a further edge");
    ensure(!trial.run(a,111,raw.edges,2,1<<(t==0?1:t-1)),"invented a different width");
    negative+=2;
    if(raw.tiny==2)smalltwo++;
    cases++;
    ext::Bound other(ext::Set{{a,b}});
    auto direct=projected::Fast(other).run();
    if(cases<=24||cases%113==0){
        projected::agree(direct,other.analyze());
        comparisons++;
    }
    filter::Profile p;p.labels(a,b);
    ensure(direct.maximum<=p.bound(110),"opposite upper");
    second+=direct.byP[2]>max(direct.byP[0],direct.byP[1]);
    for(int j:{0,2,4}){
        Mask left=q7.flip(a,j),right=q7.flip(b,j);
        trial.witness=right;
        // Direction ordering is unchanged by translations.
        ensure(trial.run(left,111,raw.edges,2,1<<t)&&trial.answer==right,"lost translated witness");
        ++changed;
    }
}
void fixtures(Mask a,Mask b){
    verify(a,b,0);
    // Change one occupied label while preserving the seven-cube sizes,
    // the crossing labels and the edge directions used by the cut.
    for(int side=0;side<2;side++){
        Mask p=side?b:a,q=side?a:b;
        int accepted=0;
        for(Mask s=p&~q;s&&accepted<24;){
            int i=take(s);
            Mask y=p^one<Mask>(i);
            for(Mask u=~(p|q);u&&accepted<24;){
                int j=take(u);
                Mask v=y|one<Mask>(j);
                if(q7.count(v)+q7.count(q)+card(v&q)!=98)continue;
                if(!q7.ok(v))continue;
                Raw raw;
                if(!raw.check(v,q)||raw.tiny>2||raw.frequency[7]!=*min_element(raw.frequency,raw.frequency+8))continue;
                ++accepted;
                verify(v,q,1);
            }
        }
    }
}
void run(){
    for(auto row:testRows)fixtures(Mask(row.a)|(Mask(row.b)<<64),Mask(row.c)|(Mask(row.d)<<64));
    for(auto row:extraRows)fixtures(Mask(row.a)|(Mask(row.b)<<64),Mask(row.c)|(Mask(row.d)<<64));
    int catalogue=0;
    for(auto& [name,masks]:required){
        ifstream file(name,ios::binary);Word n=0;
        ensure(bool(file.read((char*)&n,8)),"read catalogue");
        catalogue+=masks.size();
        for(Word i=0;i<n;i++){
            Mask a;ensure(bool(file.read((char*)&a,16)),"read mask");
            masks.erase(a);
        }
        ensure(masks.empty(),"missing first side");
    }
    for(int z=0;z<2;z++)cout<<"Order "<<55+z<<" exact="<<totals[z]<<" retained="<<kept[z]<<" E98="<<specific[z]<<" small2="<<plus2[z]<<" positive="<<wid[z]<<endl;
    cout<<"Needed canonical masks="<<catalogue<<" translations="<<changed<<" negatives="<<negative<<" attachment comparisons="<<comparisons<<" larger with p2="<<second<<endl;
    ensure(totals[0]&&totals[1]&&catalogue&&kept[0]&&kept[1]&&negative==2*cases&&changed==3*cases&&comparisons,"meaningful checks");
#ifndef CONTROL_CHARGED
    ensure(specific[0]&&specific[1]&&smalltwo&&second,"new boundary coverage");
#endif
}
}
int main(){
    check219::init();
    examples219::run();
}
