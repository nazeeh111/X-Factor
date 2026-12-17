"""A small local interface test of the packet adapter. No upstream code is used."""
from types import SimpleNamespace as Box
from unittest.mock import patch
from pathlib import Path
import sys

sys.path.insert(0, str(Path('evaluation/policies').resolve()))
import fun, panels, priority

cases = ('d', ' d', '\td', 'd ', ' d + w', '1 // 0', '0x1f')
training = panels.cohort('public-training', 1, 1)
pending = iter(cases)
observed = []
sampler = Box(LLM=object)
evaluator = Box(Sandbox=object)


def ask(prompt, reply):
    observed.append(reply)
    return next(pending, None)


def loop(specification, inputs, config):
    sandbox = evaluator.Sandbox()
    generator = sampler.LLM()
    sandbox.run(specification, 'evaluate', 0, 10)
    while True:
        generated = generator._draw_sample('synthetic sampler prompt')
        program = specification.replace('  return d\n', generated)
        sandbox.run(program, 'evaluate', 0, 10)


objects = dict(sampler=sampler, evaluator=evaluator,
               config=Box(Config=Box, ProgramsDatabaseConfig=Box),
               funsearch=Box(main=loop))
numpy_stub = Box(random=Box(seed=lambda _: None))
with patch.object(fun, 'load_upstream', return_value=objects), patch.dict(sys.modules, numpy=numpy_stub):
    fun.run('.', training, ask, seed=0)
if [reply[0] for reply in observed] != ['d', *cases]:
    raise ValueError('unexpected adapter reply order')
for source, got, _ in observed[1:]:
    try:
        direct = priority.assess(training, source)[0]
    except (SyntaxError, ValueError, ArithmeticError):
        direct = None
    if direct!=got:
        raise ValueError(f"Inconsistent adapter on {source!r}")
    print(repr(source),direct,got,"PASS")
