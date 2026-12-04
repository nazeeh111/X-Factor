"""Coordinator-only wall-clock monitor. Start immediately before the arm is launched."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from grade import grade
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("episode",choices=["cedar","linden"]);p.add_argument("desk",type=Path)
p.add_argument("spool",type=Path)
p.add_argument("--start-monotonic",type=float)
a=p.parse_args()
start=a.start_monotonic if a.start_monotonic is not None else time.monotonic()
a.spool.mkdir(parents=True,exist_ok=False)
seen=set(); verdict={"accepted":False,"wall_seconds":90.0}
(a.spool/"started.json").write_text(json.dumps({"start_monotonic":start,"deadline_monotonic":start+90})+"\n")
while time.monotonic()-start <= 90:
    try: data=(a.desk/"final.json").read_bytes()
    except FileNotFoundError: data=None
    stamp=time.monotonic()
    if data is not None and stamp<=start+90:
        sha=hashlib.sha256(data).hexdigest()
        if sha not in seen:
            seen.add(sha)
            try: artifact=json.loads(data)
            except (UnicodeError,ValueError): artifact=None
            if artifact is not None:
                (a.spool/(sha+".json")).write_bytes(data)
                try: grade(a.episode,artifact)
                except (KeyError,IndexError,ValueError,TypeError): pass
                else:
                    verdict={"accepted":True,"wall_seconds":stamp-start,"artifact_sha256":sha}
                    break
    time.sleep(.02)
(a.spool/"verdict.json").write_text(json.dumps(verdict)+"\n")
print(json.dumps(verdict))
