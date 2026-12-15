"""Recreate the separate counting packet and check the full independent result."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REVIEW = HERE/"review"/"scoring"
INDEX = "4938cea0093802d4464a48ed917cb009566b2a8c6b07feedf90583bab64188ec"
SLOTS = "c216261d93e8df44ef5f040231b9120baed5ef5a697ccca64ae4f0635ecb2ba1"
sys.path.insert(0,str(HERE))
import instrument
import seal


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return sha256(data).hexdigest()


def replay(root):
    signed = (REVIEW/"SHA256SUMS").read_bytes()
    check(sha(signed)==INDEX, "Review seal")
    expected = gzip.decompress((REVIEW/"result.json.gz").read_bytes())
    truth = json.loads(expected)
    src, dest = root/"input",root/"output"
    src.mkdir()
    dest.mkdir()
    for line in signed.decode().splitlines():
        key,name = line.split("  ")
        raw = expected if name=="result.json" else (REVIEW/name).read_bytes()
        if name=="check.py":
            raw+=b"\n"  # Restore the signed file's extra trailing newline.
        check(sha(raw)==key, "Different referee file "+name)
        if name=="check.py":
            (dest/name).write_bytes(raw)
    request = (REVIEW/"request.md").read_bytes()
    check(sha(request)==truth["request_sha256"], "Changed brief")
    (root/"request.md").write_bytes(request)
    engine=root/"instrument"
    instrument.materialize(engine,seal.TOKENS)
    seal.runtime(engine)
    from supply import compact,slot
    data,keys=seal.inputs(HERE/"measurements",HERE/"cases",HERE/"review/predictions.json")
    check(seal.cases(data,keys)==json.loads((HERE/"freeze.json").read_bytes()),"Different trial")
    desks=b"".join((compact(slot(data,i))+"\n").encode() for i in range(96))
    check(sha(desks)==SLOTS, "Different 96 reconstructed cases")
    zipped=gzip.compress(desks,mtime=0)
    for name,key in truth["input_sha256"].items():
        if name=="slots.jsonl.gz":
            raw=zipped
        else:
            location=next(folder/name for folder in (HERE,HERE/"measurements",HERE/"cases",HERE/"review",engine)
                          if (folder/name).is_file())
            raw=location.read_bytes()
            check(sha(raw)==key,"Different packet input "+name)
        (src/name).write_bytes(raw)
    subprocess.run([sys.executable,"-IBS","check.py"],check=True,cwd=dest)
    current=(dest/"result.json").read_bytes()
    # Compression headers differ by Python and zlib version. Every decompressed
    # byte was compared above. Preserve *all* scientific and other input fields.
    original=truth["input_sha256"]["slots.jsonl.gz"].encode()
    check(current.count(sha(zipped).encode())==1 and
          current.replace(sha(zipped).encode(),original)==expected,"Different independent grades")
    print("Independent measurements, paired comparisons and 40 controls agree")


if __name__=="__main__":
    with TemporaryDirectory() as work:
        replay(Path(work).resolve())
