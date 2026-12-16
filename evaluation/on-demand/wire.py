"""Use the same tasks, graders and ledgers and price both confirmation reads separately."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import demand
from demand import require
from integrations.continuation import expand


def size(packet):
    return 1+len(json.dumps(packet,indent=2,ensure_ascii=False).encode())


def restrict(full, target):
    """A client can walk the links in the complete result on its own."""
    wanted = {target}
    for row in reversed(full["findings"]):
        if row["attempt"] in wanted:
            wanted.update(row["depends_on"])
    rows = [r for r in full["findings"] if r["attempt"] in wanted]
    require(len(rows)==len(wanted) and rows[-1]["attempt"]==target,"Absent premise")
    return dict(full,findings=rows,counts={"current":len(rows)},target_attempt=target)


class Reader(demand.Ledger):
    def __init__(self, home):
        super().__init__(home)
        self.previous = self.confirmation = None
        self.meter = Counter()
        self.focused = False

    def call(self, action, *values):
        before = self.returned
        scope = None
        if action=="retest":
            self.focused = "--attempt" in values
        if action=="trace" and "--attempt" in values:
            scope = values[values.index("--attempt")+1]
            if not self.focused:
                values = ("--claims",)
        patch = action=="submit" and "--next" in values
        if patch:
            values = tuple("--changes" if arg=="--next" else arg for arg in values)
        response = super().call(action, *values)
        label = "change" if patch else action
        self.meter[label] += self.returned-before
        if patch:
            response = expand(self.previous,response)
            self.meter["expanded"] += size(response)
        if patch or action=="next":
            self.previous = response
        if scope is not None:
            if not self.focused:
                response = restrict(response,scope)
            self.confirmation = scope,response["findings"]
        return response

    def cost(self, start):
        result = super().cost(start)
        result["components"] = dict(self.meter)
        if self.confirmation:
            # Price an additional, read-only confirmation AFTER the answer.
            # It never steers either solver. The trial-level clock covers it.
            target,proof = self.confirmation
            before = self.returned
            extra = demand.clock()
            flags = () if self.focused else ("--attempt",target)
            view = super().call("trace","--claims",*flags)
            alt = restrict(view,target) if self.focused else view
            require(alt["target_attempt"]==target and alt["findings"]==proof,
                    "Different conclusions or conditions on the other view")
            result["comparison_read"] = dict(demand.spent(extra),bytes=self.returned-before)
        return result


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    args = cli.parse_args()
    demand.Ledger = Reader
    demand.run(args.out)
