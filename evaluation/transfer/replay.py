"""Test transfer of a checked finite finding across objectives after a later dead end."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run(engine):
    def cli(*args, payload=None):
        result = subprocess.check_output([sys.executable, str(engine), *map(str, args)],
                                         input=json.dumps(payload) if payload else None, text=True)
        return json.loads(result)

    with tempfile.TemporaryDirectory() as tmp:
        parent = Path(tmp)
        first = parent / "search"
        second = parent / "followup"
        checker = parent / "check.py"
        checker.write_text(
            'import json,sys\np=json.load(sys.stdin)\na,b=1,1\nvalues=[]\n'
            'for n in range(9):\n values.append(a%2); a,b=b,a+b\n'
            'ok = p["objective"]=="Count rectangular coverings" and p["response"].get("certificate")==values\n'
            'finding="The domino parity cycle is 1,1,0 for widths zero through eight."\n'
            'print(json.dumps({"status":"partial","detail":finding,"verified_claim":finding} if ok else '
            '{"status":"unresolved","detail":"Induction step has no certificate."}))\n'
        )
        config = parent / "checker.json"
        config.write_text(json.dumps({"verifier": [sys.executable, checker.name]}))
        cli("start", "Count rectangular coverings", "--config",config,"--run",first,"--steps","2")
        for claim, certificate in [("All widths follow the rule", [1,1,0]*3), ("An induction may close the proof", None)]:
            packet=cli("next",first)
            cli("submit",first,"-",payload={"request_id":packet["request_id"],"claim":claim,
                "strategy":"Compute or extend the recurrence","certificate":certificate})
        query="Does the domino parity cycle persist beyond width eight?"
        live=parent/"live.json"
        live.write_text(json.dumps({"live_research":True}))
        cli("start",query,"--config",live,"--run",second)
        packet=cli("next",second)
        hits=[r for r in packet["related"] if "zero through eight" in r.get("prior_claim","")]
        return {"scoped_prior_found":bool(hits),"latest_dead_end_preserved":cli("status",first)["latest"]["status"]=="unresolved",
                "new_objective_remains_open":cli("status",second)["status"]=="active",
                "new_question_requires_live_intake":packet["research_check"]["required"]=="intake"}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine",type=Path,default=Path(__file__).resolve().parents[2]/"xfactor.py")
    print(json.dumps(run(parser.parse_args().engine.resolve()),indent=2))
