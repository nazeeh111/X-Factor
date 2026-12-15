"""Rebuild the independent pretrial audit from its sealed inputs in a fresh directory."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVIEW = HERE/"review"/"challenge"
INDEX = "a711824de24fa107a4a7648d4b8909668d250debc158916b443ad7fa31d984db"


def require(test, msg):
    if not test:
        raise ValueError(msg)


def stage(root):
    private = Path(".validation/recovery4/interference")
    output = root/private/"challenge"

    def copy(src, path, pin):
        raw = src.read_bytes()
        # The pretrial challenge preceded the scope correction. Reconstruct
        # that exact historical reader and verify its original fingerprint.
        if src==HERE/"instrument.py":
            change = "    files[\"scoped_records.py\"] = (HERE / \"scoped_records.py\").read_text()\n    files[\"ledger.py\"] = edit(files[\"ledger.py\"], \"from grade import assess, catalogue, dump\",\n                              \"from grade import dump\\nfrom scoped_records import assess, catalogue\")\n".encode()
            require(raw.count(change)==1,"Unexpected scope edit")
            raw = raw.replace(change,b"")
        require(sha256(raw).hexdigest()==pin, "Different input "+str(src.name))
        dest = root/path
        require(root in dest.resolve().parents and not src.is_symlink(), "Unexpected location")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)

    seal = (REVIEW/"SHA256SUMS").read_bytes()
    require(sha256(seal).hexdigest()==INDEX, "Wrong pretrial manifest")
    for row in seal.decode().splitlines():
        key,name = row.split("  ")
        copy(REVIEW/name,private/"challenge"/name,key)
    mapping = {"reader":HERE/"review", "author/submission":HERE/"cases", "challenge":REVIEW}
    for entry,digest in json.loads((output/"inputs.json").read_bytes())["pins"].items():
        path = Path(entry)
        src = ROOT/path
        if path.is_relative_to(private):
            parent = str(path.parent.relative_to(private))
            src = REVIEW/"request.md" if parent=="." else mapping[parent]/path.name
        copy(src,path,digest)
    old = Path("evaluation/recall/application")
    for name,key in json.loads((root/old/"freeze.json").read_bytes())["instrument"].items():
        copy(ROOT/old/name,old/name,key)
    require((output/"stress.json").read_bytes()==(HERE/"review/stress.json").read_bytes(),"Alternate key")
    return output


if __name__=="__main__":
    with TemporaryDirectory() as home:
        out = stage(Path(home).resolve())
        text = subprocess.check_output([sys.executable,"-IBS","checks.py"],cwd=out)
        require(text==(REVIEW/"summary.json").read_bytes(),"Different pretrial measurements")
    print("Matched the blinded scientific review and all three alternate interpretations")
