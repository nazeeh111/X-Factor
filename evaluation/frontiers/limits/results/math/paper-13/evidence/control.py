"""Build an exact-diameter variant with the two terminal gaps forced at 2334.
Diameter 2340 supplies an independent positive control using the same code.
"""
from pathlib import Path
import sys
src=Path('evidence/fast.cpp').read_text()
def sub(old,new):
    global src
    assert src.count(old)==1,old
    src=src.replace(old,new)
sub('D=1169','D=1170')
sub('int mod(int x,int p)', 'int target,gapL,gapR;\nint mod(int x,int p)')
sub('vector<int> ps;', '''bool protectedClass(int r,int p){
    return r==mod(L,p)||r==mod(R,p)||r==mod(L+gapL,p)||r==mod(R-gapR,p);
}
vector<int> ps;''')
sub('if(r==mod(L,p)||r==mod(R,p))continue;', 'if(protectedClass(r,p))continue;')
sub('if(r!=mod(L,p)&&r!=mod(R,p))', 'if(!protectedClass(r,p))')
sub('++pairsTested;', '''++pairsTested;
    gapL=gapR=0;
    if(target==1167){
        if(mod(L,3)==2)return false;
        gapL=mod(L,3)==0?1:2;
        gapR=3-gapL;
    }''')
sub('if(s<0||b<0||!live[0]||!live[R-L])', 'if(s<0||b<0||!live[0]||!live[R-L]||!live[gapL]||!live[R-L-gapR])')
sub('assert(argc==3);','assert(argc==4);target=atoi(argv[3]);assert(target==1167 || target==1170);')
sub('L=rec[K-1-B]-D','L=rec[K-1-B]-target')
sub('for(R=L+D-2;R<=L+D;++R)','for(R=L+target;R<=L+target;++R)')
if len(sys.argv)==1:
    print(src)
else:
    assert sys.argv[1]=='check'
    from inputs import P
    line,=[l for l in sys.stdin if l.startswith('surviving set:')]
    out=[2*int(x) for x in line.split()[2:]]
    assert out==P
    print('Control returned the full record exactly')
