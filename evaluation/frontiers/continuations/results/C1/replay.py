"""Recheck all approved file digests and replay only the inspected paper-15 witness."""
from pathlib import Path
import hashlib, json, resource, subprocess, sys, tempfile, time

here = Path(__file__).resolve().parent
source = here.parent / "long-review" / "C1"
manifest = json.loads(source.with_name("C1-evidence.json").read_bytes())
assert len(manifest) == 67
for name, digest in manifest.items():
    path = source / name
    assert name.startswith(("paper-", "support/"))
    assert path.resolve().is_relative_to(source.resolve()) and not path.is_symlink()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
print("Verified all", len(manifest), "files", flush=True)
inputs = {
    "paper-15/evidence/witness.py": "evidence/witness.py",
    "support/frontiers/cube/boundary.py": "support/frontiers/cube/boundary.py",
    "support/frontiers/cube/controls.py": "support/frontiers/cube/controls.py",
}
def run(build):
    for name, dst in inputs.items():
        data = (source / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == manifest[name]
        target = Path(build) / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    start = time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (20,20))
    subprocess.run([sys.executable, "-I", "-B", "-S", "evidence/witness.py"], cwd=build,
                   timeout=300, check=True)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    print("wall seconds %.4f, child CPU seconds %.4f" % (time.monotonic()-start, usage.ru_utime+usage.ru_stime))

run(tempfile.mkdtemp(dir=here, prefix="only15-"))
