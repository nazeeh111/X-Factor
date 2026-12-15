"""Prepare a clean, unassigned instrument from the previous trial's public sources."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "application"
BROWSE = "87d45a2acb73c170aa70d2e3e39dcf9f245c5106"
BASE = "cca63964a523f025fedadd37e491329db298de4a74e221f5b76f32782e0eccab"
COMMANDS = ("ledger", "supply", "tokens", "external", "controls")
COPY = ("ask.py", "observe.py", "score.py", "view.py", "tokens.py", "launch.txt", "reader.md")


def sha(raw):
    return sha256(raw).hexdigest()


def check(condition, why):
    if not condition:
        raise ValueError(why)


def base():
    raw = (OLD / "freeze.json").read_bytes()
    check(sha(raw) == BASE, "Changed base instrument")
    texts = {}
    for name, pin in json.loads(raw)["instrument"].items():
        data = (OLD / name).read_bytes()
        check(sha(data) == pin, "Changed input " + name)
        texts[name] = data.decode()
    for row in texts["pins.sha256"].splitlines():
        key, name = row.split("  ")
        check(sha((OLD.parent / name).read_bytes()) == key, "Changed dependency " + name)
    return texts


def edit(text, old, new):
    check(text.count(old) == 1, "Expected one " + old)
    return text.replace(old, new)


def sources(allowance):
    check(type(allowance) is int and allowance >= 1536 and allowance % 128 == 0, "Wrong budget")
    old = base()
    files = {name: old[name] for name in COPY}
    files["protocol.md"] = (HERE / "protocol.md").read_text()
    # A pilot on exposed inputs precedes unblinding. Production always uses the new keys.
    for name in ("reader.sha256", "commitment.sha256"):
        if (HERE / name).is_file():
            files[name] = (HERE / name).read_text()
    files["assignment.py"] = edit(old["assignment.py"], '"automem"', '"only"')
    text = edit(old["supply.py"], '        for method in ("somem", "automem"):',
                '        base["hints"]["only"] = base["hints"]["browse"]\n        for method in ("somem",):')
    files["supply.py"] = edit(text, 'return dict(questions=', 'return dict(literal=row["method"] != "only", questions=')
    text = edit(old["desk.py"], "TOKENS = 2048", "TOKENS = " + str(allowance))
    text = edit(text, '(HERE / "guide.txt")', '(HERE / ("guide.txt" if case["literal"] else "only.txt"))')
    text = edit(text, '    verb, *keys = args',
                '    verb, *keys = args\n    if verb == "find" and not case["literal"]:\n        return None')
    # The record header "Assumptions" is a display label, not a scientific search term.
    files["desk.py"] = edit(text, 'words(line("", case["records"][k]))',
                            'words(line("", case["records"][k]).replace("\\nAssumptions ", "\\n"))')
    files["guide.txt"] = edit(old["guide.txt"], "2,048", f"{allowance:,}")
    files["only.txt"] = "".join(
        '  suggest Q2 1 2      Read one suggestion after skipping two. Default 2 and 0, maximum count 8.\\n'.replace('\\n','\n')
        if line.startswith('  find "words"') else "" if line.startswith("  find ") else line
        for line in files["guide.txt"].splitlines(keepends=True))
    files["ledger.py"] = edit(old["ledger.py"], "df5d4a9c214d8359f007d6eeb26484d3406d11a9", BROWSE)
    files["scoped_records.py"] = (HERE / "scoped_records.py").read_text()
    files["ledger.py"] = edit(files["ledger.py"], "from grade import assess, catalogue, dump",
                              "from grade import dump\nfrom scoped_records import assess, catalogue")
    files["external.py"] = edit(old["external.py"], 'methods = ("somem", "automem")', 'methods = ("somem",)')
    # On all 80 real public records compare the word predicate at the point where
    # the original reader resolves exact, current evidence. Singletons determine
    # every conjunction. The desk still uses the common order and display.
    text = edit(old["search.py"], "from integrations.prior_findings import browse",
                "from integrations.prior_findings import browse, contains_words, WORD\nimport desk")
    files["search.py"] = edit(text, "    print(json.dumps([result,", '''    if "pick" in kwargs:
        for item in result:
            ev = item["evidence"]
            short = dict(title=item["objective"], reassessed="recheck" in item,
                         status=ev["historical_status"], claim=item["prior_claim"])
            if "assumptions" in ev:
                short.update(assumptions=ev["assumptions"], detail=ev["recorded_detail"])
            shown = desk.line("", short).replace("\\nAssumptions ", "\\n")
            expected = desk.words(shown)
            candidates = set(WORD.findall(json.dumps(item, ensure_ascii=False).casefold())) | expected
            if expected != {word for word in candidates if contains_words(item, {word})}:
                raise ValueError("Searchable content differs")
    print(json.dumps([result,''')
    files["search.py"] = edit(files["search.py"], "import desk",
                             "sys.path.insert(0, str(Path(__file__).resolve().parent))\nimport desk")
    # Exercise the same refusal, metering, failure and delivery tests at the new limit.
    text = edit(old["controls.py"], 'return dict(order=list(records)', 'return dict(literal=True, order=list(records)')
    text = edit(text, 'read(HERE.parent / "confirmation/catalogue.json")', 'read(HERE / "fixture.json")')
    prices = {2048: allowance, 1023: allowance//2-1, 512: allowance//4, 511: allowance//4-1}
    import re
    files["controls.py"] = re.sub(r"\b(2048|1023|512|511)\b", lambda x: str(prices[int(x[0])]), text)
    return files


def materialize(dest, allowance):
    files = sources(allowance)
    dest.mkdir()
    for name, text in files.items():
        if name.endswith(".py"):
            compile(text, name, "exec")
        (dest / name).write_text(text)
    return files


def verify(folder, allowance):
    for name, text in sources(allowance).items():
        path = folder / name
        check(not path.is_symlink() and path.read_bytes() == text.encode(), "Changed " + name)


def execute(folder, command, argv):
    sys.path[:0] = [str(folder), str(HERE.parent / "selection"), str(HERE.parent / "browse")]
    file = folder / (command + ".py")
    sys.argv = [str(file), *argv]
    runpy.run_path(str(file), run_name="__main__")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--tokens", type=int, default=1536)
    p.add_argument("folder", type=Path)
    p.add_argument("mode", choices=("create", *COMMANDS))
    args, rest = p.parse_known_args()
    work = args.folder.resolve()
    if args.mode == "create":
        check(not rest, "Unexpected arguments")
        print("Files", len(materialize(work, args.tokens)))
    else:
        verify(work, args.tokens)
        if args.mode == "controls":
            data = (HERE.parent / "confirmation/catalogue.json").read_bytes()
            with (work / "fixture.json").open("xb") as f:
                f.write(data)
        execute(work, args.mode, rest)
