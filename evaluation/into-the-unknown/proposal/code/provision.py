"""Prepare an isolated CPU reproduction. No model, benchmark keys, or uploads.

Only pinned source trees, the four publicly accessible photo files and
optionally the original task style are needed. Keep the experiment package
in the source repository unchanged. Existing destinations are rejected.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copytree, ignore_patterns
import subprocess
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ORIGINS = {
    "sporco": ("bwohlberg/sporco", "52c20b554c01844023a651fd7c140d931cee80fc"),
    "filetype": ("h2non/filetype.py", "4e247fe2184c692e3b05fb5aafbe3d83cffc7585"),
    "future": ("PythonCharmers/python-future", "2bdbfa5664241fee622b23590abd3492f973afc9"),
}
MIR = "BobPXX/Lensless_Imaging_Transformer/30051fcae207fc006c29528c380ef1ef61cde136/results/on-screen/originals"
STYLE = "prometheus-eval/into-the-unknown/3c401e159f5151d2fe651b5bcdc4efe203c1f6b4/src/solver/neurips.sty"
STYLE_SHA = "0c1ad36961fcd9198dcc2558cf2793e1df39973bde8264fd701f5e7970672757"


def checkout(dest, url, revision):
    def git(*args):
        return subprocess.run(["git",*args], cwd=dest,check=True,stdout=subprocess.PIPE).stdout
    dest.mkdir()
    git("init","--quiet")
    git("fetch","--no-tags","--depth=1",url,revision)
    git("checkout","--quiet","--detach",revision)
    if git("rev-parse","HEAD").decode().strip()!=revision or git("status","--porcelain"):
        raise ValueError("Incorrect checkout of "+url)


def obtain(dest, url, digest, source):
    if source:
        data=source.read_bytes()
    else:
        with urlopen("https://raw.githubusercontent.com/"+url, timeout=90) as inp:
            data=inp.read(4000000)
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Source content differs for "+url)
    with dest.open("xb") as f:
        f.write(data)


def create(root, local, style):
    root.mkdir(parents=True)
    code, photos = root/"code",root/"data"/"mir"
    code.mkdir()
    photos.mkdir(parents=True)
    for name,(repo,revision) in ORIGINS.items():
        url=str(local/"code"/name) if local else f"https://github.com/{repo}.git"
        checkout(code/name,url,revision)
    # Only the future namespace is imported. The source root would shadow
    # several Python standard library modules if added directly.
    copytree(code/"future"/"src"/"future",code/"compat"/"future")
    pins=json.loads((HERE/"photos.json").read_bytes())
    for name,digest in pins.items():
        if name.endswith(".jpg"):
            obtain(photos/name,MIR+"/"+name,digest,local/"data"/"mir"/name if local else None)
        elif sha256((code/"sporco"/"sporco"/"data"/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Color source changed")
    copytree(HERE,root/"proposal"/"code",ignore=ignore_patterns("__pycache__", "*.pyc"))
    if style:
        obtain(root/"proposal"/"neurips.sty",STYLE,STYLE_SHA,local/"proposal"/"neurips.sty" if local else None)
    print("Prepared",root,flush=True)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("work",type=Path,help="New directory")
    cli.add_argument("--local",type=Path,help="Another prepared workspace containing pinned input repositories")
    cli.add_argument("--style",action="store_true",help="Also retrieve the paper style for local compilation")
    args=cli.parse_args()
    create(args.work.resolve(),args.local.resolve() if args.local else None,args.style)
