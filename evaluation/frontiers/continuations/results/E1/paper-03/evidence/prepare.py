"""Load immutable support files and derive candidate masks."""
import sys,json
from pathlib import Path
from itertools import combinations
base=Path('support/frontiers/scheduling')
sys.path.insert(0,str(base))
import replay
rows=replay.data()
payload=replay.validate(rows)
flex=json.loads((base/'profile.json').read_text())['possible_swaps_by_machine']
payload+=' '.join(str(sum(1<<x for x in X)) for X in flex)+'\n'
old=replay.read_proof((base/'certificate.txt').read_text(),rows)
pairs={(1<<i)+(1<<j):(i,j) for i,j in combinations(range(15),2)}
openpairs={k:v for k,v in pairs.items() if all(mask & ~k for width,mask in old)}
assert len(openpairs)==49
if __name__=='__main__':
    print('Open:',openpairs)
    Path('build').mkdir(exist_ok=True)
    Path('build/data').write_text(payload+''.join(f'0 {m} 3 15\n' for m in openpairs))
    v=(base/'search.cpp').read_text()
    v=v.replace('int search(State&','int limit;\nint search(State&').replace('calls>1000000','calls>limit')
    v=v.replace('int main() {','int main(int argc, char **argv) {limit=atoi(argv[1]);')
    v=v.replace('else if (search(s)!=-1) return 1;', '''else {
         int res=search(s);
         fprintf(stderr,"mask %d score %d calls %d status %d\\n",restricted,s.score,calls,res);
         if(res!=-1) continue;
        }''').replace('printf("\\n");','printf("\\n");fflush(stdout);')
    Path('build/pilot.cpp').write_text(v)
