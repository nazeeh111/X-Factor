// Exact B enumeration using parallel four-cube faces.
// The three low coordinate bits index the eight faces. The remaining four
// identify the labels within each face. Every completed assignment must pass
// the common occupancy and direction tests before its attachment is checked.
#define COMPARE_ONLY
#include "parity.cpp"
#include "observed.hpp"
#include "extension.hpp"
#include "bit_extension.hpp"
#include "screen.hpp"
#include <map>
#include <ctime>

namespace tile {
using namespace ind;
using U=uint32_t;
int E[65536],degree1[65536],degree2[65536],ndir[65536][4];
vector<int> good[9];
struct Row { U mask,once,full; int e,t; };
struct Entry {
    vector<Row> list[9];
    int highest=-1;
};
void init(){
    setup();projected::setup();initializeAxes();filter::init();
    for(int i=0;i<65536;i++){
        U once=0,twice=0;
        for(int j=0;j<4;j++){
            U p=q4.flip(i,j);
            twice|=once&p;once|=p;
            ndir[i][j]=q4.used(i,j);
            E[i]+=ndir[i][j];
        }
        degree1[i]=once&i;degree2[i]=twice&i;
        if(q4.ok(i))good[card(i)].push_back(i);
    }
}
map<U,Entry> entries;
Entry& entry(U a,U ban){
    auto key=a|(ban<<16);
    auto it=entries.find(key);
    if(it!=entries.end())return it->second;
    auto& out=entries[key];
    for(int n=8;n>=0;n--){
        for(int s:good[n]){
            if(s&ban)continue;
            if(!q5.ok(a|(M(s)<<16)))continue;
            U t=a&s;
            out.list[n].push_back({U(s),U(degree1[s]|t),U(degree2[s]|(degree1[s]&t)),E[s],pop(t)});
        }
        if(out.highest<0&&!out.list[n].empty())out.highest=n;
        if(out.highest>=0&&n<=out.highest-2)break;
    }
    return out;
}
int gather(Mask x,int k){int v=0;for(int i=0;i<16;i++)v|=int((x>>(8*i+k))&1)<<i;return v;}
Mask scatter(U m,int k){Mask v=0;while(m){int i=__builtin_ctz(m);m&=m-1;v|=Mask(1)<<(8*i+k);}return v;}
struct Census {
    Word nodes=0,leaves=0,passed=0,seen=0,evals=0,fixed=0,beyond[3]={};
    Word byT[16]={};
    int largest=-1,first=-1;
    void show(){
        cout<<"nodes="<<nodes<<" leaves="<<leaves<<" passed="<<passed<<" forests="<<seen<<" evals="<<evals
            <<" fixed="<<fixed<<" further109="<<beyond[0]<<" further110="<<beyond[1]<<" further111="<<beyond[2]<<" first="<<first<<" top="<<largest<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<" widths";
        for(int i=0;i<14;i++)cout<<" "<<byT[i];cout<<endl;
    }
};
ofstream additional;
struct Search {
    Mask A;
    int eA,d[7],lo,hi,threshold;
    U Af[8],blocked[8],inA[8];
    vector<Row> opts[8];
    Word allowed[8][64][3];
    int cap[8][3]{},rowCap[8][64][3]{};
    Word atLeast[8][64][3][9]{},rowReach[8][3][9]{},byJ[8][9]{};
    int tailMin[9]{},tailMax[9]{},rem[9][3]{};
    int possible=0;
    struct Part {int t,w,e;};
    // Pair the faces in each low direction separately. State[t][h]
    // holds a bit for every possible count in that low direction
    // after choosing t crossings and h high-direction B edges.
    bool profile(){
        int lower[16][57]{},upper[16][57]{};
        for(int j=0;j<3;j++){
            U state[16][57]={};
            state[0][0]=1;
            int seen=0;
            for(int f=0;f<8;f++)if((f>>j&1)==0){
                int z=f^(1<<j);
                vector<Part> parts;
                Word known[16][9]={};
                for(int i=0;i<int(opts[f].size());i++){
                    auto a=opts[f][i];Word live=allowed[f][i][j];
                    for(;live;){
                        int k=pull(live);auto b=opts[z][k];
                        int t=a.t+b.t,w=pop(a.mask&b.mask),h=a.e+b.e;
                        if(t>hi||((known[t][w]>>h)&1))continue;
                        known[t][w]|=bit(h);parts.push_back({t,w,h});
                    }
                }
                U next[16][57]={};
                for(int t=0;t<=hi;t++)for(int h=0;h<=14*seen;h++)if(state[t][h]){
                    for(auto p:parts)if(t+p.t<=hi)next[t+p.t][h+p.e]|=state[t][h]<<p.w;
                }
                for(int q=0;q<16;q++)std::copy_n(next[q],57,state[q]);
                seen++;
            }
            for(int t=lo;t<=hi;t++)for(int h=0;h<=56;h++){
                unsigned w=state[t][h]&(~0u<<max(0,t-d[j]));
                if(!w){lower[t][h]=999;continue;}
                lower[t][h]+=__builtin_ctz(w);upper[t][h]+=31-__builtin_clz(w);
            }
        }
        for(int t=lo;t<=hi;t++)for(int h=0;h<=56;h++)
            if(h+lower[t][h]<=eA && h+upper[t][h]>=99-eA-t){
                possible|=1<<t;
            }
        if(!possible)return false;
        lo=__builtin_ctz(unsigned(possible));hi=31-__builtin_clz(unsigned(possible));
        int chosen=255;
        for(int idx=7;idx>=0;idx--){
            int q=order[idx];chosen^=1<<q;
            for(int j=0;j<3;j++){
                int z=q^(1<<j);
                rem[idx][j]=rem[idx+1][j]+((chosen>>z&1)?cap[q][j]:0);
            }
        }
        return true;
    }
    Census& stats;
    explicit Search(Census& a):stats(a){}
    struct State {
        Word choices[8];
        U once[8],full[8],mask[8];
        int counts[3],e,t,limit[3],idx[8];
    };
    int order[8]={0,1,3,2,4,5,7,6};
    void complete(const State& s){
        ++stats.leaves;
        if(s.e>eA||s.t<lo||s.t>hi||s.e+eA+s.t<99)return;
        for(int i=0;i<3;i++)if(d[i]+s.counts[i]<s.t)return;
        for(int j=0;j<4;j++)if(d[j+3]<s.t){
            int b=0;for(int f=0;f<8;f++)b+=ndir[s.mask[f]][j];
            if(d[j+3]+b<s.t)return;
        }
        ++stats.passed;
        int bound=-1;
        filter::Profile pre;
        if(threshold){
            pre.fromRows(s,Af,blocked,inA);
            bound=pre.bound(threshold);
            stats.first=max(stats.first,bound);
            if(bound<threshold && stats.passed%10000){
                stats.largest=max(stats.largest,bound);
                return;
            }
        }
        ++stats.fixed;
        Mask B=0;
        for(int i=0;i<8;i++)B|=scatter(s.mask[i],i);
        Graph g;
        if(!g.inspect(A,B,7)||g.small>2)return;
        ensure(g.edges==s.e+eA+s.t&&g.vertices==112&&g.uses[7]==s.t,"complete shape");
        stats.seen++;stats.byT[s.t]++;
        if(threshold){
            ext::Bound b(ext::Set{{A,B}});
            int top=bound;
            filter::Profile direct;direct.labels(A,B);
            for(int k=0;k<2;k++)ensure(direct.h[k]==pre.h[k]&&direct.j[k]==pre.j[k]&&direct.iso[k]==pre.iso[k],"raw packing");

            if(top>=threshold||stats.passed%10000==0){
                stats.evals++;
                int exact=projected::Fast(b).run().maximum;
                ensure(exact<=top,"wrong contact maximum");
                top=exact;
            }
            stats.largest=max(stats.largest,top);
            if(top>=threshold){
                for(int i=0;i<3;i++)stats.beyond[i]+=top>=109+i;
                additional.write(reinterpret_cast<const char*>(&A),16);
                additional.write(reinterpret_cast<const char*>(&B),16);
                ensure(bool(additional),"saving potential attachments");
            }
        }
    }
    // For each adjacent pair in a low direction the running limit uses
    // the maximum intersection of any compatible rows, then the maximum
    // with one fixed, and finally the actual one. Choosing a row can only
    // decrease that bound. The other partial tests use the same principle.
    void walk(State& s,int chosen,int step){
        stats.nodes++;
        if(step>=2){
            int need=max(lo,s.t);
            if(s.counts[0]+rem[step][0]+d[0]<need ||
               s.counts[1]+rem[step][1]+d[1]<need ||
               s.counts[2]+rem[step][2]+d[2]<need)return;
        }
        if(step==8){complete(s);return;}
        if(step>=2){
            int w=max(lo,s.t),h=s.e+tailMax[step],l=s.e+tailMin[step];
            int cap=hi;
            for(int k=0;k<3;k++){
                cap=min(cap,s.limit[k]);
                h+=s.limit[k]-d[k]-s.counts[k];
                l+=max(0,w-d[k]-s.counts[k]);
            }
            if(l>eA||h+eA+cap<99)return;
        }
        int f=order[step];Word choices=s.choices[f];
        int want=max(lo,s.t);
        for(int j=0;j<3;j++){
            int z=f^(1<<j);
            if(chosen&(1<<z)){
                int need=want-s.limit[j]+rowCap[z][s.idx[z]][j];
                if(need>8)return;
                if(need>0)choices&=atLeast[z][s.idx[z]][j][need];
            }else{
                int need=want-s.limit[j]+cap[f][j];
                if(need>8)return;
                if(need>0)choices&=rowReach[f][j][need];
            }
        }
        if(!choices)return;
        if(step>=2&&s.t<lo){
            int possible=s.t;
            for(int h=step+1;h<8;h++){
                int z=order[h];
                for(int q=1;q<=8&&(s.choices[z]&byJ[z][q]);q++)possible++;
            }
            int add=lo-possible;
            if(add>8)return;
            if(add>0)choices&=byJ[f][add];
        }
        for(;choices;){
            int i=pull(choices);
            Row r=opts[f][i];
            if(s.t+r.t>hi)continue;
            State p=s;p.idx[f]=i;
            p.e+=r.e;p.t+=r.t;
            U full=r.full,once=r.once;
            bool ok=true;
            for(int k=0;k<3;k++){
                int z=f^(1<<k);
                if(!(chosen&(1<<z))){
                    p.limit[k]+=rowCap[f][i][k]-cap[f][k];
                    if(p.limit[k]<p.t || !(p.choices[z]&=allowed[f][i][k])){ok=false;break;}
                    continue;
                }
                U same=r.mask&p.mask[z];
                p.limit[k]+=pop(same)-rowCap[z][s.idx[z]][k];
                if(p.limit[k]<p.t || (same&(full|p.full[z]))){ok=false;break;}
                full|=once&same;once|=same;
                p.full[z]|=p.once[z]&same;p.once[z]|=same;
                p.counts[k]+=pop(same);p.e+=pop(same);
            }
            if(!ok)continue;
            p.mask[f]=r.mask;p.full[f]=full;p.once[f]=once;
            if(p.e>eA)continue;
            walk(p,chosen|(1<<f),step+1);
        }
    }
    bool run(Mask a,int from,int to,int cutoff){
        A=a;eA=q7.count(a);lo=max(from,99-2*eA);hi=min({13,to,2*eA/7});threshold=cutoff;
        for(int j=0;j<7;j++)d[j]=q7.used(a,j);
        if(hi<lo)return true;
        for(int j=0;j<8;j++)Af[j]=gather(A,j);
        State state{};
        for(int f=0;f<8;f++){
            U once=degree1[Af[f]],twice=degree2[Af[f]];
            for(int j=0;j<3;j++){
                U inter=Af[f]&Af[f^(1<<j)];twice|=once&inter;once|=inter;
            }
            blocked[f]=twice;inA[f]=once;
            auto& x=entry(Af[f],twice);
            if(x.highest!=7)return false;
            opts[f].clear();
            for(auto r:x.list[7])if(r.t<=hi)opts[f].push_back(r);
            if(opts[f].size()>64)return false;
            state.choices[f]=opts[f].size()==64?~Word(0):bit(opts[f].size())-1;
        }
        return visit(state);
    }
    bool visit(State state){
        for(int i=7;i>=0;i--){
            int f=order[i];
            int lb=100,ub=0;
            for(auto a:opts[f]){lb=min(lb,a.e);ub=max(ub,a.e);}
            tailMin[i]=tailMin[i+1]+lb;tailMax[i]=tailMax[i+1]+ub;
        }
        for(int f=0;f<8;f++)for(int i=0;i<int(opts[f].size());i++){
            auto a=opts[f][i];
            if(a.t>8)return false;
            for(int v=0;v<=a.t;v++)byJ[f][v]|=bit(i);
            for(int j=0;j<3;j++){
                int z=f^(1<<j);Word possible=0;
                for(int k=0;k<int(opts[z].size());k++){
                    auto b=opts[z][k];U overlap=a.mask&b.mask;
                    if(overlap&(a.full|b.full))continue;
                    if(E[overlap]>0)continue;
                    // These four Q4 sets form an induced Q6 forest.
                    if(pop(overlap)+pop(Af[f]&Af[z])>1 ||
                      (overlap&&(a.t&&b.t))){
                        M l=Af[f]|(M(a.mask)<<16),r=Af[z]|(M(b.mask)<<16);
                        if(!q6.ok(l|(r<<32)))continue;
                    }
                    possible|=bit(k);
                    cap[f][j]=max(cap[f][j],pop(overlap));
                    rowCap[f][i][j]=max(rowCap[f][i][j],pop(overlap));
                    for(int v=0;v<=pop(overlap);v++)atLeast[f][i][j][v]|=bit(k);
                }
                allowed[f][i][j]=possible;
                for(int v=0;v<=rowCap[f][i][j];v++)rowReach[f][j][v]|=bit(i);
            }
        }
        if(!profile())return true;
        for(int j=0;j<3;j++){
            state.limit[j]=d[j];
            for(int f=0;f<8;f++)if(!(f&(1<<j)))state.limit[j]+=cap[f][j];
        }
        walk(state,0,0);
        return true;
    }
};
}

