"""Hash the prospective case, archive, grader and allocation before investigator access."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
files=[p/'PROTOCOL.md',p/'stage.py',*sorted((p/'assessment').glob('*.py')),*sorted((p/'common').rglob('*'))]
with (p/'precommit.json').open('x') as out:
    json.dump({'utc':datetime.now(timezone.utc).isoformat(),'sha256':{str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files if f.is_file()}},out,indent=2)
    out.write('\n')
