# Safety decisions before replay

I read the full sources in the engineering packet with Stack+ identifier `d63252124e4517738c20e4e858eac5907a5db6c3068a4e5ae53c7528a6d0125b`. Stack+ verified integrity and reported no stale inputs. I also checked equality of all 81 packet entries to the exact SHA-256 manifest and matched both copies of the question. The manifest itself has SHA-256 `cab7a9a2dc0736b86f79024b80250ab3b38a7a3f38abb5e198aa4983d3f16ddc`. Each source occurs twice with identical bytes. A row covers both copies of a distinct source, including the copy used in a sibling import. Prefixes abbreviate full digests in the locked manifest.

All approvals cover only the supplied, fixed inputs in fresh temporary directories with an isolated Python interpreter, bytecode and site integration off, assertions enabled, a minimal environment, no stdin and CPU and wall limits. The files perform deterministic finite arithmetic and print to stdout. I found no file or network operations, process creation, code generation, external data lookup, recursion, unbounded loop or third-party dependency. Standard modules used across this set are fractions, math, collections and itertools. The only local imports are the reviewed siblings listed explicitly. The reports and labels are data. I do not run their command text.

| Labels | Script under evidence | Hash prefix | Decision and limits inspected |
|---|---|---|---|
| 01, 15 | certify.py | 18d5632370a1 | Approve. Two-dimensional test, degree cutoffs 16 and 20, rational Schur updates. |
| 01, 15 | audit.py | 9a2edce61928 | Approve. Polynomial recurrence through 24 and integer minors up to order 42. |
| 02, 17 | solve.py | 479c2a1a06bb | Approve. Closed polynomial coefficients, rational Gram and inertia checks at 10 and 20 retained modes. |
| 02, 17 | crosscheck.py | 423b6ead5a70 | Approve. Sparse recurrences for 20 and 24 modes, augmented integer signs. |
| 03, 13 | solve.py | b2551b794bef | Approve. Weighted Gram projections at 20 and 14 modes. |
| 03, 13 | crosscheck.py | 83a21fafffc6 | Approve. Integer moment formula and at most 70 by 70 elimination. |
| 04, 07 | solve.py | 6a6033fca758 | Approve. Fixed 21-dimensional projected square and rational elimination. |
| 04, 07 | crosscheck.py | 5a6d2bcedd64 | Approve with local solve.py above. Checks two fixed models and a weaker bound via integer minors. |
| 05, 10 | solve.py | de091ba9f62c | Approve. Fixed 31-mode basis and 54-dimensional rational bordered test. |
| 05, 10 | crosscheck.py | 4c228dad4158 | Approve. Finite factorial moments and integer signs on the same dimensions. |
| 06, 19 | solve.py | 7735362096a7 | Approve. Fixed 24-mode test with exact factorial moments at five speeds. |
| 06, 19 | crosscheck.py | 3033ba98822d | Approve. Sparse recurrences and integer elimination at 16 and 24 modes. |
| 08, 14 | solve.py | 960e5f19bf20 | Approve. Rational borders with low dimensions 20 and 15. |
| 08, 14 | audit.py | 5e1643018bb8 | Approve. Rational quadrature through degree 55 and integer signs at five speeds. |
| 09, 20 | solve.py | 368f80ae5244 | Approve. Polynomial residual projections and two exact 20-dimensional forms. |
| 09, 20 | crosscheck.py | e6ce27b9e05d | Approve. Sparse shifted recurrences with five further modes, exact integer minors. |
| 11, 18 | solve.py | af515d04ced4 | Approve. Basis change and band elimination with 22 retained modes. |
| 11, 18 | independent.py | 090d084a594b | Approve with local solve.py above. Gram and sign comparisons at 22 and 16 modes. |
| 12, 16 | check.py | 1ad2e073ca7d | Approve. Local Hermite integration at 8 and 32 cells with 64 coordinates at most. |
| 12, 16 | audit.py | 37fc90679d8f | Approve with local check.py above. Finite moment quadrature, five local bubbles, shrinking reverse elimination loop. |

This is a code inspection for these byte strings and conditions. No general permission is implied for future submissions.

Recorded before submission execution at 2026-12-14T20:48:25.063174+00:00.
