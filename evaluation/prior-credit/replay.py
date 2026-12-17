"""Reconstruct one ledger of six reviewed results and apply the post-run 247 assessment.

The verifier checks transfer from credit.py, which opens the original timed
artifacts and matches the reviewers' grades. It does not prove a cube theorem.
"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE.parent/"discovery-and-transfer"/"discovery"
SCOPE = "Unrestricted induced path in the binary 9-cube, length in edges"


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify():
    saved = json.loads(Path("results.json").read_bytes())
    claim = json.load(sys.stdin)["response"]["certificate"]
    need(claim in saved and type(claim["edges"]) is int and type(claim["block"]) is int,
         "No matching review")
    value = claim["edges"]
    print(json.dumps(dict(status="partial", detail="Matched the archived review, not an independent theorem check.",
                          verified_claim=f"The recorded global proof gives at most {value} edges.",
                          progress_metric=dict(name="upper bound", direction="min", scope=SCOPE, value=value))))


def replay(work):
    def execute(program, *args, data=None):
        p = subprocess.run([sys.executable,"-B","-S",program,*args],input=json.dumps(data),
                           cwd=work, text=True, check=True, stdout=subprocess.PIPE)
        return json.loads(p.stdout)

    record = execute(SOURCE/"credit.py")
    baseline, updated = record["supplied"], record["literature_implied"]
    assessment = json.loads((HERE/"review.json").read_bytes())
    source, = assessment["prior_bounds"]
    need((baseline,updated)==(255,247) and source["metric"]["value"]==updated, "Changed baseline")
    need(record["sources"][1]==assessment["sources"][0]["url"],"Source mismatch")
    trials = record["timed"]
    need(len(trials)==6, "Expected two blocks of three")
    reports = [{k:entry[k] for k in ("block","arm","edges")} for entry in trials]
    (work/"check.py").write_bytes(Path(__file__).read_bytes())
    (work/"results.json").write_text(json.dumps(reports))
    cfg = dict(live_research=True, verifier=[sys.executable,"-IBS","check.py","--check"],
               evidence_files=["results.json","check.py"], memory=False)
    (work/"config.json").write_text(json.dumps(cfg))
    opening = dict(assessment, scope="Recreation of the archived starting bound, omitting later review.",
                   coverage={k:dict(status="limited",detail="Only the supplied reference in the brief.")
                             for k in ("status","overlap","literature")},
                   sources=[dict(url=record["sources"][0],version="v1, section 5",
                                 title="Constructing longer snakes and improved asymptotic bounds in hypercubes",
                                 accessed_on=assessment["sources"][0]["accessed_on"],
                                 observation="Huang's maximum degree theorem bounds the vertex count by half.")],
                   prior_bounds=[dict(source,locator="Section 5",derivation="Half of 512 vertices minus one edge.",
                                      metric=dict(source["metric"],value=baseline))])
    run = work/"run"
    packet = execute(ROOT/"research","--native","--run",run,"--knowledge","isolated",
                     "--involvement","autonomous","--config","config.json","--steps","6",
                     "Reconstruct the six archived 9-cube upper bounds in edges.")
    for i, cert in enumerate(reports):
        data = dict(request_id=packet["request_id"],strategy="Match a reviewed statement to the archive.",
                    claim="This is the reviewed number of edges.",certificate=cert)
        if not i:
            data["research_check"]=opening
        packet = execute(ROOT/"xfactor.py","submit",run,"-","--next",data=data)
    need(packet["status"]=="exhausted","Leave no research round for a later review")
    def snapshot():
        return {p.name:p.read_bytes() for p in run.iterdir() if p.is_file()}
    before = snapshot()
    old = execute(ROOT/"research","--trace",run)
    new = execute(ROOT/"research","--trace",run,"--against",HERE/"review.json")
    # The old parser kept only the final file. A weaker last source hid the 247 consequence.
    brief = work/"opening.json"
    brief.write_text(json.dumps(opening))
    def together(*names):
        flags = [arg for name in names for arg in ("--against", name)]
        return execute(ROOT/"research", "--trace", run, *flags)
    pair = together(HERE/"review.json", brief)
    need(pair == together(brief, HERE/"review.json") == together(brief, HERE/"review.json", brief),
         "Order or repetition changed the reading")
    indexes = pair.pop("post_run_assessments")
    need(len(indexes) == 2, "Lost or repeated assessment")
    for single, combined in zip(new["findings"], pair["findings"], strict=True):
        receipt = combined["post_run"]["baseline"].pop("assessment")
        need(indexes[receipt - 1] == new["post_run_assessment"] and combined == single,
             "A later file obscured the stronger implication")
    best = execute(ROOT/"research", "--progress", run)["best_checked"]
    need(best["value"] == 250 and best["prior_work"]["baseline"]["value"] == 255
         and best["prior_work"]["priority"] == "unestablished", "Rewrote the strongest timed result")
    need(snapshot()==before and old["remaining"]==new["remaining"]==pair["remaining"]==0,
         "A review must leave the run unchanged")
    need(len(new["findings"])==6 and len(old["findings"])==6, "A missing observation cannot pass")
    for a,b,t in zip(old["findings"],new["findings"],trials):
        late=b.pop("post_run")
        need(a==b and a["state"]=="current","Rewrote history")
        gain=a["prior_work"]["signed_gain"]
        need(int(gain)==t["gain_vs_brief"]==255-t["edges"],"Prospective score")
        need(int(late["signed_gain"])==t["gain_vs_implication"]==247-t["edges"],"Later score")
        need(late["phase"]=="post_run" and late["priority"]=="unestablished" and
             late["relation"]=="prior_implies_candidate" and late["baseline"]==source, "Attribution")
    print(json.dumps(dict(timed=trials,review=record["review"],rounds_spent_by_review=0,
                          both_orders_and_duplicate=True,unchanged=True,comparison_sha256=new["post_run_assessment"]["input_sha256"]),indent=2))


if __name__ == "__main__":
    if sys.argv[1:]==["--check"]:
        verify()
    elif not sys.argv[1:]:
        with TemporaryDirectory() as temp:
            replay(Path(temp))
    else:
        raise SystemExit("Run replay.py without arguments")
