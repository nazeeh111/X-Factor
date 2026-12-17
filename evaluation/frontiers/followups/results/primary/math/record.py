"""Record completed full safety inspections. Reads JSON decisions from stdin."""
import json,sys
from replay import HERE,verify,log,utc
manifest=verify()
for paper,decisions in json.load(sys.stdin).items():
    pref=paper+'/evidence/'
    hashes={n[len(pref):]:h for n,h in manifest.items() if n.startswith(pref)}
    assert set(decisions)=={k for k in hashes if k.endswith(('.py','.cpp','.hpp'))}
    entries={}
    for src,args in decisions.items():
        reason,runs=args[:2]
        needs=args[2] if len(args)>2 else []
        cpu=args[3] if len(args)>3 else 180
        outputs=args[4] if len(args)>4 else []
        assert all(n in hashes for n in needs)
        entries[src]=dict(decision=reason,runs=runs,needs=needs,cpu=cpu,outputs=outputs)
    log('safety.jsonl',dict(paper=paper,read_in_full=True,utc=utc(),hashes=hashes,entries=entries))
