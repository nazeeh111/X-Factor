"""Execute the preregistered joint-correction panels. No participant or model access."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import controls
from experiment import clock, direct, encoded, observations, require, spent, trial

FIELDS = ("math", "science", "engineering")
MODES = ("selective", "all", "fresh")
VERSIONS = ("00", "10", "01", "11")


def verify(folder, manifest, members):
    seal = (folder/"SHA256SUMS").read_bytes()
    require((HERE/manifest).read_text() == sha256(seal).hexdigest()+"  "+folder.name+"/SHA256SUMS\n",
            "Wrong sealed reading")
    files = {}
    for row in seal.decode().splitlines():
        digest, name = row.split("  ")
        require(name in members and name not in files, "Invalid member list")
        path = folder/name
        require(path.is_file() and not path.is_symlink(), "Nonlocal input")
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == digest, "Different " + name)
        files[name] = raw
    require(set(files) == set(members), "Missing member")
    return files


def inputs(author, reader):
    require(author.name == "cases" and reader.name == "replication", "Unexpected folder name")
    a = verify(author, "author.sha256", ["brief.md","inputs.json","compute.py","answers.json","review.md"])
    b = verify(reader, "reader.sha256", ["independent.py","results.json","review.md"])
    data, key = json.loads(a["inputs.json"]), json.loads(b["results.json"])
    require(set(data) == set(key) == set(FIELDS), "Missing discipline")
    require(encoded(json.loads(a["answers.json"])) == encoded(key), "Readers disagree")
    return data, key, a["brief.md"]


def characterize(case, key):
    require(set(key) == set(VERSIONS), "Incomplete correction set")
    ids, depth, origins = [], {}, {}
    groups = case["original"]
    revised = [k["group"] for k in case["revisions"]]
    require(len(revised) == len(set(revised)) == 2 and set(revised) <= set(groups), "Revisions")
    for name in groups:
        require(re.fullmatch("[a-z][a-z0-9]{1,15}", name), "Invalid file label")
    for node in case["nodes"]:
        name, group = node["id"], node["group"]
        parents = node["parents"]
        require(name not in ids and re.fullmatch("[a-z][a-z0-9]{1,15}",name), "Invalid identifier")
        require(set(parents) <= set(ids) and len(set(parents)) == len(parents) <= 4
                and (group in groups or group is None and parents), "Invalid prerequisites")
        ids.append(name)
        depth[name] = 1 + max((depth[p] for p in parents), default=-1)
        origins[name] = set().union(*(origins[p] for p in parents), {group} if group else set())
    require(15 <= len(ids) <= 24 and all(set(row) == set(ids)
            and all(type(v) is int for v in row.values()) for row in key.values()), "Expected exact integers")
    changed = {n for n in ids if key["00"][n] != key["11"][n]}
    affected = {n for n in ids if origins[n] & set(revised)}
    both = [n for n in ids if key["11"][n] not in (key["10"][n], key["01"][n])]
    invariant = {r["id"] for r in case["nodes"] if set(r["parents"]) & changed} - changed
    joint = [n for n in both if any(node["id"] == n and len(node["parents"]) >= 2
             and any(origins[p] & set(revised) == {revised[0]} and key["11"][p] != key["01"][p]
                     for p in node["parents"])
             and any(origins[p] & set(revised) == {revised[1]} and key["11"][p] != key["10"][p]
                     for p in node["parents"]) for node in case["nodes"])]
    require(changed <= affected and len(affected) >= 4 and len(ids)-len(affected) >= 3
            and max(depth.values()) >= 3 and both and invariant, "Insufficient interaction")
    return dict(nodes=len(ids), edges=sum(len(n["parents"]) for n in case["nodes"]),
                max_depth=max(depth.values()), affected=len(affected), changed=len(changed),
                joint=joint, both=both, unchanged_with_changed_parent=sorted(invariant))


def direct_pair(field, case, key, proposer, checker):
    start = clock()
    reports = {}
    for version in ("00","11"):
        current = clock()
        sources = observations(case,version)
        for compute in (proposer, checker):
            values = direct(field,case["nodes"],sources,compute)
            require(encoded(values) == encoded(key[version]), "Direct answer differs")
        reports[version] = spent(current)
    return dict(totals=spent(start), by_version=reports)


def measure(options):
    data, keys, brief = inputs(options.author, options.reader)
    # Only the two reviewed calculation modules may be executed after binding.
    sys.path[:0] = [str(options.author.resolve()), str(options.reader.resolve())]
    import compute
    import independent
    require(Path(compute.__file__).resolve() == (options.author/"compute.py").resolve()
            and Path(independent.__file__).resolve() == (options.reader/"independent.py").resolve(),
            "Wrong calculator")
    encoder = None
    if options.tokens:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
    reference = Path(independent.__file__)
    with options.output.open("xb") as log:
        def record(kind, field, action, **metadata):
            start = clock()
            row = dict(kind=kind, field=field, **metadata)
            try:
                row.update(result=action(), ok=True)
            except Exception as exc:
                row.update(ok=False, error=type(exc).__name__, reason=str(exc)[-350:])
            row["cost"] = spent(start)
            log.write(encoded(row))
            log.flush()
            print(kind,field,metadata,row["ok"],row["cost"],flush=True)
            return row["ok"]

        errors = 0
        for field in FIELDS:
            case, key = data[field], keys[field]
            characteristics = characterize(case, key)
            require(characteristics["joint"], "Inspect whether the joint change needs two independent premises")
            for version in VERSIONS:
                for fn in (compute.answer,independent.answer):
                    values = direct(field,case["nodes"], observations(case,version),fn)
                    require(encoded(values) == encoded(key[version]), "Failed reference check")
            if options.panel == "controls":
                require(record("controls",field,lambda: dict(characteristics,
                        **controls.adversarial(field,case,key,independent.answer))), "Failed controls")
                for order in (["11"], ["10","11"], ["01","11"], ["missing","11"]):
                    def scenario():
                        with TemporaryDirectory() as tmp:
                            return controls.sequence(Path(tmp).resolve()/"record",field,case,order,
                                compute.answer,reference,brief,key,encoder)
                    errors += not record("sequence",field,scenario,order=order)
        if options.panel == "timing":
            for i in range(3):
                for field in FIELDS[i:]+FIELDS[:i]:
                    case, key = data[field], keys[field]
                    errors += not record("direct",field,lambda: direct_pair(field, case, key,
                                         compute.answer, independent.answer), repeat=i+1)
                    for mode in MODES[i:]+MODES[:i]:
                        errors += not record("trial",field,lambda: trial(field,case,mode,
                                compute.answer,reference,brief,key), repeat=i+1, mode=mode)
        require(not errors, f"{errors} failed observations")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("controls","timing"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--author", type=Path, default=HERE/"cases")
    parser.add_argument("--reader", type=Path, default=HERE/"replication")
    parser.add_argument("--tokens", action="store_true", help="Also count o200k_base tokens with tiktoken")
    measure(parser.parse_args())
