"""Adapter for the two extension points in DeepMind's published FunSearch loop.

Use an isolated environment. Supply --upstream as a directory containing a
checkout named 'funsearch'. No generated code is executed.
"""
import ast
import hashlib
import importlib
from pathlib import Path
import sys
from unittest.mock import patch

import priority


REVISION = "cc53f274237d7ab05c19df939edbc1f9616a7c19"
FILES = {
    "code_manipulation": "8538521e64b0f92a95ee88d0617dd499129a1de19d9502aacba3f109b77f7b3b",
    "config": "bd118e9579e7230d8b1c969a0fc4e10fadcbfa116993c7aadfb988ac4fb500a6",
    "evaluator": "81647818f5f12d9af535959d9042c62ffcb687385ac7d5b2ffbf01a6401542c1",
    "funsearch": "a5b9aa2e562e98d1843dd51de28758df3b51432e3244aadf99686db995d4c922",
    "programs_database": "b2bef312d04861f467f304f65788efe959f0493818976b052c46b4703151affc",
    "sampler": "7139b27a312065d53e7f17e5feada17b98107fdb39d71b0b47acd42f9f8a38ac",
}
SPECIFICATION = '''@funsearch.run
def evaluate(panel: int) -> float:
  """Maximize mean worst-case retained determinant divided by the exact optimum."""
  return score_panel(panel, priority)


@funsearch.evolve
def priority(k: int, n: int, d: int, w: int, q: int, u: int, b: int, p: int, s: int, r: int) -> int:
  """Use one arithmetic expression over the supplied integer features."""
  return d
'''


class EndOfBudget(Exception):
    pass


def load_upstream(directory):
    folder=Path(directory).resolve()/"funsearch"/"implementation"
    for name,expected in FILES.items():
        path=folder/(name+".py")
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError("Different FunSearch source "+name)
    sys.path.insert(0,str(folder.parent.parent))
    modules={}
    try:
        for name in FILES:
            obj=importlib.import_module("funsearch.implementation."+name)
            if Path(obj.__file__).resolve()!=folder/(name+".py"):
                raise ValueError("Module shadowed "+name)
            modules[name]=obj
    finally:
        sys.path.pop(0)
    return modules


def run(directory, panels, ask, *, seed):
    """The same push/pull callback supplies answers for all experimental arms."""
    objects=load_upstream(directory)
    import numpy as np
    sampler=objects["sampler"]
    evaluator=objects["evaluator"]
    config=objects["config"]
    np.random.seed(seed)
    latest={}

    class Model(sampler.LLM):
        def _draw_sample(self, prompt):
            value=ask(prompt,latest["reply"])
            if value is None:
                raise EndOfBudget
            latest["pending"]=value
            try:
                priority.expression(value)
            except (SyntaxError,ValueError,RecursionError):
                # Send a syntactically valid but ineligible expression to the evaluator.
                return "  return 1 // 0\n"
            return f"  return {value.strip()}\n"

    class PanelEvaluator(evaluator.Sandbox):
        def run(self,program,function_to_run,test_input,timeout_seconds):
            if function_to_run!="evaluate" or test_input!=0:
                raise ValueError("Unregistered evaluation")
            expected=latest.pop("pending","d")
            try:
                fn,=[f for f in ast.parse(program).body if isinstance(f,ast.FunctionDef) and f.name=="priority"]
                ret=fn.body[-1]
                if (not isinstance(ret,ast.Return) or
                        ast.dump(ret.value)!=ast.dump(ast.parse(expected.strip(),mode="eval").body)):
                    raise ValueError("Unexpected proposal")
                value,rows=priority.assess(panels,expected)
                latest["reply"]=(expected,value,rows)
                return value/1000000,True
            except (SyntaxError,ValueError,ArithmeticError,RecursionError):
                latest["reply"]=(expected,None,[])
                return None,False

    spec=config.Config(programs_database=config.ProgramsDatabaseConfig(num_islands=2),
                       num_samplers=1,num_evaluators=1,samples_per_prompt=1)
    with patch.object(sampler,"LLM",Model),patch.object(evaluator,"Sandbox",PanelEvaluator):
        try:
            objects["funsearch"].main(SPECIFICATION,[0],spec)
        except EndOfBudget:
            return
