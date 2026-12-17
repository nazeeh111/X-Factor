"""Report precommitted cost and transfer outcomes for all windows."""
from itertools import combinations
from statistics import mean

ORDER=("native","frozen","revised","auto","funsearch")


def aggregate(trials):
    def rate(xs, slot):
        return sum(x[slot]>=950000 for x in xs)

    def totals(xs, slot):
        if any(x.get(slot) is None for x in xs):
            return None
        return sum(x[slot] for x in xs)

    def collect(group):
        x=list(group)
        elapsed=totals(x,"elapsed_s")
        scheduled=totals(x,"seconds")
        gains=sum(s["gain"]>0 for s in x)
        return dict(
            count=len(x),final_ppm=mean(s["score"] for s in x),
            gain_ppm=mean(s["gain"] for s in x),
            holdout_minus_training_ppm=mean(s["generalization"] for s in x),
            worst_ppm=min(s["worst"] for s in x),
            target=[rate(x,k) for k in ("at_four","at_300","score")],
            ever=sum(s["saturation_step"] is not None for s in x),
            improved=gains,elapsed_s=elapsed,assigned_s=scheduled,
            elapsed_per_gain=elapsed/gains if gains else None,
            scheduled_per_gain=scheduled/gains if gains else None,
            **{k:totals(x,k) for k in ("proposal_count","valid_proposals","hits","undefined",
                                        "cpu_s","setup_s","setup_cpu","wait_s","close_s",
                                        "prompt_bytes","feedback_bytes","late_feedback")})

    result={}
    for task in ("S1","S2","all"):
        group=[x for x in trials if task in ("all",x["task"])]
        samples={arm:{(x["task"],x["repeat"]):x for x in group if x["arm"]==arm} for arm in ORDER}
        arms={k:collect(v.values()) for k,v in samples.items()}
        pairs={}
        for left,right in combinations(ORDER,2):
            a,b=samples[left],samples[right]
            if a.keys()!=b.keys():
                raise ValueError("Unmatched trials")
            diff=[a[k]["score"]-b[k]["score"] for k in sorted(a)]
            pairs[left+" minus "+right]=dict(mean_ppm=mean(diff),differences=diff,
                wins=sum(v>0 for v in diff),ties=diff.count(0),losses=sum(v<0 for v in diff),
                same_expression=sum(a[k]["policy"]==b[k]["policy"] for k in a),
                same_outcomes=sum(a[k]["witness_sha256"]==b[k]["witness_sha256"] for k in a))
        result[task]=dict(arms=arms,pairs=pairs)
    return result
