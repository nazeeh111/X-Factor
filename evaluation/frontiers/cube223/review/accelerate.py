"""Keep the unaccelerated calculation unchanged and build the second variant."""
from pathlib import Path
s=Path("partner.cpp").read_text()
def replace(a,b):
    global s
    if s.count(a)!=1: raise ValueError(a)
    s=s.replace(a,b)
replace("struct Option {",'#include "axes.hpp"\nstruct Option {')
replace("int capacity,contactCap,extra,covered,inside;","int capacity,contactCap,extra,covered,inside,maxWidth;")
replace("Pair A,H,iso,ends,dyad,weak,rich;","""Pair A,H,iso,ends,dyad,weak,rich;
    Pair partialWeak,partialRich;
    int weakSum,weakWidth;""")
replace("""        if(m>=first[c]){
            bins[c][m].push_back(Option{j,u,forbidden,p+q,q,extra,covered,min(supplied,2*(p+q)-m)});""","""        // Apply a directional incidence budget already for this colour.
        // For the weakest k axes, C can use only the truncated H degree
        // on those axes at untouched vertices. A retained contact in this
        // colour needs a distinct single source with such an H neighbour.
        int restricted=pop(u&partialWeak[z])+pop(u&partialRich[z])+pop(j&neighbors(single&partialWeak[z]));
        int maxWidth=(restricted+weakSum)/weakWidth;
        if(maxWidth<lo || maxWidth<m)return;
        if(m>=first[c]){
            bins[c][m].push_back(Option{j,u,forbidden,p+q,q,extra,covered,min(supplied,2*(p+q)-m),maxWidth});""")
replace("""        if(!active)return false;
        ++count.layers;""","""        if(!active)return false;
        int ceiling=projectionLimit(source,n,hi,lo,axisA);
        if(ceiling<lo)return false;
        active&=(1<<(ceiling+1))-1;
        if(!active)return false;
        hi=31-__builtin_clz(unsigned(active));
        rmin=10000;
        for(int w=lo;w<=hi;w++)if((1<<w)&active)rmin=min(rmin,lower[w]);
        // Any k axes suffice. Select the first min(4,n) by direction
        // count, breaking ties by axis. Our Q7 files are already sorted.
        int k=min(n,4);
        ensure(k>=2,"axis count");
        int remaining=(1<<n)-1;
        weakWidth=k-1;weakSum=0;
        partialWeak={};partialRich={};
        for(int r=0;r<k;r++){
            int i=__builtin_ctz(remaining);
            for(int j=i+1;j<n;j++)if((remaining&(1<<j))&&axisA[j]<axisA[i])i=j;
            weakSum+=axisA[i];remaining^=1<<i;
            for(int c=0;c<2;c++){
                Word y=along(H[1-c],i)&H[c];
                partialRich[c]|=partialWeak[c]&y;
                partialWeak[c]|=y;
            }
        }
        ++count.layers;""")
replace("if(l.inside<lower[t])continue;","if(l.inside<lower[t]||l.maxWidth<t)continue;")
replace("if(r.inside>=lower[t]&&join(l,r))","if(r.inside>=lower[t]&&r.maxWidth>=t&&join(l,r))")
Path("fast_partner.cpp").write_text(s)
for f in ("check","stress"):
    t=Path(f+".cpp").read_text().replace('"partner.cpp"','"fast_partner.cpp"').replace('ind::setup();','ind::setup();ind::initializeAxes();')
    Path("fast_"+f+".cpp").write_text(t)
