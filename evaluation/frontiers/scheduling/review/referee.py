"""Run the Ta32 referee replay from this directory or a portable copy.
Usage: python3 -B -S referee.py [DATA_DIR ARTIFACT_DIR] [--full]
Files read from DATA_DIR are ta32.txt and witness.json. ARTIFACT_DIR supplies
certificate.txt and profile.json. The four are verified before any use.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent
DIGESTS={
    "ta32.txt":"2f51a55a21922c37c643aaa3a78fa4910782b77c46d7ff81818c2ac47d4f3732",
    "witness.json":"d054176be71e0d00f3ba4cd9d4ab3d91d0a133a8356bf446941625a2fcf37c84",
    "certificate.txt":"78876c4af5e94cc321d6b04629505e49319d3c6d21ede065731475071a864a04",
    "profile.json":"b893c0c7d64806c6bdc87c59a0ab28d3317ab6166841e43b4a5284f482b4d705",
}
def need(ok,message):
    if not ok: raise RuntimeError(message)

def negatives(exe,payload,certificate,scratch):
    sample=max(certificate.read_text().splitlines(),key=lambda s:len(s.split()))
    hdr=' '.join(sample.split()[:4])
    tests=[(hdr+" .","unjustified contradiction"),
           (hdr+" 0,30 . .","illegal split"),
           (sample.rsplit(None,1)[0],"missing child"),
           (sample+" .","surplus proof")]
    for line,message in tests:
        changed=scratch/"changed.txt"
        changed.write_text(line+"\n")
        process=subprocess.run([exe,payload,changed],text=True,capture_output=True)
        need(process.returncode!=0 and message in process.stderr,
             f"wrong rejection for {message}: {process.stderr}")
        print("Refused",message,flush=True)

def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("data",type=Path,nargs="?",default=HERE.parents[2]/"field-research/ta32")
    args.add_argument("artifact",type=Path,nargs="?",default=HERE.parent)
    args.add_argument("--full",action="store_true",help="also dispatch all extreme and radius-two orders")
    options=args.parse_args()
    data,artifact=options.data.resolve(),options.artifact.resolve()
    for name,expected in DIGESTS.items():
        folder=data if name in ("ta32.txt","witness.json") else artifact
        need(hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected,"changed input "+name)
    def python(script,*args):
        subprocess.run([sys.executable,"-B","-S",HERE/script,*args],check=True)
    with TemporaryDirectory() as tmp:
        scratch=Path(tmp)
        payload=scratch/"input.txt"
        exe=scratch/"bounds"
        proof=artifact/"certificate.txt"
        python("count.py",data,artifact/"profile.json","--export",payload,
               *(["--full"] if options.full else []))
        python("extra_controls.py",data)
        if options.full:
            python("extreme.py",data)
        subprocess.run(["c++","-std=c++17","-O2",HERE/"bounds.cpp","-o",exe],
                       env=dict(os.environ,TMPDIR=str(scratch)),check=True)
        subprocess.run([exe,payload,proof],check=True)
        negatives(exe,payload,proof,scratch)
        python("coverage.py",proof)
    print("All Ta32 referee checks passed.",flush=True)
if __name__=="__main__": main()
