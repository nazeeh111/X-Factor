"""Use the pinned upstream classes on a known development proposal trace."""
from pathlib import Path
import sys
import fun
import priority
import panels


def main(directory):
    cohort=panels.cohort("development",1,6)
    answers=["d"," d","\td"," d + w","0x1f","w","s if k<n else w","d//0","r","w if bad","(d+w)*(w+d)"]
    prompts=[]
    def ask(prompt,reply):
        expr,score,choices=reply
        i=len(prompts)
        if expr!=(answers[i-1] if i else "d"):
            raise ValueError("Proposal order changed")
        try:
            direct,truth=priority.assess(cohort,expr)
        except (ValueError,ZeroDivisionError,SyntaxError):
            direct,truth=None,[]
        if score!=direct or choices!=truth or "def priority_v" not in prompt:
            raise ValueError(f"Adapter mismatch at {i}")
        print(i,len(prompt.encode()),repr(expr),score)
        prompts.append(prompt)
        return answers[i] if i<len(answers) else None
    fun.run(directory,cohort,ask,seed=321)
    if len(prompts)!=len(answers)+1 or len(set(prompts))<2:
        raise ValueError("Missing adaptive prompt")
    print("Real upstream sampling and evaluator loop passed")


if __name__=="__main__":
    main(Path(sys.argv[1]))
