"""Participant console. Only the controller has access to the fitness calculation."""
from pathlib import Path
import json
import sys
import time


def send(path,payload):
    if path.exists():
        raise ValueError("Request already sent")
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload))
    tmp.replace(path)


def main(args):
    if args==["start"]:
        send(Path("START"),{})
        for _ in range(1800):
            if Path("clock.json").is_file():
                break
            time.sleep(.1)
        if not Path("clock.json").exists():
            raise ValueError("No clock")
        for p in ("METHOD.md","task.txt"):
            print(Path(p).read_text())
        i=0
    else:
        i=next(j for j in range(1,10) if not Path(f".public/{j}.json").exists())
    clock=json.loads(Path("clock.json").read_bytes())
    left=lambda:clock["start"]+clock["budget"]-time.monotonic()
    if args==["time"]:
        print(f"{left():.1f}s left")
        return
    if i:
        if left()<=0 or Path("CLOSED").exists():
            raise ValueError("Closed")
        if args==["finish"]:
            payload={"finish":True}
        elif len(args)==1:
            payload={"proposal":args[0]}
            Path("policy.txt").write_text(args[0]+"\n")
        else:
            raise ValueError("Supply one quoted expression, time or finish")
        send(Path(f".asks/{i}.json"),payload)
    feedback=Path(f".public/{i}.json")
    while not feedback.exists() and left()>0:
        if Path("CLOSED").is_file():
            raise ValueError("Closed")
        time.sleep(.1)
    if not feedback.is_file():
        raise ValueError("Budget expired")
    item=json.loads(feedback.read_bytes())
    print(item["feedback"])
    if item.get("prompt"):
        print(item["prompt"])
    print(f"{left():.1f}s left" if not item["closed"] else "Closed")


if __name__=="__main__":
    try:
        main(sys.argv[1:])
    except (ValueError,OSError) as exc:
        sys.exit(str(exc))
