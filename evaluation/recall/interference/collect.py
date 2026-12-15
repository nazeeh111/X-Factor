"""Check every wire receipt, only after the last assignment has closed."""
from argparse import ArgumentParser
import gzip
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import seal
from instrument import sha, check


def audit(root, measurement, author, reader, destination):
    seal.runtime((root/"live").resolve())
    from score import verify
    from supply import compact, decode, read, slot, write
    from view import digest

    prepared, keys = seal.inputs(measurement, author, reader)
    freeze = read(HERE/"freeze.json")
    check(seal.cases(prepared, keys) == freeze, "Changed frozen assignments")
    order = [seal.name(i) for i in range(96)]
    check(order == read(root/"indices.json"), "Different order")
    for name, group in (("jobs",order[:18]), ("resumed",order[17:])):
        check(set(group) == {p.name for p in (root/name).iterdir() if p.is_dir()}, "Incomplete set of desks")
    # Only the unassigned staging of desk 18 existed on the earlier host.
    unused = root/"jobs"/order[17]
    check(not (unused/"opened.json").exists()
          and {p.name for p in (unused/"desk").iterdir()}=={"ask.py"}, "Multiple starts")
    jobs = [root/("jobs" if i<17 else "resumed")/key for i,key in enumerate(order)]
    # In particular, do not look at request bodies during an active window.
    for p in jobs:
        check(sum((p/(k+".json")).is_file() for k in ("done","unopened","interrupted"))==1,
              "Open or ambiguous desk")
    lines, digests = [], {}
    for i, (key, folder) in enumerate(zip(order,jobs)):
        desk = folder/"desk"
        check(sha((desk/"ask.py").read_bytes()) == freeze["instrument"]["ask.py"], "Client changed")
        ready = dict(slot=key, client=freeze["instrument"]["ask.py"])
        check(read(folder/"ready.json") == ready, "Wrong opening")
        data = slot(prepared,i)
        check(sha((root/"slots"/(key+".json")).read_bytes()) == freeze["slots"][key], "Changed desk")
        stopped = (folder/"interrupted.json").is_file()
        check(stopped==(i in (15,16)), "Unknown restart")
        if stopped:
            check(read(folder/"interrupted.json")==dict(slot=key, opened=i==15, reason="host_restart",
                  terminal="interrupted" if i==15 else "unopened") and not (folder/"run.json").exists(),
                  "Ambiguous interruption")
        if stopped and i==16:
            check(not (folder/"opened.json").exists(), "Unexpected opening")
            raw = (compact(dict(slot=key,terminal="unopened"))+"\n").encode()
        elif (folder/"unopened.json").is_file():
            check(not (folder/"opened.json").exists() and not (folder/"run.json").exists()
                  and read(folder/"unopened.json") == {"slot":key}, "Unexpected attempt")
            raw = (compact(dict(slot=key,terminal="unopened"))+"\n").encode()
        else:
            if stopped:
                from partial import inspect
                from desk import TOTAL_NS
                observed = read(folder/"opened.json")
                log = folder/"progress.jsonl"
                prefix = [decode(x) for x in log.read_bytes().splitlines()] if log.exists() else []
                state = dict(slot=key, terminal="interrupted", start=observed["start"], clock=observed["wall"],
                             events=prefix, allowance_ns=TOTAL_NS, input=sha(compact(data).encode()))
                inspect(state, data, key)
                raw = (compact(state)+"\n").encode()
            else:
                raw = (folder/"run.json").read_bytes()
                state = decode(raw)
                check(read(folder/"done.json") == dict(slot=key, digest=digest(raw)), "Wrong completion")
                verify(state, data, key)
            check((desk/"closed").read_bytes() == b"", "Missing close")
            check(read(folder/"opened.json") == dict(slot=key, start=state["start"], wall=state["clock"]),
                  "Start clock mismatch")
            log = folder/"progress.jsonl"
            real = [decode(line) for line in log.read_bytes().splitlines()] if log.exists() else []
            # Timing out while awaiting a request leaves the last completed event in progress.
            events = state["events"]
            check(real == events[:-1] or (state["terminal"] in ("expired","interrupted") and real == events),
                  "Mismatched observer progress")
            for j, item in enumerate(events):
                stem = desk/f"{j:04d}"
                request = stem.with_suffix(".request").read_bytes()
                check(request == compact(item["request"]).encode() and
                      sha(request) == stem.with_suffix(".sent").read_text() == item["request_sha256"],
                      "Mismatched client request")
                if "sent" in item:
                    reply = stem.with_suffix(".reply").read_bytes()
                    check(sha(reply) == item["sha256"] == stem.with_suffix(".ready").read_text()
                          and len(reply) == item["bytes"], "Reply changed")
                    ack = stem.with_suffix(".ack")
                    observed = ack.read_text() if ack.is_file() else None
                    # A late disk write is never evidence of earlier receipt.
                    if item["ack"] != observed:
                        check(item["ack"] is None and state["terminal"] == "expired"
                              and j == len(events)-1 and observed in ("ok "+sha(reply), "no "+sha(reply)),
                              "Receipt changed")
                        print("Uncredited late acknowledgment", i+1)
        check(raw == (compact(decode(raw))+"\n").encode(), "Noncanonical observer record")
        if any(x in raw for x in (b"/Users/", b"/home/", b"/private/", b"/var/folders/", b".validation/")):
            print("Inspect local path before sharing", i+1)
        lines.append(raw)
        digests[key] = sha(raw)
    destination.mkdir()
    write(destination/"closed.json", digests)
    content = b"".join(lines)
    (destination/"runs.jsonl.gz").write_bytes(gzip.compress(content,mtime=0))
    print(len(lines), "verified desks, uncompressed SHA-256", sha(content))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--measurements", type=Path, default=HERE/"measurements")
    p.add_argument("--source", type=Path, default=HERE/"cases")
    p.add_argument("--reader", type=Path, default=HERE/"review/predictions.json")
    config = p.parse_args()
    audit(config.root, config.measurements, config.source, config.reader, config.destination)
