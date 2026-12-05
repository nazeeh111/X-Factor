"""Measure two native continuations on identical saved state and public witnesses."""
from pathlib import Path
import json,shutil,subprocess as sp,sys,tempfile
from zipfile import ZipFile

def measure(engine, study, case, witness):
    with tempfile.TemporaryDirectory() as d:
        room=Path(d);run=room/'run';cli=[sys.executable,'-B',str(engine/'xfactor.py')]
        for name in ('grade.py','judge.py'):
            shutil.copy2(study/name,room/name)
        (room/'case.txt').write_text(case)
        (room/'objective.txt').write_bytes((study/(case+'.txt')).read_bytes())
        cfg=dict(verifier=[sys.executable,'judge.py'],verifier_scope='claim',evidence_files=['grade.py','judge.py','case.txt','objective.txt'],memory=False)
        (room/'config.json').write_text(json.dumps(cfg))
        def command(*argv,reply=None):
            return sp.check_output([*cli,*map(str,argv)],input=reply,cwd=room)
        command('start',(room/'objective.txt').read_text(),'--config',room/'config.json','--run',run)
        first=json.loads(command('next',run))
        reply=json.dumps(dict(request_id=first['request_id'],strategy='Check construction.',claim='Feasible witness.',certificate=json.loads(witness),sources=[],next_action='Continue.')).encode()
        path=run/'state.json';before=path.read_bytes()
        verdict=command('submit',run,'-',reply=reply);expected=command('next',run)
        path.write_bytes(before)
        actual=command('submit',run,'-','--next',reply=reply)
        assert expected==actual
        return dict(case=case,identical_packet=True,split_stdout_bytes=len(verdict)+len(expected),combined_stdout_bytes=len(actual),saved_bytes=len(verdict))
if __name__=='__main__':
    engine,study=map(Path,sys.argv[1:3]);receipts=json.loads((study/'receipts.json').read_text())
    for case in ('word','packing'):
        run=next(r for r in receipts if r['case']==case)
        with ZipFile(study/'witnesses.zip') as archive:
            witness=archive.read(run['checkpoints'][0]['file'])
        print(json.dumps(measure(engine.resolve(),study.resolve(),case,witness)))
