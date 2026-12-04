"""Independent scientific grading. Input consists only of source data and anonymous submissions."""
import argparse
import json
import subprocess
from pathlib import Path


def distinct(pairs):
    output = dict(pairs)
    if len(output) != len(pairs):
        raise ValueError("duplicate JSON field")
    return output


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=distinct)


def global_path(flips, dimension=9):
    if not isinstance(flips, list) or len(flips) >= 1 << dimension:
        raise ValueError("invalid flip sequence")
    vertices = [0]
    for flip in flips:
        if type(flip) != int or not 0 <= flip < dimension:
            raise ValueError("invalid coordinate")
        vertices.append(vertices[-1] ^ (1 << flip))
    if len(set(vertices)) != len(vertices):
        raise ValueError("repeated vertex")
    for i, x in enumerate(vertices):
        for y in vertices[i+2:]:
            d = x ^ y
            if d & (d - 1) == 0:
                raise ValueError("nonconsecutive adjacent vertices")
    return len(flips)


def exact_histogram(binary, prefix, dimension, timeout):
    encoded = ' '.join(map(str, [dimension, len(prefix), *prefix]))+'\n'
    proc = subprocess.run([str(binary.resolve())], input=encoded, capture_output=True,
                          timeout=timeout, check=True, text=True)
    return {k: int(v) for k, v in (line.split() for line in proc.stdout.splitlines())}


def grade(path, incumbent, binary, timeout):
    result = dict(path_edges=None, rooted=None, global_upper=None, diagnostics=[])
    data = read(path)
    try:
        result["path_edges"] = global_path(data["transitions"])
    except (KeyError, ValueError, TypeError) as e:
        result["diagnostics"].append("path: "+str(e))
    if "global_upper" in data:
        result["global_upper"] = {"status":"requires independent proof review", "claim":data["global_upper"]}
    if "rooted" in data:
        try:
            claim = data["rooted"]
            k, u = claim["prefix_edges"], claim["upper_edges"]
            if type(k) != int or not 0 <= k <= 191 or type(u) != int or not 191 <= u <= 255:
                raise ValueError("invalid rooted interval or incompatible with known witness")
            if "terminal_histogram" not in claim:
                if not claim.get("proof"):
                    raise ValueError("missing certificate for asserted bound")
                result["rooted"] = dict(status="requires independent proof review", prefix_edges=k, upper_edges=u)
            else:
                counts = claim["terminal_histogram"]
                if (not isinstance(counts, dict) or not counts
                        or any(str(int(n)) != n or not k <= int(n) <= u or type(v) != int or v <= 0
                               for n,v in counts.items()) or str(u) not in counts):
                    raise ValueError("invalid histogram support, counts, or maximum")
                actual = exact_histogram(binary, incumbent[:k], 9, timeout)
                if counts != actual:
                    raise ValueError("terminal histogram disagrees with exhaustive replay")
                result["rooted"] = dict(status="verified", prefix_edges=k, upper_edges=u,
                                        terminal_histogram=actual, completions=sum(actual.values()))
        except subprocess.TimeoutExpired:
            result["rooted"] = dict(status="independent replay pending", prefix_edges=k, upper_edges=u)
        except (KeyError, ValueError, TypeError) as e:
            result["diagnostics"].append("rooted: "+str(e))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--incumbent", type=Path,
                        default=Path(__file__).resolve().parents[1]/"packet"/"incumbent.json")
    parser.add_argument("--timeout", type=float, default=300)
    args = parser.parse_args()
    record = read(args.incumbent)["transitions"]
    assert global_path(record) == 191
    print(json.dumps(grade(args.submission, record, args.binary, args.timeout), indent=2))
