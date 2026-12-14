"""Reconstruct the matched results, costs and question-level records."""
import argparse
from collections import Counter
import csv
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as a
from assignment import METHODS
from view import digest, require

NAMES = dict(direct="Direct", frozen="Frozen", automatic="Automatic", browse="Browse",
             somem="SoMem", automem="AutoMEM")
VISIBLE = "6fbcc7f5f07e278d7de848580511e9a1f41d9dfd0bab83ae081fe2bfba3155cb"


def ratio(x, n):
    return f"{x/n:.3f}" if n else "—"


def join(items):
    return " / ".join(str(x) for x in items)


def table(fields, rows):
    return ["| " + " | ".join(str(x) for x in row) + " |"
            for row in (fields, ["---"] + ["---:"]*(len(fields)-1), *rows)] + [""]


def outcomes(rows):
    stream = StringIO()
    fields = ("trial", "block", "session", "method", "id", "question", "domain", "note",
              "positive", "needed", "attempted", "available", "number", "sources", "unseen",
              "only_suggest", "correct", "dispatch_credited")
    writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow(dict(r, dispatch_credited=r["correct"] and r["slot"] != a.DISPATCH))
    return stream.getvalue()


def report(bank, prepared, sessions, details):
    rows = a.slice_rows(details)
    require(len(rows) == 768 and len(sessions) == 96, "Expected complete design")
    visible = HERE / "visible.json"
    require(digest(visible.read_bytes()) == VISIBLE, "Visible prices changed")
    counted = a.read(visible)
    require(set(counted) == {t["slot"] for t in sessions}, "Missing token count")
    score_rows, time_rows, use_rows, tokens, windows = [], [], [], [], []
    for m in METHODS:
        group = a.method(rows, m)
        trials = a.method(sessions, m)
        s = a.score(group)
        n = s["full"]
        require(s["positive"] == 96 and s["n"] == 128, "Unbalanced key")
        score_rows.append([NAMES[m], n, s["supported"], s["abstain"], s["numbers"], s["references"],
                           s["available"], s["unseen"], s["marginal"]])
        elapsed, cpu, used, observer = [a.cost(trials, k) for k in ("elapsed", "cpu", "tokens", "observer")]
        perfect = sum(all(r["correct"] for r in group if r["slot"] == t["slot"]) for t in trials)
        valid = sum(not t["censored"] for t in trials)
        time_rows.append([NAMES[m], f"{valid}/16", perfect, f"{elapsed:.3f}", f"{cpu:.6f}",
                          f"{observer:.3f}", used, ratio(elapsed, n), ratio(cpu, n), ratio(used, n)])
        commands = sum((Counter(t["commands"]) for t in trials), Counter())
        visits = sum("suggest" in t["commands"] for t in trials)
        hits = sum(t["hits"].get("suggest", 0) for t in trials)
        use_rows.append([NAMES[m], visits, commands["suggest"], hits, commands["find"], commands["open"],
                         commands["calc"], a.cost(trials, "failed"), a.cost(trials, "deliveries") -
                         a.cost(trials, "distinct")])
        pricing = sum((Counter(counted[t["slot"]]) for t in trials), Counter())
        tokens.append([NAMES[m], *[pricing[k] for k in ("opening","requests","replies","calculator","submission")]])
    for i, t in enumerate(sessions, 1):
        group = [r for r in rows if r["slot"] == t["slot"]]
        require(len(group) == 8, "Missing question")
        windows.append([i, t["block"] + 1, t["session"] + 1, NAMES[t["method"]], t["status"],
                        a.score(group)["full"], f'{t["elapsed"]:.3f}', t["tokens"], f'{t["cpu"]:.6f}',
                        t["commands"].get("suggest", 0)])
    lines = ["# Evidence use in 96 windows", "",
             "The main table uses all dispatched investigators. A separate accounting below treats the "
             "[earlier capacity refusal](capacity.md) as a failed session. "
             "Each method has 128 questions, comprising 96 supported requests and 32 requiring abstention. "
             "The number and source columns test each part separately, including nulls. "
             "Available means all needed records arrived on a supported question. Unseen counts answers "
             "citing undelivered evidence. The last column counts correct answers for which a required "
             "record was delivered only via suggestions.", ""]
    lines += table(["Method", "Full", "Supported", "Null", "Number", "Sources", "Available", "Unseen",
                    "Suggestion only"], score_rows)
    lines += ["## Investigator costs", "",
              "Each valid window lasted at most 360 seconds with a 30-second calculator CPU allowance "
              "and 2,048 evidence tokens. Open time includes the closing interval. All times are seconds. "
              "Observer costs are separate. Eight correct answers make a perfect window. A dash indicates "
              "an undefined cost at zero successes.", ""]
    lines += table(["Method", "Valid", "Perfect", "Open", "Calc CPU", "Observer CPU", "Evidence",
                    "Open per full", "Calc per full", "Evidence per full"], time_rows)
    lines += ["Uptake counts windows requesting suggestions. Hits count requests that returned records. "
              "Repeats count additional copies delivered within the same window.", ""]
    lines += table(["Method","Uptake","Suggest","Hits","Find","Open record","Calculate","Calc errors","Repeats"],
                   use_rows)
    lines += ["The figures below use o200k_base per delivered message. Opening includes the instructions, "
              "questions, inventory and clock. Other replies include clocks and the charged evidence. "
              "Calculation replies stand separately. Requests are canonical transmitted commands including "
              "calculation source, except that submissions count the submitted text alone. These figures "
              "are diagnostics of visible content. They overlap the evidence budget and do not measure total inference.", ""]
    lines += table(["Method","Opening","Requests","Other replies","Calc replies","Submissions"], tokens)
    lines += ["## Paired comparisons", "",
              "Each cell gives wins / ties / losses against the automatic reader, matching by question and block. "
              "A participant sees eight questions. Shared histories, repeated questions and model family make "
              "these comparisons dependent.", ""]
    fields = sorted({r["domain"] for r in rows})
    partitions = [rows] + [[r for r in rows if r["block"]==i] for i in (0,1)]
    partitions += [[r for r in rows if r["domain"]==f] for f in fields]
    lines += table(["Against Automatic","All","First","Second",*fields],
                   [[NAMES[m], *[join(a.paired(group, m)) for group in partitions]]
                    for m in METHODS if m != "automatic"])
    lines += ["## Both keys and alternate readings", "",
              "Each cell gives total full credit. The final column tests the numerical conditions for "
              "preferring Browse over Automatic. Also require a clean disclosure audit. "
              "The [alternative readings](review/interpretations/REVIEW.md) were set before launch.", ""]
    for dropped in (False, True):
        lines += ["### " + ("Capacity refusal charged as a full failure" if dropped else
                             "One observation per assigned investigator"), ""]
        sensitivity = []
        for rule in dict.fromkeys(x["rule"] for x in details):
            group = a.slice_rows(details, rule, dropped)
            sensitivity.append([rule, *[a.score(a.method(group,m))["full"] for m in METHODS],
                                join(a.paired(group)), "yes" if a.preference(group,sessions,dropped) else "no"])
        lines += table(["Key", *[NAMES[m] for m in METHODS], "Paired", "Clears numbers"], sensitivity)
    strict = a.slice_rows(details, dispatch=True)
    group = [a.alternatives(t, True) for t in a.method(sessions, "automatic")]
    s = a.score(a.method(strict, "automatic"))
    n = s["full"]
    charged = [a.cost(group, k, True) for k in ("elapsed","cpu","tokens")]
    lines += [f"Zeroing slot `{a.DISPATCH}` (53rd assignment, zero-based index 52) gives Automatic "
              f"{s['supported']} supported and {s['abstain']} null credits. Its charged cost per full result "
              f"is {ratio(charged[0],n)} elapsed seconds, {ratio(charged[1],n)} calculator seconds and "
              f"{ratio(charged[2],n)} evidence tokens. No other method changes.", "",
              "## Access before any decision", "",
              "For each original desk order, count supported requests whose entire minimal source set fits "
              "within a prefix. Each half has 48 requests. Stop at the first record that does not fit. "
              "Title and overlap baselines sort by shared distinct whole words, with ties in listing order. "
              "The direct condition has no automatic proposals. The ranking diagnostics give no credit "
              "for a number or scientific conclusion.", ""]
    cov = list(a.coverage(bank, prepared))
    lines += table(["Proposals", "Top 3", "Top 8", "256 tokens", "512 tokens", "1,024 tokens"],
                   [[NAMES.get(m, m)] + [join(sum(x[k] for name, b, _, x in cov if name == m and b == i)
                                              for i in (0, 1)) for k in (3,8,256,512,1024)]
                    for m in (*METHODS,"titles","overlap")])
    lines += ["## All assignments", "",
              "Block and session numbers below start at one. In [the question-level data](outcomes.csv), "
              "block and session start at zero and trial starts at one. The ID is the second reader’s label. "
              "The complete compressed receipts are [available for replay](measurements/runs.jsonl.gz).", ""]
    lines += table(["Trial", "Block", "Session", "Method", "Status", "Full", "Open", "Evidence", "CPU", "Suggest"],
                   windows)
    return "\n".join(lines), outcomes(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the two derived reports")
    args = parser.parse_args()
    bank, prepared = a.verified_inputs()
    sessions, rows = a.evaluate(bank, prepared)
    for name, text in zip(("results.md","outcomes.csv"), report(bank, prepared, sessions, rows), strict=True):
        path = HERE / name
        if args.write:
            path.write_bytes(text.encode())
        require(path.read_bytes() == text.encode(), f"Wrong {name}")
    print("Verified 96 receipts, 768 question outcomes and both keys with all seven sensitivities")


if __name__ == "__main__":
    main()
