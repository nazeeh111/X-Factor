// Check the face domains on an exact 112-vertex mask, and compare the
// counts before applying the endpoint bound on selected complete jobs.
#define TILE_LIBRARY
#include "more/blocks.cpp"
#undef TILE_LIBRARY
int main(){
    using namespace tile;
    init();
    ifstream file("more/high-56.bin",ios::binary);
    Word exact=0;
    for(int index: {0,192,228,229,847}){
        Mask a;
        file.seekg(8+16*index);ensure(bool(file.read((char*)&a,16)),"fixture input");
        Census s;
        Search direct(s);
        ensure(direct.run(a,0,13,0),"inapplicable fixture");
        cout<<"Index "<<index<<" unscreened ";s.show();
        if(index==192)ensure(s.seen==81155 && s.byT[0]==81058 && s.byT[1]==97,"positive counts");
        if(index==0)ensure(!s.seen,"negative count");
    }
    for(int index:{62,5028}){
        Mask a;
        file.seekg(8+16*index);ensure(bool(file.read((char*)&a,16)),"mixed fixture input");
        Census s;
        Split mixed(s);
        ensure(mixed.categorize(a,0,13,0)&&mixed.bouts>1,"mixed case not split");
        ensure(s.seen==Word(index==62?1765:923),"mixed fixture census changed");
        cout<<"Mixed index "<<index<<" batches="<<mixed.bouts<<" unscreened ";s.show();
    }
    // Perturb a single edge threshold in the folded test via the generic
    // exact witness solver for 64 complete masks.
    // This does not require any output from a long search.
    Mask a;
    file.seekg(8+16*192);ensure(bool(file.read((char*)&a,16)),"positive record");
    Census s;Search code(s);ensure(code.run(a,0,13,109),"screen");
    Partner opposite;
    opposite.exact=true;
    auto verify=[&](auto&& self,int depth,Search::State state)->void{
        if(depth==8){
            Mask b=0;
            for(int i=0;i<8;i++)b|=scatter(state.mask[i],i);
            Graph g;
            if(!g.inspect(a,b,7)||g.small>2||g.edges<99||g.uses[7]!=0)return;
            int first=q7.count(a);
            if(g.edges>2*first)return;
            Search::State selected{};
            for(int i=0;i<8;i++){
                for(unsigned r=0;r<code.opts[i].size();r++)
                    if(code.opts[i][r].mask==state.mask[i])selected.choices[i]=bit(r);
                ensure(selected.choices[i]!=0,"face choice omitted");
            }
            for(int j=0;j<3;j++){
                selected.limit[j]=code.d[j];
                for(int i=0;i<8;i++)if(!(i&(1<<j)))selected.limit[j]+=code.cap[i][j];
            }
            auto n=s.seen;
            code.threshold=0;code.walk(selected,0,0);
            ensure(s.seen==n+1,"exact face path lost or duplicated");
            opposite.witness=b;
            ensure(opposite.run(a,112,g.edges,g.small,1),"generic solver missed a face construction");
            ensure(!opposite.run(a,112,g.edges+1,g.small,1),"extra edge on fixed mask");
            ext::Bound bound(ext::Set{{a,b}});
            auto fast=projected::Fast(bound).run();
            if(exact<4)projected::agree(fast,bound.analyze());
            filter::Profile reference;reference.labels(a,b);
            ensure(reference.bound(109)>=fast.maximum,"early upper bound wrong");
            ++exact;
            return;
        }
        int f=code.order[depth];
        for(auto cand:code.opts[f]){
            if(cand.t)continue;
            bool ok=true;
            for(int k=0;k<3;k++){
                int z=f^(1<<k);
                if(state.mask[z]&cand.full){ok=false;break;}
            }
            if(!ok)continue;
            state.mask[f]=cand.mask;
            Mask current=0;
            for(int i=0;i<8;i++)current|=scatter(state.mask[i],i);
            if(!q7.ok(current))continue;
            self(self,depth+1,state);
            if(exact>=64)return;
        }
    };
    verify(verify,0,Search::State{});
    ensure(exact==64,"too few exact positives");
    cout<<"Independent partner and endpoint checks="<<exact<<" extra-edge negatives="<<exact<<endl;
}
