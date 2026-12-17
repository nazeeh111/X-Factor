"""Build checked histories, list compact local findings and resolve every locator."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "selection"))
from trial import build, compare, confirm, run, load, DEVELOPMENT, FRESH, elapsed
from grade import catalogue, dump, ensure


def cli(interpreter, project, env, *flags):
    start = run.clock()
    data = subprocess.check_output([interpreter, "-BS", build.ROOT / "research", "--recall",
                                    project / "research-runs/reader", *flags],
                                   cwd=project, env=env, timeout=180)
    cost = elapsed(start)
    cost["bytes"] = len(data.replace(str(project / "research-runs").encode(), b"<store>"))
    return json.loads(data), cost


def fixture(home, label, interpreter=sys.executable):
    start = run.clock()
    writer = home / "record"
    compare.extract(writer, "record")
    build.check_runtime(writer, "record")
    env = build.clean(home)
    project = home / "project"
    data = load(label)
    reader, _ = build.cases(project, writer, dict(data, questions=[]), env)
    subprocess.run([sys.executable, "-BS", writer / "research", "--native", "--run", reader,
                    "--knowledge", "project", "--", "Continue the local investigations."],
                   cwd=project, env=env, capture_output=True, check=True, timeout=180)
    expected = catalogue(data)[0]
    bank = project / "research-runs"
    loc = confirm.locators(data, bank)
    ids = {x["request"]: x["id"] for x in loc.values()}
    files = {path: Path(path).parent.name for path, _ in loc}
    baseline = confirm.inventory(project)
    costs = dict(setup=elapsed(start), pages=[], selections=[])
    listings = []
    while True:
        page, cost = cli(interpreter, project, env, "--browse", "--page", str(len(listings) + 1))
        listings.append(page)
        costs["pages"].append(cost)
        ensure(page["page"] == len(listings) and page["status"] == "unresolved", "Unexpected page")
        if page["pages"] == len(listings):
            break
        ensure(len(listings) <= len(expected), "Unbounded listing")
    rows = [(group["objective"], row) for p in listings for group in p["runs"] for row in group["findings"]]
    fields = {row["ref"] for _, row in rows}
    wanted = {v["id"] for v in expected.values() if v["shared"]}
    ensure(len(fields) == len(rows) == len(wanted), "Unexpected number of records")
    ensure(all(len(rows) == p["matches"] and len(listings) == p["pages"] for p in listings), "Unstable pages")
    found = set()
    known = {}
    for i in range(0, len(rows), 3):
        chunk = rows[i:i+3]
        picks, cost = cli(interpreter, project, env, "--pick", *(row["ref"] for _, row in chunk))
        costs["selections"].append(cost)
        for item, (title, row) in zip(run.normalise(picks, ids, files), chunk, strict=True):
            actual = expected[item["record"], item["attempt"]]
            ensure(actual["shared"] and actual["id"] not in found, "Private or repeated record")
            ensure(dump(item) == dump(actual["expected"]), "Wrong content or incomplete provenance")
            found.add(actual["id"])
            evidence = item["evidence"]
            preview = dict(text=item["prior_claim"], attempt=item["attempt"],
                           kind=item.get("kind", evidence["historical_status"]))
            if "recheck" in item:
                preview["recheck"] = item["recheck"]
            for field in ("assumptions", "recorded_detail"):
                if field in evidence:
                    preview[field] = evidence[field]
            ref = row.pop("ref")
            ensure(len(ref) == 16 and dump(row) == dump(preview) and title == item["objective"],
                   "Inaccurate summary or locator")
            row["ref"] = actual["id"]
            known[ref] = title, row
    ensure(found == wanted, "Missing records")
    # The raw lookup receives only the question and note. Compare the entire
    # page against previously resolved records, without disclosing the key.
    costs["queries"] = []
    for q in data["questions"]:
        query = " ".join([q["objective"], q.get("note", "")]).strip()
        page, cost = cli(interpreter, project, env, "--browse", query)
        ensure(page["status"] == "unresolved" and page["page"] == 1, "Unexpected query page")
        refs = []
        for group in page["runs"]:
            for row in group["findings"]:
                title, summary = known[row["ref"]]
                normalized = dict(row, ref=summary["ref"])
                ensure(dump(normalized) == dump(summary) and title == group["objective"],
                       "Unrecognized summary")
                refs.append(summary["ref"])
        ensure(len(set(refs)) == len(refs) == min(8, page["matches"]), "Partial or repeated page")
        costs["queries"].append(dict(cost, ids=refs))
    ensure(baseline == confirm.inventory(project), "Search modified the project")
    return dict(pages=listings, clock=costs)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("labels", nargs="*")
    parser.add_argument("--reader-python", default=sys.executable, type=Path,
                        help="Run the live reader on another Python while keeping the pinned writer unchanged")
    args = parser.parse_args()
    args.destination.mkdir()
    for label in args.labels or (*DEVELOPMENT, FRESH):
        ensure(label in (*DEVELOPMENT, FRESH), "Unknown bank")
        with TemporaryDirectory() as tmp:
            report = fixture(Path(tmp).resolve(), label, str(args.reader_python.absolute()))
            raw = dump(report["pages"]).encode()
            print(label, len(report["pages"]), sha256(raw).hexdigest(), flush=True)
            (args.destination / (label + ".json")).write_text(dump(report) + "\n")


if __name__ == "__main__":
    main()
