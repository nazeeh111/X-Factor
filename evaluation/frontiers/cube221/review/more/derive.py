"""Wrap the independently completed search with an observer. Preserve its source."""
from pathlib import Path
src=Path("fast_partner.cpp").read_text()
def swap(old,new):
    global src
    if src.count(old)!=1:raise ValueError(old)
    src=src.replace(old,new)
swap('struct Partner {','struct Partner {\n    void (*observe)(Mask,Mask,const Graph&)=nullptr;')
swap('        answer=B;\n        return true;', '''        if(observe){
            observe(original,B,g);
            return false; // collect this solution and continue enumerating
        }
        answer=B;
        return true;''')
swap('#include "axes.hpp"','#include "../axes.hpp"')
Path('more/observed.hpp').write_text(src)
