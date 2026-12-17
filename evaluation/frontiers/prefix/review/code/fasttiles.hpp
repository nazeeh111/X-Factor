// Exact B enumeration using parallel four-cube faces.
// The three low coordinate bits index the eight faces. The remaining four
// identify the labels within each face. Every completed assignment must pass
// the common occupancy and direction tests before its attachment is checked.
#define EXPERIMENT_AS_LIBRARY
#include <map>
#include "direct3.cpp"
#include "more/doublecharge.hpp"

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
    joint::initialize();
    check219::init();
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
            <<" fixed="<<fixed<<" further110="<<beyond[0]<<" further111="<<beyond[1]<<" further112="<<beyond[2]<<" first="<<first<<" top="<<largest<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<" widths";
        for(int i=0;i<14;i++)cout<<" "<<byT[i];cout<<endl;
    }
};
#include "both_energy.hpp"

struct Search {
    Mask A;
    int eA,maxF,d[7],lo,hi,threshold;
    U Af[8],blocked[8],inA[8];
    vector<Row> opts[8];
    Word allowed[8][64][3];
    int cap[8][3]{},rowCap[8][64][3]{};
    Word atLeast[8][64][3][9]{},rowReach[8][3][9]{},byJ[8][9]{};
    int tailMin[9]{},tailMax[9]{},rem[9][3]{};
    static constexpr int levels=joint::K;
    int local[8][64][levels]={},remainingCost[9][levels]={};
    int saving[8][64][levels]={},remainingSaving[9][levels]={};
    int savingTwo[8][64][levels]={},remainingTwo[9][levels]={};
    int possible=0;
    Word sumEdge[14]={};
    Word needsLow[14][57]={};
    Word excludes[8][16]{};
    Word widthMask(int lo,int hi){
        if(lo>hi||lo>56||hi<0)return 0;
        return (bit(min(hi,56)+1)-1)&(~Word(0)<<max(0,lo));
    }
    struct Part {int t,w,e;};
    // Pair the faces in each low direction separately. State[t][h]
    // holds a bit for every possible count in that low direction
    // after choosing t crossings and h high-direction B edges.
    unsigned lowSize[8]={},highSize[8]={};
    const Energy* energyTable=nullptr;
    bool preliminary(){
        energyTable=&boundRows(Af,blocked,inA,opts);
        int tLo=0,tHi=0,hLo=0,hHi=0;
        for(int f=0;f<8;f++){
            int a=8,b=0,c=8,h=0;
            for(const auto& v:opts[f]){
                a=min(a,v.t);b=max(b,v.t);
                c=min(c,v.e);h=max(h,v.e);
            }
            tLo+=a;tHi+=b;hLo+=c;hHi+=h;
        }
        unsigned valid=0;
        for(int t=max(tLo,lo);t<=min(tHi,hi);t++){
            int extra=0;
            for(int j=0;j<3;j++)extra+=max(0,t-d[j]);
            for(int h=hLo;h<=min(hHi,maxF-extra);h++)
                if(energyTable->minimum[t][h]<=eA+t+maxF){
                    valid|=1u<<t;break;
                }
        }
        if(!valid)return false;
        lo=__builtin_ctz(valid);hi=31-__builtin_clz(valid);
        return true;
    }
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
        const auto& energy=*energyTable;
        for(int t=lo;t<=hi;t++)for(int h=0;h<=56;h++)
            if(h+lower[t][h]<=maxF && eA+t+min(maxF,h+upper[t][h])>=energy.minimum[t][h]){
                possible|=1<<t;sumEdge[t]|=bit(h);
                int low=max(0,energy.minimum[t][h]-eA-t-h);
                ensure(low<=56,"index support");
                needsLow[t][low]|=bit(h);
            }
        if(!possible)return false;
        for(int t=lo;t<=hi;t++)
            for(int i=1;i<=56;i++)needsLow[t][i]|=needsLow[t][i-1];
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
        int counts[3],e,t,limit[3],idx[8],spent[levels],save[levels],saveTwo[levels];
    };
    int order[8]={0,1,3,2,4,5,7,6};
    void complete(const State& s){
        ++stats.leaves;
        if(s.e>maxF||s.t<lo||s.t>hi||s.e+eA+s.t<98)return;
        for(int i=0;i<3;i++)if(d[i]+s.counts[i]<s.t)return;
        for(int j=0;j<4;j++)if(d[j+3]<s.t){
            int b=0;for(int f=0;f<8;f++)b+=ndir[s.mask[f]][j];
            if(d[j+3]+b<s.t)return;
        }
        int xmin=max(1,220-2*(eA+s.e+s.t));
        for(int r=0;r<levels;r++)if(s.spent[r]-s.saveTwo[r]+(5-joint::mu[r]-joint::nu[r])*xmin>220)return;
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
        ensure(g.edges==s.e+eA+s.t&&g.vertices==111&&g.uses[7]==s.t,"complete shape");
        stats.seen++;stats.byT[s.t]++;
        if(threshold){
            ext::Bound b(ext::Set{{A,B}});
            int top=bound;
            filter::Profile direct;direct.labels(A,B);
            for(int k=0;k<2;k++)ensure(direct.h[k]==pre.h[k]&&direct.j[k]==pre.j[k]&&direct.iso[k]==pre.iso[k],"raw packing");

            if(top>=threshold||stats.passed%10000==0){
                stats.evals++;
                auto directResult=projected::Fast(b).run();int exact=directResult.maximum;
                ensure(exact<=top,"wrong contact maximum");
                top=exact;
            }
            stats.largest=max(stats.largest,top);
            if(top>=threshold){
                for(int i=0;i<3;i++)stats.beyond[i]+=top>=110+i;
                cout<<"Residual "<<hex<<Word(A>>64)<<' '<<Word(A)<<' '<<Word(B>>64)<<' '<<Word(B)<<dec
                    <<" width="<<g.uses[7]<<" edges="<<g.edges<<" cap="<<top<<endl;
            }
        }
    }
    // For each adjacent pair in a low direction the running limit uses
    // the maximum intersection of any compatible rows, then the maximum
    // with one fixed, and finally the actual one. Choosing a row can only
    // decrease that bound. The other partial tests use the same principle.
    void walk(State& s,int chosen,int step){
        stats.nodes++;
        int want=max(lo,s.t);
        int maxOther=0,minOther=0;
        int bound=min({hi,s.limit[0],s.limit[1],s.limit[2]});
        if(step>=2){
            int need=want;
            if(s.counts[0]+rem[step][0]+d[0]<need ||
               s.counts[1]+rem[step][1]+d[1]<need ||
               s.counts[2]+rem[step][2]+d[2]<need)return;
        }
        if(step==8){complete(s);return;}
        if(step>=2){
            int floor=98;
            for(int r=0;r<levels;r++){
                int u=s.spent[r]+remainingCost[step][r]-max({s.saveTwo[r],s.save[r]+remainingSaving[step][r],remainingTwo[step][r]});
                int g=5-joint::mu[r]-joint::nu[r];
                if(u+g>220)return;
                floor=max(floor,(220*(g-1)+u+2*g-1)/(2*g));
            }
            int b=s.e-s.counts[0]-s.counts[1]-s.counts[2],h=b+tailMax[step],l=b+tailMin[step];
            for(int k=step+1;k<8;k++){
                int z=order[k];
                maxOther+=opts[z][63-__builtin_clzll(s.choices[z])].t;
                minOther+=opts[z][__builtin_ctzll(s.choices[z])].t;
            }
            int z=order[step];
            bound=min(bound,s.t+maxOther+opts[z][63-__builtin_clzll(s.choices[z])].t);
            want=max(want,s.t+minOther+opts[z][__builtin_ctzll(s.choices[z])].t);
            int sum=s.limit[0]+s.limit[1]+s.limit[2]-d[0]-d[1]-d[2];
            want=max(want,floor-eA-min(maxF,h+sum));
            for(;want<=bound;want++){
                int low=max(s.counts[0],want-d[0])+max(s.counts[1],want-d[1])+max(s.counts[2],want-d[2]);
                if(needsLow[want][min(56,sum)]&widthMask(max(l,floor-eA-want-sum),min(h,maxF-low)))break;
            }
            if(want>bound)return;
        }
        int f=order[step];Word choices=s.choices[f];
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
        if(step>=2){
            int add=want-s.t-maxOther;
            int top=bound-s.t-minOther;
            if(add>8||top<0)return;
            if(add>0)choices&=byJ[f][add];
            if(top<8)choices&=~byJ[f][top+1];
        }
        for(;choices;){
            int i=pull(choices);
            Row r=opts[f][i];
            if(s.t+r.t>hi||s.e+r.e>maxF)continue;
            if(step==7){
                int t=s.t+r.t;
                int horizontal=s.e+r.e-s.counts[0]-s.counts[1]-s.counts[2];
                if(!(sumEdge[t]&bit(horizontal)))continue;
                int size=s.e+r.e;
                for(int j=0;j<3;j++)size+=pop(r.mask&s.mask[f^(1<<j)]);
                if(size>maxF||size+eA+t<energyTable->minimum[t][horizontal])continue;
            }
            State p=s;p.idx[f]=i;
            p.e+=r.e;p.t+=r.t;
            for(int q=0;q<levels;q++){
                p.spent[q]+=local[f][i][q];
                p.saveTwo[q]=max({p.saveTwo[q],p.save[q]+saving[f][i][q],savingTwo[f][i][q]});
                p.save[q]=max(p.save[q],saving[f][i][q]);
            }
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
            if(p.e>maxF)continue;
            p.mask[f]=r.mask;p.full[f]=full;p.once[f]=once;
            const int chosenNow=chosen|(1<<f);
            if(step>=1 && step<7){
                auto forbid=[&](int cell,unsigned extra){
                    if(!extra)return true;
                    for(int k=0;k<3;k++){
                        int z=cell^(1<<k);
                        if(chosenNow&(1<<z))continue;
                        Word blocked=0;
                        for(unsigned q=extra;q;q&=q-1)blocked|=excludes[z][__builtin_ctz(q)];
                        if(!(p.choices[z]&=~blocked))return false;
                    }
                    return true;
                };
                if(!forbid(f,full&~r.full))continue;
                for(int k=0;k<3;k++){
                    int z=f^(1<<k);
                    if((chosen&(1<<z))&&!forbid(z,p.full[z]&~s.full[z])){ok=false;break;}
                }
                if(!ok)continue;
            }
            walk(p,chosen|(1<<f),step+1);
        }
    }
    bool visit(State state){
        for(auto& group:opts)if(!is_sorted(group.begin(),group.end(),[](const Row& a,const Row& b){return a.t<b.t;}))
            stable_sort(group.begin(),group.end(),[](const Row& a,const Row& b){return a.t<b.t;});
        if(!preliminary())return true;
        for(int i=7;i>=0;i--){
            int f=order[i];
            int lb=100,ub=0;
            for(auto a:opts[f]){lb=min(lb,a.e);ub=max(ub,a.e);}
            tailMin[i]=tailMin[i+1]+lb;tailMax[i]=tailMax[i+1]+ub;
        }
        for(int f=0;f<8;f++)for(int i=0;i<int(opts[f].size());i++){
            auto a=opts[f][i];
            if(a.t>8)return false;
            for(unsigned m=a.mask;m;m&=m-1)excludes[f][__builtin_ctz(m)]|=bit(i);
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
        for(int q=0;q<levels;q++)state.spent[q]=-2*joint::lam[q];
        for(int i=7;i>=0;i--){
            int f=order[i];
            int small[levels]={999,999,999,999},discount[levels]={999,999,999,999},discountTwo[levels]={999,999,999,999};
            for(int j=0;j<int(opts[f].size());j++){
                joint::bound(Af[f],opts[f][j].mask,blocked[f],inA[f],local[f][j],saving[f][j],savingTwo[f][j]);
                for(int q=0;q<levels;q++){
                    small[q]=min(small[q],local[f][j][q]);
                    discount[q]=min(discount[q],local[f][j][q]-saving[f][j][q]);
                    discountTwo[q]=min(discountTwo[q],local[f][j][q]-savingTwo[f][j][q]);
                }
            }
            for(int q=0;q<levels;q++){
                remainingCost[i][q]=remainingCost[i+1][q]+small[q];
                remainingSaving[i][q]=max(remainingSaving[i+1][q],small[q]-discount[q]);
                remainingTwo[i][q]=max({remainingTwo[i+1][q],remainingSaving[i+1][q]+small[q]-discount[q],small[q]-discountTwo[q]});
            }
        }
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
// At most two vertices of loss over the eight local maxima.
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
        source=a;cutoff=goal;eA=q7.count(a);int lim=basis::cap(size128(a),eA);lo=max(from,98-eA-lim);hi=min({13,to,(eA+lim)/7});
        if(hi<lo)return true;
        extra=-(111-size128(a));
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
            Search job(all);job.A=source;job.eA=eA;job.maxF=basis::cap(size128(source),eA);job.lo=lo;job.hi=hi;job.threshold=cutoff;
            for(int k=0;k<7;k++)job.d[k]=q7.used(source,k);
            Search::State state{};
            int first=0;
            for(int i=0;i<8;i++){
                job.Af[i]=af[i];job.blocked[i]=blocked[i];job.inA[i]=in[i];
                job.opts[i]=choose[i];
                state.choices[i]=choose[i].size()==64?~Word(0):bit(choose[i].size())-1;
                if(choose[i].size()<choose[first].size())first=i;
            }
            // If one face has far more options, leave it for the end.
            int last=0;
            for(int f=1;f<8;f++)if(choose[f].size()>choose[last].size())last=f;
            if(choose[last].size()>2*choose[first].size())first=last^6;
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
    int sum=-(111-size128(a));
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
}
