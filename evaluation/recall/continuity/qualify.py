"""Experimental selection control. It sees only a question, its last note and returned leads."""
from collections import defaultdict
import json
import re

COUNT={name:str(i) for i,name in enumerate(
       "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
       "fifteen sixteen seventeen eighteen nineteen twenty".split())}
TOKEN=re.compile(r"[\d]+(?:[.,]\d+)?|[^\W\d_]+")
STOP=set(("the a an with from and at to by if there this that its on than through of or within each where "
          "are when every in more then out up per for as one can is was some these either which rather "
          "much without into had only here").split())


def words(text):
    return [COUNT.get(t,t) for t in TOKEN.findall(text.casefold())]


def labels(text,look=1):
    result=defaultdict(set)
    for phrase in re.split(r"[!?|;:\n()\[\]]|[.,](?!\d)",text):
        tokens=words(phrase)
        for i,value in enumerate(tokens):
            if not value.isdecimal():
                continue
            for word in tokens[i+1:i+1+look]:
                if not word.isalpha() or word in STOP:
                    break
                if len(word)>4 and word.endswith("s") and not word.endswith(("ss","is","us")):
                    word=word[:-1]
                result[word].add(value)
    return result


def retain(objective,note,leads):
    """Exclude a conflicting count only if the packet demonstrates alternatives."""
    ask=objective+" "+note
    if len(leads)<2 or re.search(r"\b(compare|both|versus|vs|which|across|together|between|either|any|contrast)\b",
                                 ask,re.I):
        return leads
    tags=[labels(row["prior_claim"]+" "+json.dumps(row["evidence"].get("assumptions") or "")) for row in leads]
    required={name:next(iter(values)) for name,values in labels(ask,2).items()
              if len(values)==1 and sum(name in t for t in tags)>=2
              and len(set().union(*(t.get(name,set()) for t in tags)))>=2}
    return [row for row,t in zip(leads,tags,strict=True)
            if all(name not in t or number in t[name] or number in words(row["prior_claim"])
                   for name,number in required.items())]
