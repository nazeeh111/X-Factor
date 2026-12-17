"""Freeze public selection before measuring unseen designs. Reproduce scores with two algorithms."""
import hashlib
import json

import panels
import priority
import training
from review import check_policy as reader


def population(seed, count, loss, expressions):
    """Report only expressions chosen without seeing this population."""
    independent,_=reader.audit(seed,count,loss,expressions,zero_undefined=True)
    controls=panels.cohort(seed,loss,count)
    results={}
    for text in sorted(expressions):
        rows=[]
        for item in controls:
            try:
                _,witness=priority.assess([item],text)
                row=witness[0]
            except ZeroDivisionError:
                row=dict(error="undefined",maximum=item[1],ppm=0)
            rows.append(row)
        if rows!=independent[text]:
            raise ValueError("Disagreement on a sequence, determinant or worst case")
        results[text]=summary(rows)
    return results


def summary(rows):
    vals=[row["ppm"] for row in rows]
    value=sum(vals)//len(vals)
    if value!=reader.aggregate(rows):
        raise ValueError("Score mismatch")
    return dict(score=value,worst=min(vals),hits=vals.count(1000000),
                undefined=sum("error" in r for r in rows),
                family=[sum(vals[i::3])//len(vals[i::3]) for i in range(3)],
                witness_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest())


def trace(receipt, train):
    """Strictly higher public value only. Failures consume a proposal without changing the incumbent."""
    plan=receipt["plan"]
    if receipt["state"]!="sealed" or not 0<=receipt["elapsed_s"]<=plan["seconds"]:
        raise ValueError("Incomplete result")
    proposals=receipt["proposals"]
    if len(proposals)>plan["limit"]:
        raise ValueError("Proposal ceiling exceeded")
    initial=priority.assess(train,"d")[0]
    if receipt.get("baseline",initial)!=initial:
        raise ValueError("Different seed score")
    improvements=[dict(index=0,submitted_s=0,expression="d",value=initial)]
    last=0
    valid=0
    for i,row in enumerate(proposals,1):
        if row["index"]!=i or not last<=row["submitted_s"]<=receipt["elapsed_s"]:
            raise ValueError("Late or out-of-order proposal")
        last=row["submitted_s"]
        expr=row["expression"]
        request=json.dumps({"proposal":expr}).encode()
        if hashlib.sha256(request).hexdigest()!=row["sha256"]:
            raise ValueError("Request changed")
        verdict=training.verdict(train,expr)
        result=verdict.get("progress_metric",{}).get("value")
        if "value" in row:
            if result!=row["value"] or verdict.get("panel_ppm",[])!=row["panels"]:
                raise ValueError("Public score disagrees with receipt")
        else:
            # A submission interrupted before evaluation is retained as a failed proposal.
            continue
        if result is None:
            continue
        valid+=1
        if result>improvements[-1]["value"] and not receipt["invalid"]:
            improvements.append({k:row[k] for k in ("index","submitted_s","expression","value")})
    return improvements,valid


def public_choices(receipts):
    training_sets={task:training.training(task) for task in training.TASKS}
    inputs={task:set() for task in training.TASKS}
    decisions={}
    for row in receipts:
        task=row["plan"]["task"]
        key=row["plan"]["id"]
        improvements,valid=trace(row,training_sets[task])
        decisions[key]=dict(public_incumbents=improvements,valid=valid)
        inputs[task].update(item["expression"] for item in improvements)
    return decisions,inputs


def sample(receipts,choices,outcomes):
    results=[]
    for row in receipts:
        plan=row["plan"]
        choose=choices[plan["id"]]
        steps=choose["public_incumbents"]
        scores=outcomes[plan["task"]]
        score=lambda x:scores[x["expression"]]["score"]
        seed=score(steps[0])
        selected=steps[-1]
        first=next((s for s in steps if score(s)>=950000),None)
        result=dict(plan,stop=row["stop"],proposal_count=len(row["proposals"]),
                    valid_proposals=choose["valid"],invalid_materials=row["invalid"],
                    chosen=selected["index"],policy=selected["expression"],
                    training_ppm=selected["value"],seed=seed,gain=score(selected)-seed,
                    generalization=score(selected)-selected["value"],
                    saturation_step=first["index"] if first else None,
                    saturation_s=first["submitted_s"] if first else None,
                    at_four=score([x for x in steps if x["index"]<=4][-1]),
                    at_300=score([x for x in steps if x["submitted_s"]<=300][-1]),
                    elapsed_s=row["elapsed_s"],cpu_s=row.get("cpu_s"),setup_s=row["setup_s"],
                    setup_cpu=row.get("setup_cpu"),wait_s=row.get("wait_s"),close_s=row.get("close_s"),
                    prompt_bytes=sum(f["prompt_bytes"] for f in row["feedback"]),
                    feedback_bytes=sum(f["bytes"] for f in row["feedback"]),
                    late_feedback=sum(f["late"] for f in row["feedback"]),
                    ledger_rounds=row.get("ledger_rounds"),commits=row.get("commits"),
                    **scores[selected["expression"]])
        results.append(result)
    return results
