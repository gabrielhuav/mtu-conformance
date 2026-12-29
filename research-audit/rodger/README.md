# Does loss of a separator have the same effect in a three-tape interpreter?

A targeted test after IST 3.1. We fixed the [plan](plan.md) before running the edited three-tape model (commit 0697464). Matching the identities of the activated inputs and inspecting the symbols at the stalls were additional diagnostics. This check uses the same source cases and JFLAP runtime. It tests a different representation and only one family of changes.

## Observations

Every one of the 331 clean runs agreed with its reference at all recorded source boundaries (5,412 + 1,699 observations). These include one reference prefix bounded at 64 actions. The two panels contributed 816 + 508 edited attempts.

| Zero-based XML row | Activated BB3 | Activated transducers | Stalled | Invalid T2 at a boundary | Control at stall |
| --- | ---: | ---: | ---: | ---: | --- |
| 17 | 180 | 118 | 298 | 298 | 2 |
| 23 | 202 | 106 | 308 | 0 | 13 |
| 29 | 204 | 127 | 331 | 96 | 2 or 26 |
| 44 | 145 | 98 | 243 | 0 | 13 |
| Total | 731 | 449 | 1,180 | 394 | |

Each stall reads a physical blank on tape two in a state whose outgoing transitions all require 0 or 1 on that tape. The source-boundary grammar check never signalled in 786 stalled runs. It only inspects boundaries that were reached. No active edited run produced a decision. The fraction of equal exits **among paired decisions is undefined**.

## Matched right extension

For each case [matched.tsv](matched.tsv) joins the book interpreter's row 17 with the four-tape interpreter's `erase_095`. The 298 activated case IDs agree exactly. The four-tape encoding separates blocks and the book encoding terminates each block. On the former, there were 208 equal exits, 89 unequal exits and one joint cutoff. On the latter, all 298 stalled in state 2. The roles are similar, but the edits, controller and timing are different. We cannot attribute the difference solely to the encoding.

For `bb3_0120` on input 1 the book edit fires at physical step 63. At the first boundary (step 104) tape two contains `1011101_` with head at index 6. The edited run stops at step 212. Its clean control accepts after 1,538 transitions. In the four-tape comparison both runs accept after 2,093 transitions. All comparisons of physical signatures are within implementations.

## How to check

From the repository root, Python 3.12 with assertions enabled. The first command checks the observations offline and joins the unary panels. The second repeats JFLAP execution in a temporary directory, validates the pinned inputs and compares all fields with the saved results. Supply the JAR and optionally the pinned three-tape XML and seven external tasks via `--rf PATH --local DIR`. The source loaders also use the pinned external BB3 data.

```text
python -B research-audit/rodger/run.py
python -B research-audit/rodger/run.py --jar PATH_TO_JFLAP7.1.jar
```

The generator accepts `--write` to populate a fresh results directory. After the initial run, we added first-hit times and final read symbols to audit activation and stalls. These diagnostics did not change the edit set, eligibility rule or original outcomes.

* [Controls](controls.tsv) record reference agreement, visits and first hits. A zero first hit means never. [Pairs](pairs.tsv) contain all attempts. A negative first bad index means no observed boundary violation.
* [Violations](violations.tsv) retains boundary snapshots from the first failure onward. T2 blocks encode one to four ones with a trailing zero. Exterior blanks are allowed. The grammar is only a partial check.
* [Summary](summary.json) separates panels and edits. The assertions in the replay validate this particular data set. They do not predict what an unobserved edit will do.
* The three-tape model is the example associated with [Rodger and Finley, §9.3.2](https://jflap.org/jflapbook/jflapbook2006.pdf). The [pinned XML](https://github.com/lawrencelin/JFLAP_v8.0/blob/08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff) has SHA-256 `2540092e7319a0c13f389f31ca5c38b0e7261f4116624a5b4364cb086fe8f2e5`.
