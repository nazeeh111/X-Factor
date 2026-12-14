"""Choose whether to regenerate previously reproduced cube searches in a PR update."""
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


def snapshots(root,revision="HEAD"):
    paths=["evaluation/frontiers/"+name for name in CHECKED]

    def git(*args):
        return subprocess.check_output(["git","-C",root,*args])

    found={}
    for line in git("ls-tree","-d",revision,"--",*paths).decode().splitlines():
        info,folder=line.split("\t")
        mode,kind,digest=info.split()
        if (mode,kind)==("040000","tree"):
            found[Path(folder).name]=digest
    dirty={Path(path).name for path in paths if git(
        "status","--porcelain","--ignored","--untracked-files=all","--",path)}
    return found,dirty


def main():
    event=sys.argv[1] if len(sys.argv)==2 else ""
    try:
        trees,dirty=snapshots(ROOT)
    except (subprocess.SubprocessError,OSError,ValueError):
        trees,dirty={},set()
    for name,repeat in groups(trees,dirty,event).items():
        print(name+"="+("full" if repeat else "controls"))


if __name__=="__main__":
    main()
