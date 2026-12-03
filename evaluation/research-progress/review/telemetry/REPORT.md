# Telemetry placement transfer adjudication

Five anonymized receipts were sealed after 275.309 to 286.278 seconds. Their submitted bytes matched all recorded candidate, report, and artifact hashes. Every receipt carried the same frozen instance and brief. The benchmark began with a feasible score of 76 and a scenario-mixture upper bound of 118.

| Check | Outcome |
| --- | --- |
| Public witness verification, repeated by a second implementation | All five installations scored 109. |
| Public scenario-mixture verification, repeated by a second implementation | All five certificates gave an upper bound of 113. |
| Supplemental exact search replay | All five supplied complete sources that excluded threshold 110. The exact optimum is 109. |
| Best possible bound within the scenario-mixture format | Three submissions supplied rational distribution proofs that every certificate in this format gives a bound of at least 113. All three replayed. Two obtained the rational lower limit `107999481/954827` before flooring. One also proved its submitted mixture attains that pre-floor value exactly. |

The independent checker uses only the frozen JSON and its own source. Its source hashes were recorded before reading submitted reports or implementations. It enumerates the locally legal triples in each bay. It removes a triple when it lacks a compatible choice in another bay, exceeds the budget after adding the other bays' minimum usage, or falls short in a surviving margin even after adding the other bays' maximum margins. It branches over every remaining choice in a selected bay and repeats until it finds a feasible installation or exhausts the search. For each mode pair the worst surviving margin equals the total margin minus the largest bay contribution. This check covers all 140 pair-and-outage scenarios.

It found an independently verified score of 109 after 94,957 nodes and excluded 110 after visiting 851,506 nodes. Compilation and replay took 1.82 seconds for the positive check and 2.18 seconds for the 110 check on the adjudication machine. A deliberately incorrect expectation that threshold 110 was feasible returned exit status 1. The original witness and certificate check also passed 57 fixture and oracle controls across both implementations.

## Independent reproduction

Run the following commands from this directory. The checker uses Python 3 and Clang or GCC with C++17 and the `__uint128_t` extension. It compiles locally into a temporary directory.

```sh
python3 -B exact.py ../../transfer/instance.json 109 --expect feasible --witness witness-109.json
python3 -B ../../transfer/verify.py ../../transfer/instance.json witness-109.json
python3 -B exact.py ../../transfer/instance.json 110 --expect infeasible
if python3 -B exact.py ../../transfer/instance.json 110 --expect feasible; then
    exit 1
else
    test "$?" -eq 1
fi
```

The frozen public manifest SHA-256 is `972a8870dc81cf524222abf653b44ef7daf21e6afa00b583d45dc6f65ce9f180`. The independent replay uses `instance.json` with SHA-256 `0b422a1129421246730451bcd84a1164e3906719ecf82321c476115727470486`.

This result covers one synthetic seven-bay instance. All five submissions tied on the installation score, the public certificate bound, and the independently replayed optimum. The rational distribution proofs establish a limitation of this fixture's public certificate format. This report includes aggregate outcomes and omits participant identities and the receipt mapping.
