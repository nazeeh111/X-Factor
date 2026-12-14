"""Challenge first-observed timing and cutoff selection, including withdrawn answers."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
import replay
from replay import answer_at, changes, digest, require, timing


def controls():
    good=b'{"v":1}'
    back=b'{"v":2}'
    events=[(1,b""),(2,b"{}"),(3,b"[]"),(4,b'{"v":'),(5,good),(6,None),(7,good),
            (8,b""),(9,back),(10,b'{"v":1,"v":2}'),(11,b'{"v":NaN}'),(12,good)]
    key=digest(good)
    files={"final.json":good}
    row=dict(submissions=[dict(observed_s=t,sha256=None if v is None else digest(v)) for t,v in events],
             artifacts={"final.json":key})
    stream=BytesIO()
    with ZipFile(stream,"w") as writer:
        for data in {v for _,v in events if v is not None and v!=good}:
            writer.writestr(f"demo/attempts/{digest(data)}.json",data)
    with ZipFile(stream) as archive:
        log=changes(archive,row,"demo",files)
        require(log==events,"Lost write or deletion")
        require(timing(log)==dict(first_s=5,changes=12,submitted=4,distinct=2,deletions=1,empty=2),
                "Empty, duplicate or invalid answer counted")
        require(timing(log[:4])["first_s"] is None and timing([])["submitted"]==0,"Early credit")
        require(answer_at(log,0)==b"" and answer_at(log,4.9)==events[3][1],"Invalid prefix")
        for t,v in events:
            require(answer_at(log,t)==(v or b""),"Resurrected an answer at the cutoff")
        try:
            changes(archive,row,"demo",{"final.json":back})
        except ValueError:
            pass
        else:
            raise AssertionError("Unbound submission")


def historical():
    """Rebuild all timelines directly from the recorded bytes."""
    trials=json.loads((replay.HERE/"observations.json").read_bytes())["trials"]
    totals=Counter()
    with ZipFile(replay.HERE/"observations.zip") as pack:
        for row in trials:
            uid=row["cohort"]+"-"+row["plan"]["id"]
            final=pack.read(uid+"/final.json")
            log=changes(pack,row,uid,{"final.json":final})
            data=timing(log)
            require(data["first_s"]<=300 and log[0][1]==b"","Timing sentinel")
            totals.update({k:v for k,v in data.items() if k!="first_s"})
            valid=[(t,v) for t,v in log if v]
            require(all(replay.score(row["plan"]["task"],"base",v)["points"]==100 for _,v in valid),
                    "Unexpected interim score")
            require(valid[0][0]==data["first_s"],"Wrong first answer")
    require(len(trials)==44 and totals==dict(changes=106,empty=53,submitted=53,distinct=46,deletions=0),
            "Different historical coverage")


if __name__=="__main__":
    controls()
    historical()
    print("Withdrawals, duplicates, invalid answers, file hashes and 106 frozen observations checked.")
