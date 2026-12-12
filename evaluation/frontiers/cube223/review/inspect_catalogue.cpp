// Check every emitted Q7 file with disjoint sets on ordinary labels.
// No code from the catalogue generator is imported.
#include "partner.cpp"
namespace ind {
int necessary(const Graph& g,int total,int goal,int quota) {
    int a=g.vertices,b=total-a,d=64-a,m=0;
    for(int t=0;t<=14;t++) {
        if(g.small>quota+t)continue;
        int f=max({0,goal-t-g.edges,7*t-g.edges});
        if(g.edges+f+t>=total||f>=b||2*g.edges+t>2*a||2*f+t>2*b)continue;
        // The i-pairs in the complement number edges_i(A)+(64-a).
        int debt=0;
        for(int i=0;i<7;i++)debt+=max(0,t-2*g.uses[i]-d);
        if(debt<=t)m|=1<<t;
    }
    return m;
}
void audit(int a){
    ifstream f("q7-"+to_string(a)+".bin",ios::binary);
    Word n;f.read((char*)&n,sizeof n);
    ensure(bool(f),"file unreadable");
    Mask last=0;
    Word balanced100=0,balanced99=0,widths=0,hist[65]={};
    for(Word j=0;j<n;j++){
        Mask A;
        f.read((char*)&A,sizeof A);
        ensure(bool(f)&&A>last,"file truncated or duplicate");
        last=A;
        Graph g;ensure(g.inspect(A,0,7)&&g.vertices==a,"invalid Q7 mask");
        ensure(is_sorted(g.uses,g.uses+7),"unsorted image");
        int m=necessary(g,113,100,2);ensure(m,"no eligible scalar width");
        int x=necessary(g,112,100,1),y=necessary(g,112,99,2);
        ensure((x&~y)==0&&(y&~m)==0,"failure of relaxed-width containment");
        widths+=pop(m);balanced100+=x!=0;balanced99+=y!=0;
        hist[g.edges]++;
    }
    ensure(f.peek()==char_traits<char>::eof(),"trailing bytes");
    cout<<"Q7 size="<<a<<" masks="<<n<<" scalar widths="<<widths
        <<" scalar 112/100/1 masks="<<balanced100<<" scalar 112/99/2 masks="<<balanced99<<" distribution";
    for(int k=0;k<=64;k++)if(hist[k])cout<<" e"<<k<<"="<<hist[k];
    cout<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
}
}
int main(){for(int a=64;a>=57;a--)ind::audit(a);}
