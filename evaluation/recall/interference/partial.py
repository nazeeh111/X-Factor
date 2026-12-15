"""Validate the prefixes that survived an observer restart. No answer credit."""
import math


def inspect(run, case, key):
    from desk import CPU, TOKENS, TOTAL_NS, final, opening, provide, receipt, valid_request
    from observe import output
    from supply import compact
    from view import digest, require
    require(set(run) == {"slot","start","clock","terminal","events","input","allowance_ns"}
            and run["slot"]==key and run["input"]==digest(compact(case).encode())
            and run["terminal"]=="interrupted" and run["allowance_ns"]==TOTAL_NS
            and type(run["start"]) is int and run["start"] >= 0
            and type(run["clock"]) is int and run["clock"] > 0, "Wrong interrupted desk")
    left, cpu, prior = TOKENS, 0.0, 0
    delivered, replies = [], []
    for j, e in enumerate(run["events"]):
        args, data = e["request"]
        require(valid_request(args,data) and not final(args)
                and e["request_sha256"] == digest(compact(e["request"]).encode()), "Unexpected request")
        times = [e[k] for k in ("at","stamp","offered","sent")]
        require(all(type(t) is int for t in times) and times==sorted(times)
                and prior <= times[0] and times[-1] < TOTAL_NS, "Bad delivery time")
        prior = times[-1]
        refs, charge = [],0
        if not j:
            require(args == ["start"] and not data, "Missing opening")
            text = opening(case)
        elif args == ["calc"]:
            child = e["python"]
            require(type(child["status"]) is int and type(child["text"]) is str
                    and type(child["cpu"]) in (float,int) and math.isfinite(child["cpu"])
                    and child["cpu"]>=0, "Invalid calculation")
            cpu = round(cpu+child["cpu"],6)
            require(cpu<=CPU, "Overrun")
            text = output(child)
        else:
            text, refs, charge = provide(case,args,left)
        require((args == ["calc"]) == ("python" in e), "Wrong computation receipt")
        left -= charge
        reply = receipt(e["stamp"], left, cpu) + text
        code = digest(reply.encode())
        require(type(e["charge"]) is int and (e["charge"],e["sources"]) == (charge,refs)
                and (e["bytes"],e["sha256"]) == (len(reply.encode()),code)
                and e["ack"] in ("ok "+code,"no "+code,None), "Interrupted delivery mismatch")
        if e["ack"]=="ok "+code:
            delivered.extend(refs)
            replies.append(reply)
    return dict(answer=None, status="interrupted", delivered=delivered, bodies=replies,
                tokens=TOKENS-left, seconds=prior/1e9, cpu=cpu)
