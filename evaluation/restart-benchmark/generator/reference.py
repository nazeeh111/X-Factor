"""Independent implementation. Discrete convex baseline fit by first differences."""
def fit(d, sweep):
    f = q = 0
    samples = []
    for u in sweep["pulse"]:
        f = ((d["fast_tau"]-1)*f + u*d["gain"])//d["fast_tau"]
        q = ((d["slow_tau"]-1)*q + f)//d["slow_tau"]
        samples.append(((16-d["tail"])*f + d["tail"]*q)//160)
    champion = None
    for shift in range(-sweep["lag_limit"], sweep["lag_limit"]+1):
        intervals = [(a-samples[t+shift],b-samples[t+shift],w) for t,a,b,w in sweep["observations"]]
        def value(k):
            return sum(w*((a-k)**2 if k<a else (k-b)**2 if k>b else 0) for a,b,w in intervals)
        lo,hi = -sweep["zero_limit"],sweep["zero_limit"]
        while lo<hi:
            mid=(lo+hi)//2
            if value(mid)<=value(mid+1): hi=mid
            else: lo=mid+1
        item=(value(lo),shift,lo)
        if champion is None or item<champion: champion=item
    return dict(zip(("score","lag","zero"),champion))
