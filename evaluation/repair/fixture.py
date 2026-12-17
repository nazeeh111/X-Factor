"""Public synthetic calculation for development before reading the independent cases."""

def answer(field, node_id, group, parents):
    if node_id in ("aa", "bb", "stable"):
        return group["number"]
    if node_id == "pair":
        return parents["aa"] * parents["bb"]
    if node_id == "floor":
        return (parents["pair"] + group["number"]) // 100
    return parents["floor"] + parents["stable"]


def graph():
    nodes = [dict(id=i, question="Exact result for " + i, group=g, parents=p)
             for i,g,p in (("aa", "left", []), ("bb", "right", []), ("stable", "third", []),
                           ("pair", None, ["aa", "bb"]), ("floor", "left", ["pair"]),
                           ("sum", None, ["floor", "stable"]))]
    return dict(nodes=nodes, objective="Check every node in the worked arithmetic example.",
                original={k: {"number": n} for k,n in zip(("left","right","third"), (2,3,8))},
                revisions=[dict(group=g, replacement={"number": n}) for g,n in zip(("left","right"), (4,6))])