namespace tile {
// In additional cases the eight local maxima sum to 56, 57, or 58.
// Enumerate where to spend the resulting order deficit. When a list
// contains more than 64 rows, visit all chunks of at most 64 separately.
struct Split{
    Mask source;int eA,lo,hi,extra,cutoff;
    U af[8],blocked[8],in[8]; int top[8];
    vector<Row> permitted[8][3],choose[8];
    int bouts=0;
    Census& all;
    explicit Split(Census& a):all(a){}
    bool categorize(Mask a,int from,int to,int goal){
        source=a;cutoff=goal; eA=q7.count(a);lo=max(from,99-2*eA);hi=min({13,to,2*eA/7});
        if(hi<lo)return true;
        extra=-56;
        for(int i=0;i<8;i++)af[i]=gather(a,i);
        for(int i=0;i<8;i++){
            U once=degree1[af[i]],twice=degree2[af[i]];
            for(int j=0;j<3;j++){U g=af[i]&af[i^(1<<j)];twice|=once&g;once|=g;}
            blocked[i]=twice;in[i]=once;
            auto& record=entry(af[i],twice);
            top[i]=record.highest;
            for(int r=0;r<=2&&r<=record.highest;r++){
                auto& dst=permitted[i][r];
                for(auto item:record.list[record.highest-r])if(item.t<=hi){
                    if(item.t>8)return false;
                    dst.push_back(item);
                }
                sort(dst.begin(),dst.end(),[](const Row& a,const Row& b){return (a.t==b.t)?a.mask<b.mask:a.t<b.t;});
            }
            extra+=top[i];
        }
        if(extra>2||extra<0)return false;
        assign(0,extra,0,0);
        return true;
    }
    void assign(int f,int delta,int tmin,int tmax){
        if(f==8){
            if(delta||tmax<lo||tmin>hi)return;
            Search job(all);job.A=source;job.eA=eA;job.lo=lo;job.hi=hi;job.threshold=cutoff;
            for(int k=0;k<7;k++)job.d[k]=q7.used(source,k);
            Search::State state{};
            int first=0;
            for(int i=0;i<8;i++){
                job.Af[i]=af[i];job.blocked[i]=blocked[i];job.inA[i]=in[i];
                job.opts[i]=choose[i];
                state.choices[i]=choose[i].size()==64?~Word(0):bit(choose[i].size())-1;
                if(choose[i].size()<choose[first].size())first=i;
            }
            for(int& x:job.order)x^=first;
            ensure(job.visit(state),"unsupported row");
            bouts++;
            return;
        }
        for(int loss=0;loss<=delta;loss++){
            auto& list=permitted[f][loss];
            for(int off=0;off<int(list.size());off+=64){
                int n=min(off+64,int(list.size()));
                if(tmin+list[off].t>hi)break;
                choose[f].assign(list.begin()+off,list.begin()+n);
                assign(f+1,delta-loss,tmin+list[off].t,tmax+list[n-1].t);
            }
        }
    }
};
}
namespace tile {
int loss(Mask a){
    unsigned parts[8];for(int f=0;f<8;f++)parts[f]=gather(a,f);
    int sum=-56;
    for(int f=0;f<8;f++){
        unsigned once=degree1[parts[f]],twice=degree2[parts[f]];
        for(int k=0;k<3;k++){
            unsigned both=parts[f]&parts[f^(1<<k)];
            twice|=once&both;once|=both;
        }
        sum+=entry(parts[f],twice).highest;
    }
    return sum;
}
void storeMasks(const char* file,const vector<Mask>& masks){
    ensure(!ifstream(file,ios::binary),"catalogue exists");
    ofstream out(file,ios::binary);Word n=masks.size();
    out.write(reinterpret_cast<const char*>(&n),8);
    for(auto a:masks)out.write(reinterpret_cast<const char*>(&a),16);
    out.close();ensure(bool(out),"writing groups");
}
void groups(){
    ifstream in("more/other.bin",ios::binary);Word n;
    ensure(bool(in.read(reinterpret_cast<char*>(&n),8)),"other input");
    vector<Mask> special,ordinary;
    Word hist[56][2]={{}};
    for(Word i=0;i<n;i++){
        Mask a;ensure(bool(in.read(reinterpret_cast<char*>(&a),16)),"other input short");
        int e=q7.count(a);
        bool take=false;
        if(e>=49){
            int delta=loss(a);
            take=delta>=0 && delta<=2;
        }
        (take?special:ordinary).push_back(a);hist[e][int(take)]++;
    }
    ensure(in.peek()==char_traits<char>::eof(),"trailing other catalogue");
    storeMasks("more/mixed.bin",special);storeMasks("more/remaining.bin",ordinary);
    cout<<"Other="<<n<<" mixed="<<special.size()<<" remaining="<<ordinary.size()<<endl;
    for(int e=44;e<=55;e++)cout<<"e="<<e<<" mixed="<<hist[e][1]<<" remaining="<<hist[e][0]<<endl;
}
}
#ifndef TILE_LIBRARY
int main(int argc,char** argv){
    using namespace tile;
    init();
    string mode=argc>1?argv[1]:"regular";
    if(mode=="groups"){groups();return 0;}
    ensure(mode=="regular"||mode=="mixed","bad mode");
    ifstream input("more/"+mode+".bin",ios::binary);
    Word count=0;
    ensure(bool(input.read(reinterpret_cast<char*>(&count),8)),"input");
    Word lo=argc>2?stoull(argv[2]):0,hi=argc>3?stoull(argv[3]):count;
    ensure(lo<hi && hi<=count,"interval");
    string filename="more/"+mode+"-"+to_string(lo)+"-"+to_string(hi)+".bin";
    ensure(!ifstream(filename,ios::binary),"output exists");
    additional.open(filename,ios::binary);ensure(bool(additional),"opening observations");
    input.seekg(8+lo*16);
    cout<<mode<<" interval ["<<lo<<","<<hi<<") of "<<count<<endl;
    Census stats;
    for(Word i=lo;i<hi;i++){
        Mask a;
        ensure(bool(input.read(reinterpret_cast<char*>(&a),16)),"short input");
        if(mode=="regular"){
            for(int f=0;f<8;f++){
                int w=gather(a,f);
                ensure(card(w)==7&&q4.count(w)==6&&q4.ok(w),"face is not a path of order seven");
            }
            Search code(stats);
            ensure(code.run(a,0,13,109),"unsupported regular record");
        }else{
            Split code(stats);
            ensure(code.categorize(a,0,13,109),"unsupported mixed record");
        }
        if(i<5 || (i+1)%250==0){
            additional.flush();ensure(bool(additional),"flush");
            cout<<"Completed through index "<<i+1<<" ";stats.show();
        }
    }
    additional.close();ensure(bool(additional),"closing observations");
    cout<<mode<<" completed ["<<lo<<","<<hi<<") of "<<count<<" records="<<filename<<endl;
    stats.show();
}
#endif
