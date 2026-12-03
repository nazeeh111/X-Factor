"""Independently check the published support-one window and support-two coverage."""

import csv
import gzip
from itertools import zip_longest
import json
import sys

from check import (ROOT, check_witness, has_solution, require, residual_primes,
                   verify as verify_cutoffs)


def verify(packet):
    response = packet["response"]
    certificate = response["certificate"]
    if certificate["kind"] == "finite-shift-cutoffs-v1":
        return verify_cutoffs(packet)
    require(certificate["kind"] == "finite-shift-and-window-v1", "certificate kind mismatch")
    baseline = {"objective": packet["objective"], "response": {"certificate": certificate["cutoffs"]}}
    baseline_result = verify_cutoffs(baseline)
    require(baseline_result["status"] == "partial", "cutoff certificate failed")
    upper = certificate["support_one_success_cutoff"]
    record = certificate["support_one_success_record_prime"]
    exception = certificate["support_one_exception_prime"]
    beyond_window = certificate["exception_least_support_one_shift"]
    per_class = certificate["cutoffs"]["classes"]
    failures = []
    found_record = False
    with gzip.open(ROOT / "support-one.csv.gz", "rt", newline="") as witness_file:
        rows = csv.reader(witness_file)
        require(next(rows) == ["p", "d", "u", "k"], "support-one columns mismatch")
        for p, row in zip_longest(residual_primes(), rows):
            require(p is not None and row is not None, "support-one coverage differs from sieve")
            row_p, d, u, k = map(int, row)
            require(p == row_p, f"support-one expected p={p} but got p={row_p}")
            window = min((p - 1) // 2, p.bit_length() ** 2)
            last_shift = 4 * window - 1
            require(last_shift < p, f"window may allow a nonminimal x at {p}")
            require(per_class[str(p % 840)]["two_shift"] <= last_shift,
                    f"support-two global witness bound exceeds window at {p}")
            if d == 0:
                require(u == k == 0 and p == exception, f"unexpected absent witness at {p}")
                require(all(not has_solution(p, shift, 1) for shift in range(3, last_shift + 1, 4)),
                        f"false support-one failure at {p}")
                require(last_shift < beyond_window < p and beyond_window % 4 == 3 and
                        all(not has_solution(p, shift, 1)
                            for shift in range(last_shift + 4, beyond_window, 4)) and
                        has_solution(p, beyond_window, 1),
                        "incorrect first shift beyond the window")
                failures.append(p)
                continue
            require(d <= min(last_shift, upper), f"support-one witness outside bounds at {p}")
            check_witness(p, d, u, k, 1)
            if p == record and d == upper:
                require(all(not has_solution(p, shift, 1) for shift in range(3, upper, 4)),
                        f"smaller support-one shift exists at the record prime {p}")
                found_record = True
    require(failures == [exception] and found_record, "missing failure or record")
    return {"status": "partial", "detail": (
        baseline_result["detail"]
        + f" The published support-two window works on this entire finite domain. Its support-one "
        + f"window fails only at {exception:,}, whose first support-one shift is {beyond_window:,}. "
        + f"The sharp cutoff for the support-one successes is {upper:,}, attained at {record:,}."
    )}


def main():
    try:
        result = verify(json.load(sys.stdin))
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"status": "unresolved", "detail": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
