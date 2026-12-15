"""Compare validation of notes near the 256 KiB boundary. Timing excludes CLI startup."""
from pathlib import Path
import json
import sys
import time
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from integrations import user_context as module


def original(text):
    raw = text.encode("utf-8")
    if (len(raw) > module.NOTE_BYTES or not text.strip() or
            any(unicodedata.category(c) == "Cc" and c not in "\r\n\t" for c in text)):
        raise ValueError
    return raw


if __name__ == "__main__":
    samples = [("ascii", "m=12, q=4\n"), ("unicode", "β→α, correction\t71 µm\r\n"), ("late", "Feasible lemma 42\n")]
    for label, seed in samples:
        text = seed * (module.NOTE_BYTES // len(seed.encode()))
        if label == "late":
            text = text[:-1] + "\x7f"
        for k in range(8):
            pair = []
            for index in ([0, 1] if k%2 == 0 else [1, 0]):
                fn = [original, module.validate][index]
                c, w = time.process_time_ns(), time.perf_counter_ns()
                try:
                    result = fn(text)
                except ValueError:
                    result = None
                dt = time.process_time_ns() - c
                pair.append(result)
                print(json.dumps(dict(sample=label, bytes=len(text.encode()), trial=k, version=index, cpu_ns=dt,
                                      wall_ns=time.perf_counter_ns()-w, valid=result is not None)), flush=True)
            if pair[0] != pair[1] or (pair[0] is None) != (label == "late"):
                raise AssertionError(label)
