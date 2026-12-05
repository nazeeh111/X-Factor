# First handoff verification record

1. Copied the project observations byte-for-byte. SHA-256 of the input is `dc86ba0579da0fcd87199e453002cc3b6355b92ccf4c5989232aa8cb1fb1a939`.
2. Generated 22 triples and the minimax decision with solve.py. SHA-256 of answer.json is `42da938cf4c01547e3cfa9b8f90abed54a2acb0562f57c7c074675372e65be5c`. SHA-256 of feasible_triples.json is `b71023eaf92e0ce8bceac01ac823c9633c7cce6acd8dce7d915dca6540743546`.
3. Replayed in an empty temporary directory with only observations.json, solve.py and check.py. Running `python3 -I solve.py` reproduced both output files byte-for-byte. Running `python3 -I check.py` independently validated the full list and every field, including survivor peaks 9, 6, 5 and 5.
4. Passed an otherwise correct answer with best_tick changed from 5 to 6 to `python3 -I check.py wrong.json`. It exited unsuccessfully with a reconstruction mismatch. The correct answer retained its original bytes.
5. All three accelerations remain feasible. The open experimental action is a new reading at tick 5. [report.md](report.md) gives the remaining forecast uncertainty and restart procedure.
