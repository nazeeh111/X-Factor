import sys,json
from pathlib import Path
from itertools import combinations
root=Path('support/frontiers/scheduling')
sys.path.insert(0,str(root))
import replay
rows=replay.data()
flex=[sum(1<<v for v in vals) for vals in json.loads((root/'profile.json').read_text())['possible_swaps_by_machine']]
payload=replay.validate(rows)+' '.join(map(str,flex))+'\n'
prior=replay.read_proof((root/'certificate.txt').read_text(),rows)
pairs={(1<<a)|(1<<b):(a,b) for a,b in combinations(range(15),2)}
missing={m:pair for m,pair in pairs.items() if not any(s&m==s for w,s in prior)}
assert len(missing)==49
if __name__=='__main__':
    print(missing)
    Path('build/input').write_text(payload+''.join(f'{m}\n' for m in missing))
    src=(root/'search.cpp').read_text().replace('int restricted,','int cap; int restricted,').replace('calls>1000000','calls>cap')
    src=src.replace('int main() {','int main(int argc,char **argv) { cap=atoi(argv[1]); beam=atoi(argv[2]); rule=atoi(argv[3]);')
    src=src.replace('while (scanf("%d%d%d%d",&width,&restricted,&beam,&rule)==4)', 'while (scanf("%d",&restricted)==1)')
    src=src.replace('else if (search(s)!=-1) return 1;', '''else if (search(s)!=-1) {fprintf(stderr,"%d failed %d %d\\n",restricted,calls,int(trace.size()));continue;}
        fprintf(stderr,"%d closed %d %d\\n",restricted,calls,int(trace.size()));''').replace('printf("\\n");','printf("\\n");fflush(stdout);')
    Path('build/t.cpp').write_text(src)
