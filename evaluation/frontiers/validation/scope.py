"""Choose whether to regenerate previously reproduced searches in a PR update."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
# Each tree has three hosted replays. See runs.json, followup.json and unequal.json.
# New findings and unrecognized directories always need their own proof run.
ORIGINAL={
    "cube":"c3c456ce43ed435017833130f84673ca44b8b9d1",
    "cube221":"9d9ac4abf6cd00d9259086743755f730fe249bb7",
    "cube223":"5866292e97c254e256f5e49e111ae75359310893",
    "cube225":"8336066bab22dee3fe1e4f21728499884d4977be",
}
EQUAL=dict(ORIGINAL, cube221="12d144b56a37d77875fc10be29dd8cf68eb592ca",
             cube220="59b2d1cb89205a8f3a562bba5d19f7ac981040c2")


CHECKED=dict(EQUAL,cube219="ebd378674080a932411c699b85445588d09a7934")


def groups(trees,dirty,event):
    result={}
    repeat=event!="pull_request/synchronize"
    # Each stronger bound uses the preceding finite exclusions.
    for name in ("cube","cube225","cube223","cube221","cube220","cube219"):
        repeat |= trees.get(name)!=CHECKED[name] or name in dirty
        if name!="cube":
            result[name]=repeat
    return result


SCHEDULE = {
    "evaluation/field-research/ta32": "bc12f64085c405685718297f85fc73ff48833d97",
    "evaluation/frontiers/inversions": "ad93839b7185edff6b7dc8ed8de87fa586ffc260",
    "evaluation/frontiers/scheduling": "d9c9dd76c31d4c5dae059fbb0d6d54e1d127e0f5",
    "evaluation/frontiers/ta32": "c4280c21493b704a731de18ee547520446786c88",
}


FOLLOWUPS = {
    "evaluation/confirmation": "8a3e34f516c60bc187ebac3e81bff10c70dda50e",
    "evaluation/discovery-and-transfer": "56d3f16fe394d9d453c1c9b3a1c49a2ea7666242",
    "evaluation/frontiers/continuations": "a69e5e2af82bd1e6da6cf32e690b648adfcede73",
    "evaluation/frontiers/followups": "6aee3246c5a072669e9b81b067c1d909447ca718",
    "evaluation/replication": "0f9f76e46328974755d05c483d69d7b330a2d847"
}


def repeat_math(trees,dirty,event):
    return event!="pull_request/synchronize" or trees!=FOLLOWUPS or bool(dirty)


def repeat_schedule(trees, dirty, event):
    return event != "pull_request/synchronize" or trees != SCHEDULE or bool(dirty)


# A clean, independent all-interval replay. Reuse is restricted to PR updates.
INDEPENDENT = {"prefix": "7ff4556bed5dc1c8d62d0ff4b06a3e56936d9969",
               "equal": "4be8ec9e2b7bb2532e56f1454cfba2c3a51e4a8b"}


def repeat_independent(name, trees, dirty, event):
    return (groups(trees, dirty, event)["cube221"] or name in dirty
            or name not in INDEPENDENT or trees.get(name) != INDEPENDENT[name])


def snapshots(root,revision="HEAD",*,schedule=False,independent=False,math=False):
    paths=list(SCHEDULE) if schedule else ["evaluation/frontiers/"+name for name in CHECKED]
    if math:
        paths=list(FOLLOWUPS)
    if independent:
        paths.extend("evaluation/frontiers/"+name for name in INDEPENDENT)

    def key(path):
        return path if schedule or math else Path(path).name

    def git(*args):
        return subprocess.check_output(["git","-C",root,*args])

    found={}
    for line in git("ls-tree","-d",revision,"--",*paths).decode().splitlines():
        info,folder=line.split("\t")
        mode,kind,digest=info.split()
        if (mode,kind)==("040000","tree"):
            found[key(folder)]=digest
    dirty={key(path) for path in paths if git(
        "status","--porcelain","--ignored","--untracked-files=all","--",path)}
    return found,dirty


def main():
    schedule=sys.argv[1:2]==["--schedule"]
    math=sys.argv[1:2]==["--math"]
    args=sys.argv[2:] if schedule or math else sys.argv[1:]
    event=args[0] if len(args)==1 else ""
    try:
        trees,dirty=snapshots(ROOT,schedule=schedule,independent=not (schedule or math),math=math)
    except (subprocess.SubprocessError,OSError,ValueError):
        trees,dirty={},set()
    if math:
        print("math=" + ("full" if repeat_math(trees,dirty,event) else "controls"))
        return
    if schedule:
        print("scheduling=" + ("full" if repeat_schedule(trees,dirty,event) else "controls"))
        return
    for name in INDEPENDENT:
        print(name+"="+("full" if repeat_independent(name,trees,dirty,event) else "controls"))
    for name,repeat in groups(trees,dirty,event).items():
        print(name+"="+("full" if repeat else "controls"))


if __name__=="__main__":
    main()
