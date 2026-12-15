"""Compare one requested result, then pay for everything deferred. Public correction graphs only."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
BANK = HERE.parent/"repair"
sys.path.insert(0, str(BANK))
from measure import FIELDS, inputs
from experiment import Ledger, clock, confirm, encoded, extract, fill, observations, require, spent

ARMS = ("whole", "target", "fresh")


def schedule():
    first = []
    for i, field in enumerate(FIELDS):
        for j, edit in enumerate(("format", "values")):
            for k, position in enumerate(("first", "last")):
                shift = (i+j+k)%3
                for arm in ARMS[shift:]+ARMS[:shift]:
                    first.append(dict(field=field, edit=edit, position=position, arm=arm))
    return [dict(r, block=b) for b, rows in enumerate((first, first[::-1]),1) for r in rows]


def request(nodes, position):
    target = next(n for n in nodes if n["parents"]) if position=="first" else nodes[-1]
    ids = {target["id"]}
    for n in reversed(nodes):
        if n["id"] in ids:
            ids.update(n["parents"])
    return nodes.index(target)+1, [n for n in nodes if n["id"] in ids]


def intervene(desk, row, data):
    if row["edit"] == "values":
        desk.refresh(data)
    else:
        for name, value in data.items():
            src = desk.root/"observations"/(name+".json")
            new = json.dumps(value, indent=2, ensure_ascii=False).encode()+b"\n "
            require(src.read_bytes()!=new and json.loads(src.read_bytes())==json.loads(new), "Formatting")
            src.write_bytes(new)


def ask(root, case, row, keys, brief, solver, checker, old):
    start = clock()
    field, arm = row["field"], row["arm"]
    nodes = case["nodes"]
    attempt, subset = request(nodes, row["position"])
    version = "00" if row["edit"]=="format" else "11"
    known = keys[version]
    data = observations(case, version)
    ids = {n["id"] for n in subset}
    expected = {name:known[name] for name in ids}
    target = subset[-1]["id"]
    source = root/"original"
    desk = Ledger(root/"new" if arm=="fresh" else source)
    if arm=="fresh":
        desk.install(field,case,data,checker,brief)
        prior, checked = None, []
    intervene(desk, row, data)
    if arm!="fresh":
        flags = ["--attempt",attempt] if arm=="target" else []
        prior = desk.call("retest","--claims",*flags)
        checked = prior["rechecked"]
        require("unavailable" not in prior, "Unexpected missing files")
        if arm=="target":
            allowed = {i for i,n in enumerate(nodes,1) if n["id"] in ids}
            require(prior["target_attempt"]==attempt and set(checked)<=allowed and
                    sum(prior["counts"].values())==len(subset), "Checked outside requested proof")
        else:
            prior["findings"] = [r for r in prior["findings"] if json.loads(r["statement"])[1] in ids]
        previous, _ = extract(prior, field, subset)
        require(all(previous[k]==expected[k] for k in previous), "Reused obsolete value")
    added = fill(desk, field, subset, data, solver, prior)
    last = len(desk.state()["history"]) if added else attempt
    scope = desk.call("trace","--attempt",last,"--claims")
    actual, links = extract(scope,field,subset)
    require(actual==expected and links[target]==last and scope["target_attempt"]==last and
            scope["counts"]=={"current":len(subset)}, "Incorrect target or proof")
    early = dict(desk.cost(start), rechecked=checked, added=added, checks=len(checked)+added,
                 digest=sha256(encoded(actual)).hexdigest())
    if arm=="fresh":
        early["stored_bytes"]+=old["stored_bytes"]
    # Lose all solver state once more. Ask for the full supported set.
    work = desk.root
    del desk, actual, links, prior, data, scope
    start = clock()
    desk = Ledger(work)
    data = observations(case,version)
    page = desk.call("retest","--claims")
    more = fill(desk,field,nodes,data,solver,page)
    digest = confirm(desk,field,nodes,known)
    later = dict(desk.cost(start), rechecked=page["rechecked"], added=more, checks=more+len(page["rechecked"]),
                 digest=digest)
    if arm=="fresh":
        later["stored_bytes"]+=old["stored_bytes"]
    return dict(target=target, original_attempt=attempt, required=len(subset), requested=early, deferred=later)


def run(out):
    base, answers, brief = inputs(BANK/"cases",BANK/"replication")
    sys.path.insert(0,str(BANK/"cases"))
    import compute
    checker = BANK/"replication/independent.py"
    order = json.loads((HERE/"order.json").read_bytes())
    require(order==schedule(), "Different schedule")
    with out.open("x") as stream, TemporaryDirectory() as tmp:
        def write(**data):
            print(json.dumps(data),file=stream,flush=True)
        home = Path(tmp).resolve()
        history, setup = {}, {}
        for field in FIELDS:
            case = base[field]
            root = home/field
            root.mkdir()
            start = clock()
            initial = observations(case,"00")
            original = Ledger(root/"original")
            original.install(field,case,initial,checker,brief)
            count = fill(original,field,case["nodes"],initial,compute.answer)
            before = confirm(original,field,case["nodes"],answers[field]["00"])
            history[field] = encoded(original.state()["history"])
            setup[field] = dict(original.cost(start),checks=count,digest=before)
            original.root.rename(root/"snapshot")
            write(event="setup",field=field,result=setup[field])
        del original, initial
        errors = []
        for i,row in enumerate(order,1):
            field = row["field"]
            root = home/field
            clone = root/"original"
            shutil.copytree(root/"snapshot",clone)
            write(event="start", slot=i, **row)
            start = clock()
            try:
                result = ask(root,base[field],row,answers[field],brief,compute.answer,checker,setup[field])
                current = Ledger(clone).state()
                require(encoded(current["history"][:20])==history[field], "Old work changed")
                if row["arm"]=="fresh":
                    require((clone/"run/state.json").read_bytes()==(root/"snapshot/run/state.json").read_bytes(),
                            "Fresh route modified the original")
            except Exception as exc:
                errors.append(i)
                print(i,repr(exc)[:250],file=sys.stderr,flush=True)
                write(event="end",slot=i,cost=spent(start),error=type(exc).__name__,**row)
            else:
                write(event="end",slot=i,cost=spent(start),result=result,**row)
            for name in ("new","original"):
                path = root/name
                if path.exists():
                    path.rename(root/f"{name}-{i}")
        require(not errors, f"Failed assignments {errors}")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    run(parser.parse_args().out)
