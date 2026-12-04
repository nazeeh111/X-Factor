# When does a previous result transfer?

A source calibration had a unique answer. Does a similar target still have one after an observation is removed or corrupted? Two independent direct researchers and two researchers given X Factor's retrieved findings investigated the same four cases. Every researcher returned **all four correct solution sets** and **valid witnesses for all four**.

| Target | Exact result |
| --- | --- |
| Thermal relaxation, complete moment record | Fifth moment 9,439 |
| Thermal relaxation, incomplete record | Every fifth moment from 9,439 through 10,459 |
| Clock synchronization, identifiable record | Offset 9 |
| Clock synchronization, ambiguous record | Offsets 9 or 12 |

The comparison isolated retrieval. Both arms could search the same historical runs, data and verifier programs. X Factor supplied two relevant earlier findings directly. Its memory-disabled control supplied none. Two pairs of fresh researchers had 180 seconds per person for the combined cases. The faster arm changed between repetitions. The exact score and the effect of removing a historical observation mattered more than elapsed time.

The sealed grader checked the thermal endpoints using exact rational arithmetic and independent dual bounds. It checked feasible clock offsets using spanning trees and verified the submitted witnesses against the observations. A prior solution applied without its original conditions earns no credit.

The experiment demonstrated successful retrieval and revalidation. With just two accessible historical sources, direct researchers could recover the same information and reached the same ceiling. These runs do not establish a discovery-rate advantage. The answers and cases are now public. Further independent comparisons need fresh material.

## Replay

Extract the [frozen cases, submissions and scorers](study.zip) into an empty directory and follow its README. It includes the preregistered controls, conditions, native packet bindings and exact replay commands. To reproduce the scored sets and witnesses, run from the extracted directory:

```sh
python3 scorer/restore_inputs.py
python3 scorer/audit.py
python3 scorer/replay.py answers/room-p/sealed-answer.json answers/room-q/sealed-answer.json answers/room-r/sealed-answer.json answers/room-s/sealed-answer.json
```

The native evidence replay is pinned to the frozen engine identified in the archive. A successful replay verifies the recorded scientific results; a new model comparison requires fresh inference.
