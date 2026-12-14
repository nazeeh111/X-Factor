"""Deterministic desk interface. Receives a single anonymized session without any answer key."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from supply import line
from view import decode, require

WALL = 360
CPU = 30
TOKENS = 2048
LIMIT = 8192
WIRE = 8 * LIMIT  # JSON escaping and argument delimiters
TOTAL_NS = WALL * 10**9
WORD = re.compile(r"[^\W_]+")


def opening(case):
    groups = defaultdict(list)
    for ref in case["order"]:
        groups[case["records"][ref]["title"]].append(ref)
    questions = [k + " | " + row["objective"] + ("\nReturn note | " + row["note"] if row.get("note") else "")
                 for k, row in case["questions"].items()]
    inventory = [" ".join(v) + " | " + k for k, v in groups.items()]
    return ((HERE / "guide.txt").read_text().rstrip() + "\n\nQuestions\n" + "\n".join(questions)
            + "\n\nShared investigations\n" + "\n".join(inventory) + "\n")


def words(raw):
    return set(WORD.findall(raw.casefold()))


def selection(case, args):
    if not 1 <= len(args) <= 9 or not all(type(k) is str and len(k) <= 300 for k in args):
        return None
    verb, *keys = args
    if verb == "open":
        if not keys or not all(k in case["records"] for k in keys):
            return None
        return keys
    if verb not in ("find", "suggest") or not 1 <= len(keys) <= 3:
        return None
    if not all(re.fullmatch("[0-9]{1,2}", s) for s in keys[1:]):
        return None
    count = int(keys[1]) if len(keys) >= 2 else 2
    offset = int(keys[2]) if len(keys) == 3 else 0
    if not 1 <= count <= 8:
        return None
    if verb == "suggest":
        if keys[0] not in case["suggestions"]:
            return None
        refs = case["suggestions"][keys[0]]
    else:
        query = words(keys[0])
        if not query:
            return None
        refs = [k for k in case["order"] if query <= words(line("", case["records"][k]))]
    return refs[offset:offset+count]


def final(command):
    return command in (["finish"], ["refused", "finish"])


def valid_request(command, data):
    return (type(command) is list and bool(command) and all(type(k) is str for k in command)
            and type(data) is str and (not data or command in (["calc"], ["finish"]))
            and sum(len(word.encode())+1 for word in command)+len(data.encode()) <= LIMIT)


def provide(case, args, left):
    if args in (["refused", "input"], ["refused", "finish"]):
        return "Invalid command. Supply at most 8192 UTF-8 bytes including arguments.\n", [], 0
    if args == ["status"]:
        return "Session open.\n", [], 0
    selected = selection(case, args)
    if selected is None:
        return "Unknown command or argument. See your opening brief.\n", [], 0
    body, refs, cost = "", [], 0
    for ref in selected:
        charge = case["costs"][ref][0]
        if cost + charge > left:
            # Do not reveal whether an undelivered search hit even exists.
            break
        body += line(ref, case["records"][ref])
        refs.append(ref)
        cost += charge
    return body or "No deliverable records for this request and remaining allowance.\n", refs, cost


def parse(raw, case):
    """A null or a canonical number followed by one to three distinct source labels."""
    answer = decode(raw)
    require(isinstance(answer, dict) and answer.keys() == case["questions"].keys(), "Wrong questions")
    for entry in answer.values():
        if entry is None:
            continue
        require(type(entry) is list and 2 <= len(entry) <= 4 and all(type(s) is str for s in entry),
                "Use a list with a number and its sources")
        number, *refs = entry
        require(re.fullmatch(r"-?[0-9]{1,120}(/[1-9][0-9]{0,119})?", number)
                and str(Fraction(number)) == number, "Use reduced fractions or integers as strings")
        require(len(refs) == len(set(refs)) and all(k in case["records"] for k in refs),
                "Use different records in the inventory")
    return answer


def receipt(ns, tokens, cpu):
    return f"[remaining {max(0, WALL - ns / 1e9):.2f}s | {tokens} evidence tokens | {max(0, CPU-cpu):.3f} child CPU s]\n"
