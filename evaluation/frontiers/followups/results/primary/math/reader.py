"""Run reader-owned checks in a fresh directory and meter their resources."""
from pathlib import Path
import sys,tempfile,shutil
import replay
root_dir=Path(__file__).resolve().parent
replay.remaining=2100-replay.spent()
with tempfile.TemporaryDirectory(prefix='integer-reader-') as td:
    path=Path(td)
    for name in ['independent.cpp','patterns.cpp','large08.cpp','coarse.cpp','literal.py','audit08.py','margins.py']:
        shutil.copyfile(root_dir/name,path/name)
    flags=sys.argv[1:] or ['literal','audit08','margins','all','bounded','bands','tables','patterns','coverage','large08','coarse']
    if any(flag not in ['literal','audit08','margins','coverage'] for flag in flags):
        assert replay.run(['/usr/bin/c++','-O3','-std=c++17','independent.cpp','-o','integer'],path,root_dir,'reader_build',35)
    for flag in flags:
        if flag in ['literal','audit08','margins']:
            ok=replay.run([sys.executable,'-IBS',flag+'.py'],path,root_dir,'reader_'+flag,60)
        elif flag.split(',')[0]=='coarse':
            assert replay.run(['/usr/bin/c++','-O3','-std=c++17','coarse.cpp','-o','coarse'],path,root_dir,'reader_coarse_build',35)
            args=flag.split(',')
            ok=replay.run(['./coarse',*args[1:]],path,root_dir,'reader_'+'_'.join(args),540)
        elif flag.split(',')[0]=='large08':
            assert replay.run(['/usr/bin/c++','-O3','-std=c++17','large08.cpp','-o','large08'],path,root_dir,'reader_large08_build',35)
            args=flag.split(',')
            ok=replay.run(['./large08',*args[1:]],path,root_dir,'reader_'+'_'.join(args),360)
        elif flag=='coverage':
            ok=replay.run([sys.executable,'-IBS','coverage.py'],root_dir,root_dir,'reader_coverage',40)
        elif flag=='patterns':
            assert replay.run(['/usr/bin/c++','-O3','-std=c++17','patterns.cpp','-o','patterns'],path,root_dir,'reader_patterns_build',35)
            ok=replay.run(['./patterns'],path,root_dir,'reader_patterns',120)
        elif flag=='tables':
            table=root_dir/'runs/paper-22/paper-22_search.cpp_direct.tab'
            assert replay.digest(table)=='8296aaeabc156542b4f354f7c7f95fafcdd9871345efddd09efbb2686fc1ec44'
            with table.open('rb') as f:
                ok=replay.run(['./integer','tables'],path,root_dir,'reader_tables',60,f)
        else:
            args=flag.split(',')
            ok=replay.run(['./integer',*args],path,root_dir,'reader_'+'_'.join(args),180)
        if not ok: raise SystemExit(1)
