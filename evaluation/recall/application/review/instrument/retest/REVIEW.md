# Independent retest of the repaired instrument

**Proceed with the repaired freeze.** No additional launch blocker appeared on the exposed controls. The assigned review verified at `f066512fb3d2904c651760838847d29ecba541659d4a6bf4658e607057b17eb4`. [Reviewed hashes](reviewed.sha256) cover the instrument and confirmation fixture. I did not access study inputs, keys, active trials, or participant areas.

| Check | Result |
| --- | --- |
| Original interrupted evidence command | BrokenPipe exit 120, zero bytes consumed, 512 fixture tokens charged, no eligible source, no credit despite matching number and reference |
| Original 8,179-byte calculation | Exit 0, recorded as a calculation |
| Actual interrupted opening and valid final reply | Both unconfirmed, zero credit. A second submission was refused |
| Command size and encoding | 8,192 bytes accepted despite JSON expansion. 8,193 bytes and invalid UTF-8 recorded as refusals. Oversize submission was invalid and final |
| Deadline | Submission 1 ns before deadline accepted. At and after deadline expired. Late evidence retained its charge and supplied no source |
| Price mutation | The generic text check accepted the positive one-token fixture prices. The new mandatory digest in `seal.cases` rejected them before staging |
| Grading and assignment | 17,296 truth-table checks passed. The stock assignment, spending and receipt controls passed |

Before grading, compare each run with its recorded completion digest and each slot with the frozen manifest. The replay function alone treats a matching positive acknowledgment as authoritative. The tests confirm that changing it to negative changes credit. A successful flush cannot establish that a host displayed every byte or that an investigator read it. The approved scope allowed testing the price pin, but excluded recalculating the study's own prices.

Run from the X-Factor root with the reviewed snapshot.

```sh
python3 -IBS evaluation/recall/application/review/instrument/check_delivery.py
python3 -IBS evaluation/recall/application/review/instrument/check_scoring.py
python3 -IBS evaluation/recall/application/review/instrument/retest/retest.py
python3 -IBS evaluation/recall/application/controls.py
```
