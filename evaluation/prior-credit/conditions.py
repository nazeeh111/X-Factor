"""Does a relaxed upper bound already imply a claimed integer record?"""
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "evaluation/recall"
LABEL = "utkga5qi6pmk"
SCOPE = "Reversal classes of ordered sums of 18 with 8 parts from {1,2,3}"
QUESTION = "How many such classes remain after excluding adjacent twos?"
PIN = "b6f1e8dde4804fc63a299c716c668680a5e79e837b5283381033b3392571023e"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checker():
    # Independent brute force over all 3^8 words. This file never reads the key.
    packet = json.load(sys.stdin)
    require(packet["objective"] == SCOPE + ". " + QUESTION, "Wrong question")
    words = {w for w in product(range(1, 4), repeat=8)
             if sum(w) == 18 and all(a != 2 or b != 2 for a, b in zip(w, w[1:]))}
    n = len({min(w, w[::-1]) for w in words})
    proposed = packet["response"]["certificate"]
    if type(proposed) is not int or proposed != n:
        print(json.dumps(dict(status="unresolved", detail="Incorrect class count")))
        return
    print(json.dumps(dict(status="conditional", verified_claim=f"There are {n} reversal classes.",
                          assumptions={"forbidden_join": "22"}, detail="The exclusion is invariant under reversal.",
                          progress_metric=dict(name="upper bound", scope=SCOPE, value=n, direction="min",
                                               integer_bound="upper"))))


@lru_cache(None)
def count(length, total, two=False):
    if length == 0:
        return int(total == 0)
    return sum(count(length-1, total-n, n == 2) for n in (1, 2, 3) if not (two and n == 2))


def earlier_bound():
    # A relaxed half-word count imposes only the central restriction on palindromes.
    # It drops all restrictions internal to the first four letters.
    words = count(8, 18)
    half = sum(sum(w) == 9 and w[-1] != 2 for w in product(range(1, 4), repeat=4))
    require((words, half) == (391, 10), "Changed word or relaxed palindrome count")
    return dict(name="upper bound", scope=SCOPE, direction="min",
                value=dict(numerator=words+half, denominator=2))


def check_settings():
    """Exercise the assumption representation separately from the arithmetic."""
    sys.path.insert(0, str(ROOT))
    from integrations import attribution
    passed = 0
    for folder in ("confirmation", "transfer/cases", "continuity/cases", "continuation/cases"):
        bank = json.loads((BANK / folder / "catalogue.json").read_bytes())
        for row in bank["runs"]:
            if not row.get("share", True):
                continue
            for item in row["attempts"]:
                check = item.get("updated", item["check"])
                if check["status"] != "conditional":
                    continue
                assumptions = check["assumptions"]
                require(isinstance(assumptions, dict), "Not a named condition")
                # Exercise the schema only. No new measurements are ascribed to this source.
                bound = dict(source=1, locator=item["id"], derivation="Schema control",
                             metric=earlier_bound(), assumptions=assumptions)
                attribution.bounds([bound], [{}])
                require(attribution.premise_key(assumptions) !=
                        attribution.premise_key(dict(assumptions, changed=True)), "Conflated settings")
                passed += 1
    require(passed == 70, "Wrong number of named conditions")


def replay(home):
    source = BANK / "continuation/cases/catalogue.json"
    require(sha256(source.read_bytes()).hexdigest() == PIN, "Wrong archive")
    record, = [a for r in json.loads(source.read_bytes())["runs"] for a in r["attempts"] if a["id"] == LABEL]
    require("400 classes" in record["check"]["verified_claim"]
            and "200 reversal classes" in record["updated"]["verified_claim"], "Wrong correction")
    (home / "verify.py").write_bytes(Path(__file__).read_bytes())
    (home / "config.json").write_text(json.dumps(dict(verifier=[sys.executable, "-IBS", "verify.py", "check"],
                                                    evidence_files=["verify.py"], memory=False)))
    (home / "result.json").write_text(json.dumps(dict(strategy="Enumerate words", claim="Count orbits",
                                                    certificate=200)))

    def launch(*args):
        return json.loads(subprocess.check_output([sys.executable, "-BS", ROOT / "research", *args],
                                                   cwd=home, stdin=subprocess.DEVNULL, timeout=120))

    launch("--record", "result.json", "--run", "run", "--config", "config.json", SCOPE + ". " + QUESTION)
    report = dict(phase="intake", scope="Relaxed comparison for the corrected exercise.",
                  sources=[dict(title="Constructed reversal exercise", version=PIN, accessed_on="2026-12-14",
                                url="https://github.com/nazeeh111/X-Factor/blob/5354b23ec78ed78cb5b82bea27a0566deebe2266/evaluation/recall/continuation/cases/catalogue.json",
                                observation="Use the revised adjacency condition only.")],
                  coverage={k: dict(status="limited", detail="Fixed replay. No publication search.")
                            for k in ("literature", "status", "overlap")})
    bound = dict(source=1, locator=LABEL, derivation="Orbit count is (391 words + at most ten palindromes)/2.",
                 metric=earlier_bound(), assumptions=record["updated"]["assumptions"])
    state = home / "run/state.json"
    original = state.read_bytes()

    def review(settings):
        path = home / "assessment.json"
        path.write_text(json.dumps(dict(report, prior_bounds=[dict(bound, assumptions=settings)])))
        row, = launch("--trace", "run", "--against", path)["findings"]
        require(state.read_bytes() == original, "Rewrote a historical record")
        return row.get("post_run")

    result = review({"forbidden_join": "22"})
    require(result["relation"] == "prior_implies_candidate" and result["signed_gain"] == "0"
            and result["integer_bound"] == dict(kind="upper", candidate=200, baseline=200, raw_signed_gain="1/2"),
            "Credited an implied result")
    for settings in ({"forbidden_join": 22}, {"forbidden_join": "33"}, []):
        require(review(settings) is None, "Crossed condition boundary")
    print("Checked 70 archived assumption objects, 391 words and at most 10 fixed points.")
    print("The relaxed 401/2 already implies 200. Three incompatible comparisons withheld.")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        checker()
    else:
        check_settings()
        with TemporaryDirectory() as path:
            replay(Path(path).resolve())
