"""One-shot seed commitment. Preserve both draws, including unusable instances."""
import hashlib,json,secrets,time
from pathlib import Path
from gen import make
BASE=Path(__file__).resolve().parent
names=("cedar","linden")
if __name__=="__main__":
    with (BASE/"seeds.json").open("x") as f:
        seeds={k:secrets.randbits(128) for k in names}
        json.dump(seeds,f,indent=2)
        f.write("\n")
    verdict={k:make(k,v) for k,v in seeds.items()}
    (BASE/"admissibility.json").write_text(json.dumps(verdict,indent=2)+"\n")
    print("committed",hashlib.sha256((BASE/"seeds.json").read_bytes()).hexdigest())
    print("admissibility",verdict)
